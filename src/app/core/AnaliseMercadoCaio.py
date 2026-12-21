# -*- coding: utf-8 -*-
"""
Análise do Mercado — Modelo Cabrero (Caio): emprego formal x Ibovespa.

Mecanismo:
  1. Coleta na API OData do Ipeadata: CAGED antigo (mai/1999-dez/2019)
     emendado com o Novo CAGED (jan/2020-) e Ibovespa diário.
  2. Razão desligamentos/admissões em soma móvel de 12 meses, derivada da
     razão (pp/mês) e variação de 12 meses do Ibovespa (%).
  3. O usuário escolhe a defasagem desejada, em meses inteiros
     (padrão: -1 mês, bolsa um mês antes do emprego).
  4. Peso reduzido para os eventos "cataclísmicos" de
     EVENTOS_CATACLISMICOS (crise 2008, Dilma 2, pandemia) na
     correlação e na normalização z-score.
  5. Varredura da janela da média móvel centrada (MM, meses
     inteiros de MM_MINIMA a MM_MAXIMA) para encontrar, ANTES de
     plotar, a MM que maximiza |r| na defasagem escolhida
     (otimização inversa: defasagem é entrada, MM é saída).

Este módulo não importa nada de GUI: quem desenha é a página
(ui/HMI_Mercado_page.py, CreatePage53).

Ressalvas metodológicas:
  - Suavizar as duas curvas (MM sobre séries de 12 meses) infla a
    correlação mecanicamente, e janelas maiores tendem a inflar
    mais: a MM "ótima" por |r| máximo tem esse viés. Na prática o
    r forma um platô (ex.: MM6-MM13 quase iguais em -1 mês), então
    a MM escolhida é ordem de grandeza, não precisão. Em empate
    técnico (diferença de |r| <= EPSILON_EMPATE_MM) escolhe-se a
    MENOR janela, por suavizar menos.
  - Correlação não é causalidade: as duas séries respondem ao mesmo
    ciclo econômico, com o emprego atrasado em relação aos preços.
  - Emenda CAGED antigo/Novo CAGED em 2020 tem quebra metodológica.
"""
import datetime
import json
import os
import urllib.error
import urllib.request

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------
# EVENTOS "CATACLÍSMICOS" — episódios extremos com peso reduzido.
#
# Crises exógenas extremas (2008, pandemia) e a crise de 2015-16
# distorcem a relação emprego x bolsa. Dar peso menor a esses meses
# (na correlação E na normalização z-score) mantém os episódios no
# gráfico sem deixar que dominem a correlação nem a escala.
# Ex.: incluir 2008 reduz |r| (0,55 -> 0,50), ou seja, não é ajuste
# para inflar a correlação: é consistência metodológica.
#
# COMO ADICIONAR UM EVENTO NOVO: basta acrescentar UMA linha à lista
# abaixo, no formato:
#
#     ("Nome do evento", "AAAA-MM", "AAAA-MM", peso),
#                        início     fim        0 a 1
#
#   - datas no formato "AAAA-MM" (ano-mês), início <= fim, inclusive;
#   - peso entre 0 e 1: 1 = peso normal (sem efeito), 0,25 = o mês
#     conta 1/4 do normal, 0 = mês ignorado na correlação/escala;
#   - o nome aparece automaticamente na legenda e no texto de status
#     do gráfico (faixas laranja), não precisa mexer na interface.
#
# Janela de 2008: do Lehman (set/2008) ao fim de 2009 (vale do
# Ibovespa var12 MM6 em jan/2009, pico da razão 12m em set/2009).
EVENTOS_CATACLISMICOS = [
    # (nome, início, fim, peso)
    ("Crise financeira global", "2008-09", "2009-12", 0.25),
    ("Dilma 2",                "2015-01", "2016-08", 0.25),
    ("Pandemia COVID-19",       "2020-03", "2021-12", 0.25),
]
# Compatibilidade com código/testes antigos (não editar: derivados da
# lista acima).
EPISODIOS_PESO_REDUZIDO = [(inicio, fim) for _nome, inicio, fim, _peso
                           in EVENTOS_CATACLISMICOS]
PESO_REDUZIDO = 0.25


def validar_eventos_cataclismicos(eventos):
    """Valida a lista de eventos; levanta ValueError com mensagem clara
    se alguma linha estiver malformada. Devolve a lista validada."""
    for evento in eventos:
        try:
            nome, inicio, fim, peso = evento
        except (TypeError, ValueError):
            raise ValueError(
                "Evento cataclísmico malformado: %r. Esperado uma tupla "
                "(nome, 'AAAA-MM', 'AAAA-MM', peso)." % (evento,))
        for rotulo, data in (("início", inicio), ("fim", fim)):
            try:
                pd.Period(data, freq="M")
            except (ValueError, TypeError):
                raise ValueError(
                    "Evento %r: data de %s inválida: %r "
                    "(esperado 'AAAA-MM')." % (nome, rotulo, data))
        if pd.Period(inicio, freq="M") > pd.Period(fim, freq="M"):
            raise ValueError(
                "Evento %r: início (%s) depois do fim (%s)."
                % (nome, inicio, fim))
        if not isinstance(peso, (int, float)) or not 0 <= peso <= 1:
            raise ValueError(
                "Evento %r: peso inválido: %r (esperado número entre "
                "0 e 1)." % (nome, peso))
    return eventos
JANELA_MM = 6            # MM padrão de preparar_curvas (compatibilidade)
DEFASAGEM_PADRAO = -1    # defasagem proposta ao usuário, em meses
DEFASAGEM_MAXIMA = 24    # defasagem aceita: -24..+24 meses (inteiros)
MM_MINIMA = 1            # varredura da MM ótima: meses inteiros
MM_MAXIMA = 24           #   de MM_MINIMA a MM_MAXIMA
EPSILON_EMPATE_MM = 0.001  # empate técnico de |r|: fica a menor MM


class ErroColetaDados(Exception):
    """Falha ao coletar os dados no Ipeadata (rede, HTTP ou formato)."""


# ------------------------------------------------------------------ coleta
def _serie_ipeadata(codigo, timeout=60):
    """Baixa uma série do Ipeadata e devolve DataFrame [data, valor]."""
    url = ("http://www.ipeadata.gov.br/api/odata4/"
           "Metadados(SERCODIGO='%s')/Valores" % codigo)
    requisicao = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(requisicao, timeout=timeout) as resposta:
            valores = json.load(resposta)["value"]
    except (urllib.error.URLError, OSError, ValueError, KeyError) as erro:
        raise ErroColetaDados(
            "Não foi possível baixar a série %s do Ipeadata: %s"
            % (codigo, erro))
    df = pd.DataFrame(valores)
    if df.empty or "VALDATA" not in df.columns or "VALVALOR" not in df.columns:
        raise ErroColetaDados(
            "Resposta inesperada do Ipeadata para a série %s." % codigo)
    df["data"] = pd.to_datetime(df["VALDATA"], utc=True).dt.tz_localize(None)
    df = df.dropna(subset=["VALVALOR"]).sort_values("data")
    return df[["data", "VALVALOR"]].rename(columns={"VALVALOR": "valor"})


def _serie_mensal(codigo, timeout=60):
    """Série mensal do Ipeadata, indexada pelo 1º dia do mês."""
    df = _serie_ipeadata(codigo, timeout=timeout)
    df.index = df["data"].dt.to_period("M").dt.to_timestamp()
    return df["valor"]


def coletar_dados(timeout=60):
    """
    Coleta admissões, desligamentos e Ibovespa mensal.

    Devolve um DataFrame mensal com as colunas 'admissoes',
    'desligamentos' e 'ibovespa' (fechamento de fim de mês).
    Levanta ErroColetaDados em caso de falha de rede/formato.
    """
    # CAGED antigo emendado com o Novo CAGED.
    admissoes = pd.concat([_serie_mensal("CAGED12_ADMIS", timeout),
                           _serie_mensal("CAGED12_ADMISNAJU12", timeout)])
    desligamentos = pd.concat([_serie_mensal("CAGED12_DESLIG", timeout),
                               _serie_mensal("CAGED12_DESLIGNAJU12", timeout)])

    # Ibovespa: série diária -> fechamento de fim de mês.
    ibov_diario = _serie_ipeadata("GM366_IBVSP366", timeout).set_index("data")["valor"]
    # groupby por período em vez de resample("M"): compatível com o
    # pandas 1.2 do requirements e com versões novas (onde "M" virou "ME").
    ibov_mensal = ibov_diario.groupby(ibov_diario.index.to_period("M")).last()
    ibov_mensal.index = ibov_mensal.index.to_timestamp()

    df = pd.DataFrame({"admissoes": admissoes,
                       "desligamentos": desligamentos})
    df = df[~df.index.duplicated()].dropna()
    df["ibovespa"] = ibov_mensal
    if df.empty:
        raise ErroColetaDados("Nenhum dado mensal retornado pelo Ipeadata.")
    return df



# ------------------------------------------------------------- cache local
# Última coleta bem-sucedida salva num CSV invisível ao usuário
# (fora da pasta do app), para a página continuar utilizável offline:
# sem internet, o gráfico é desenhado com esses dados e a interface
# avisa que podem estar desatualizados. O botão "Atualizar dados"
# tenta coletar de novo e, conseguindo, sobrescreve o cache.
# ARCA_ANALISE_MERCADO_CACHE permite apontar outro caminho (testes).
# Cache fresco (24 h) dispensa a rede; vencido tenta rede e, sem
# rede, é usado com aviso. "Atualizar dados" força a coleta.
VALIDADE_CACHE_SEGUNDOS = 24 * 60 * 60
def caminho_cache():
    return os.environ.get("ARCA_ANALISE_MERCADO_CACHE") or os.path.join(
        os.path.expanduser("~"), ".arca", "analise_mercado_caio.csv")


def salvar_cache(dados_brutos, caminho=None, coletado_em=None):
    """Salva os dados brutos no cache local. Falha de escrita não é
    fatal (o gráfico já foi desenhado): devolve False em vez de levantar."""
    caminho = caminho or caminho_cache()
    coletado_em = coletado_em or datetime.datetime.now()
    try:
        pasta = os.path.dirname(os.path.abspath(caminho))
        if not os.path.isdir(pasta):
            os.makedirs(pasta)
        df = dados_brutos.copy()
        df["coletado_em"] = coletado_em.isoformat(timespec="seconds")
        df.to_csv(caminho, index_label="data")
    except Exception:
        return False
    return True


def carregar_cache(caminho=None):
    """(DataFrame bruto, datetime da coleta) do cache, ou (None, None)
    se não houver cache legível."""
    caminho = caminho or caminho_cache()
    try:
        df = pd.read_csv(caminho, parse_dates=["data"])
        coletado_em = pd.to_datetime(df["coletado_em"].iloc[0])
        df = df.set_index("data")[["admissoes", "desligamentos", "ibovespa"]]
        if df.empty:
            return None, None
        return df, coletado_em.to_pydatetime()
    except Exception:
        return None, None


# -------------------------------------------------------------- manipulação
def _validar_inteiro(valor, nome, minimo, maximo):
    """Garante mês inteiro dentro da faixa; senão, ValueError claro."""
    if isinstance(valor, bool) or not isinstance(valor, (int, np.integer)):
        raise ValueError(
            "%s deve ser um número inteiro de meses: %r" % (nome, valor))
    if not minimo <= int(valor) <= maximo:
        raise ValueError(
            "%s fora da faixa %d..%d meses: %r"
            % (nome, minimo, maximo, valor))
    return int(valor)


def preparar_curvas(df, eventos=EVENTOS_CATACLISMICOS, janela_mm=JANELA_MM):
    """
    A partir do DataFrame de coletar_dados(), calcula as curvas do gráfico:
    razão 12m, derivada da razão, variação 12m do Ibovespa, média móvel
    centrada de `janela_mm` meses (inteiro) das duas e o peso de cada
    mês. As curvas suavizadas vão em 'derivada_mm'/'ibov_mm' e também
    nos nomes antigos 'derivada_mm6'/'ibov_mm6' (compatibilidade).
    Devolve um novo DataFrame (não altera o original).
    """
    janela_mm = _validar_inteiro(janela_mm, "janela_mm", 1, 10 ** 6)
    df = df.copy()
    # Razão em 12 meses (soma móvel elimina a sazonalidade de dezembro).
    df["razao_12m"] = (df["desligamentos"].rolling(12).sum()
                       / df["admissoes"].rolling(12).sum() * 100)
    df["derivada_razao"] = df["razao_12m"].diff()
    df["ibov_var12"] = df["ibovespa"].pct_change(12) * 100

    # Médias móveis centradas (sem atraso artificial).
    df["derivada_mm"] = df["derivada_razao"].rolling(
        janela_mm, center=True).mean()
    df["ibov_mm"] = df["ibov_var12"].rolling(janela_mm, center=True).mean()
    df["derivada_mm6"] = df["derivada_mm"]   # nome antigo (compatibilidade)
    df["ibov_mm6"] = df["ibov_mm"]           # nome antigo (compatibilidade)

    # Peso menor para os eventos cataclísmicos (ver a lista no topo
    # do módulo; se dois eventos se sobrepuserem, vale o último).
    df["peso"] = 1.0
    for _nome, inicio, fim, peso in validar_eventos_cataclismicos(eventos):
        df.loc[inicio:fim, "peso"] = peso
    return df


def correlacao_ponderada(x, y, w):
    """Correlação de Pearson ponderada entre as séries x e y, com pesos w."""
    mascara = x.notna() & y.notna()
    x, y, w = x[mascara], y[mascara], w[mascara]
    if len(x) < 3:
        return float("nan")
    media_x = np.average(x, weights=w)
    media_y = np.average(y, weights=w)
    covariancia = np.average((x - media_x) * (y - media_y), weights=w)
    denominador = np.sqrt(np.average((x - media_x) ** 2, weights=w)
                          * np.average((y - media_y) ** 2, weights=w))
    if denominador == 0:
        return float("nan")
    return covariancia / denominador


def z_ponderado(serie, pesos):
    """Normalização z-score usando média e desvio-padrão ponderados."""
    mascara = serie.notna()
    media = np.average(serie[mascara], weights=pesos[mascara])
    desvio = np.sqrt(np.average((serie[mascara] - media) ** 2,
                                 weights=pesos[mascara]))
    if desvio == 0:
        return serie * 0.0
    return (serie - media) / desvio


def defasagem_otima(df):
    """
    Varre defasagens de -DEFASAGEM_MAXIMA a +DEFASAGEM_MAXIMA meses e
    devolve (defasagem_otima, r_otimo, resultados), onde resultados é um
    dict {defasagem: r}. Defasagem positiva = bolsa depois do emprego;
    negativa = bolsa antes. Mantida para compatibilidade/experimentos:
    o pipeline atual (analisar) recebe a defasagem do usuário e
    otimiza a janela da MM (mm_otima_para_defasagem).
    """
    resultados = {}
    for defasagem in range(-DEFASAGEM_MAXIMA, DEFASAGEM_MAXIMA + 1):
        resultados[defasagem] = correlacao_ponderada(
            df["derivada_mm6"], df["ibov_mm6"].shift(-defasagem), df["peso"])
    otima = max(resultados, key=lambda d: abs(resultados[d]))
    return otima, resultados[otima], resultados


def mm_otima_para_defasagem(df, defasagem=DEFASAGEM_PADRAO,
                            mm_minima=MM_MINIMA, mm_maxima=MM_MAXIMA,
                            eventos=EVENTOS_CATACLISMICOS):
    """
    Otimização inversa: dada a defasagem desejada (meses INTEIROS,
    padrão -1), varre a janela da média móvel centrada em meses
    inteiros de `mm_minima` a `mm_maxima` e devolve
    (mm_otima, r_otimo, resultados), com resultados = {mm: r} da
    correlação ponderada (com os pesos cataclísmicos) na defasagem
    pedida. `df` pode ser o DataFrame bruto de coletar_dados() ou um
    já preparado por preparar_curvas().

    Escolha: maior |r|; em empate técnico (janelas com |r| a até
    EPSILON_EMPATE_MM do máximo), a MENOR janela, por suavizar menos
    (suavização infla r mecanicamente e o r forma um platô).
    """
    defasagem = _validar_inteiro(
        defasagem, "defasagem", -DEFASAGEM_MAXIMA, DEFASAGEM_MAXIMA)
    mm_minima = _validar_inteiro(mm_minima, "mm_minima", 1, 10 ** 6)
    mm_maxima = _validar_inteiro(mm_maxima, "mm_maxima", 1, 10 ** 6)
    if mm_minima > mm_maxima:
        raise ValueError(
            "mm_minima (%d) maior que mm_maxima (%d)."
            % (mm_minima, mm_maxima))
    if "derivada_razao" not in df.columns or "peso" not in df.columns:
        df = preparar_curvas(df, eventos=eventos)
    resultados = {}
    for janela in range(mm_minima, mm_maxima + 1):
        derivada_mm = df["derivada_razao"].rolling(
            janela, center=True).mean()
        ibov_mm = df["ibov_var12"].rolling(janela, center=True).mean()
        resultados[janela] = correlacao_ponderada(
            derivada_mm, ibov_mm.shift(-defasagem), df["peso"])
    maior = max(abs(r) for r in resultados.values()
                if r == r)  # ignora NaN
    mm_otima = min(janela for janela, r in resultados.items()
                   if r == r and abs(r) >= maior - EPSILON_EMPATE_MM)
    return mm_otima, resultados[mm_otima], resultados


def analisar(defasagem=DEFASAGEM_PADRAO, timeout=60, dados_brutos=None,
             forcar_coleta=False, caminho_do_cache=None):
    """
    Pipeline completo: coleta (ou usa `dados_brutos`, o DataFrame de
    coletar_dados(), para não recoletar ao trocar a defasagem),
    encontra a MM ótima para a defasagem pedida (meses inteiros,
    padrão -1), prepara as curvas com essa MM e normaliza.
    Devolve um dict com:
      'dados'           DataFrame com as curvas (inclui z_derivada/z_ibov)
      'dados_brutos'    DataFrame bruto, para reaproveitar (cache)
      'defasagem'       defasagem pedida, em meses
      'defasagem_otima' idem (nome antigo, compatibilidade)
      'mm_otima'        janela da MM escolhida, em meses
      'r_otimo'         correlação ponderada (sinal do núcleo:
                        derivada da razão demissões/admissões x
                        Ibovespa, negativa; a UI inverte o sinal
                        ao plotar a razão invertida)
      'correlacoes_mm'  dict {mm: r} da varredura completa
    Sem `dados_brutos`, tenta coletar; conseguindo, salva no cache
    local (CSV invisível). Se a coleta falhar (ex.: PC offline) e
    houver cache, usa o cache e devolve 'fonte_dados'='cache' com
    'aviso' explicando que os dados podem estar desatualizados —
    só levanta ErroColetaDados se não houver cache nenhum.
    `forcar_coleta=True` (botão Atualizar) ignora `dados_brutos`.
    Levanta ValueError se a defasagem não for um inteiro na faixa.
    """
    defasagem = _validar_inteiro(
        defasagem, "defasagem", -DEFASAGEM_MAXIMA, DEFASAGEM_MAXIMA)
    fonte_dados, coletado_em, aviso = "memoria", None, None
    if dados_brutos is None and not forcar_coleta:
        dados_cache, coletado_cache = carregar_cache(caminho_do_cache)
        if dados_cache is not None and coletado_cache is not None and \
                (datetime.datetime.now() - coletado_cache).total_seconds() \
                < VALIDADE_CACHE_SEGUNDOS:
            dados_brutos, coletado_em = dados_cache, coletado_cache
            fonte_dados = "cache"
    if dados_brutos is None or forcar_coleta:
        try:
            dados_brutos = coletar_dados(timeout=timeout)
            coletado_em = datetime.datetime.now()
            salvar_cache(dados_brutos, caminho=caminho_do_cache,
                         coletado_em=coletado_em)
            fonte_dados = "online"
        except ErroColetaDados as erro:
            dados_cache, coletado_em = carregar_cache(caminho_do_cache)
            if dados_cache is None:
                raise
            dados_brutos = dados_cache
            fonte_dados = "cache"
            aviso = ("Sem conexão com o Ipeadata (%s). Mostrando os "
                     "dados da última coleta (%s), que podem estar "
                     "desatualizados — use 'Atualizar dados' quando "
                     "a internet voltar."
                     % (erro, coletado_em.strftime("%d/%m/%Y %H:%M")))
    mm_otima, r_otimo, correlacoes_mm = mm_otima_para_defasagem(
        dados_brutos, defasagem=defasagem)
    df = preparar_curvas(dados_brutos, janela_mm=mm_otima)
    df["z_derivada"] = z_ponderado(df["derivada_mm"], df["peso"])
    df["z_ibov"] = z_ponderado(df["ibov_mm"], df["peso"])
    return {
        "dados": df,
        "dados_brutos": dados_brutos,
        "defasagem": defasagem,
        "defasagem_otima": defasagem,
        "mm_otima": mm_otima,
        "r_otimo": r_otimo,
        "correlacoes_mm": correlacoes_mm,
        "fonte_dados": fonte_dados,
        "coletado_em": coletado_em,
        "aviso": aviso,
    }


# ------------------------------------------------- cruzamentos das curvas
# Bolinhas sobre os cruzamentos das duas curvas plotadas, nos DOIS
# sentidos. O PREENCHIMENTO codifica o ângulo de cruzamento: toque
# suave (curvas quase paralelas, ângulo perto de 0-10°) = verde
# claro; cruzamento perpendicular (90°) = vermelho; escala contínua
# verde -> amarelo -> laranja -> vermelho. A BORDA codifica a
# direção: verde = y1 cruza y2 de baixo para cima ('subindo'),
# vermelha = y1 cruza y2 de cima para baixo ('descendo') — ver
# COR_BORDA_CRUZAMENTO; a UI desenha a borda a partir de 'direcao'.
# No gráfico o preenchimento é NORMALIZADO pelo maior ângulo entre
# TODOS os cruzamentos (máximo global; o cruzamento mais fechado da
# série fica vermelho, contraste total): a cor é relativa à série,
# então pode mudar quando dados novos alterarem o ângulo máximo.
# Sem normalização, vale a escala absoluta 0°-90°.
#
# Definição do ângulo (depende da escala dos eixos, assumida aqui):
# inclinação de cada curva = dz por mês no segmento do cruzamento
# (diferença finita entre os dois meses que cercam o cruzamento);
# ângulo da tangente = atan(inclinação); ângulo de cruzamento = ângulo
# agudo entre as duas tangentes, entre 0° e 90°.
_PARADAS_COR_CRUZAMENTO = [
    (0.0, (144, 238, 144)),    # verde claro
    (30.0, (255, 235, 59)),    # amarelo
    (60.0, (255, 152, 0)),     # laranja
    (90.0, (244, 67, 54)),     # vermelho
]

# Cor da borda da bolinha por direção do cruzamento.
COR_BORDA_CRUZAMENTO = {
    "subindo": "#00e676",    # verde: y1 cruza y2 pra cima
    "descendo": "#ff1744",   # vermelho: y1 cruza y2 pra baixo
}


def cor_por_angulo(angulo_graus, angulo_maximo=None):
    """
    Cor de preenchimento (hex '#rrggbb') do ângulo de cruzamento.

    Sem `angulo_maximo`: escala absoluta 0° (verde claro) a 90°
    (vermelho). Com `angulo_maximo` > 0: escala normalizada por esse
    máximo — o ângulo máximo da série fica vermelho e 0° continua
    verde claro, com contraste total (a cor passa a ser relativa à
    série plotada). `angulo_maximo` <= 0 (ex.: todos os cruzamentos
    com ângulo 0) devolve verde claro.
    """
    if angulo_maximo is not None:
        if float(angulo_maximo) <= 0:
            return "#%02x%02x%02x" % _PARADAS_COR_CRUZAMENTO[0][1]
        angulo_graus = 90.0 * float(angulo_graus) / float(angulo_maximo)
    angulo = min(max(float(angulo_graus), 0.0), 90.0)
    for (a0, c0), (a1, c1) in zip(_PARADAS_COR_CRUZAMENTO,
                                  _PARADAS_COR_CRUZAMENTO[1:]):
        if angulo <= a1:
            fracao = (angulo - a0) / (a1 - a0)
            rgb = tuple(round(c0[i] + fracao * (c1[i] - c0[i]))
                        for i in range(3))
            return "#%02x%02x%02x" % rgb
    return "#%02x%02x%02x" % _PARADAS_COR_CRUZAMENTO[-1][1]


def angulo_cruzamento(inclinacao1, inclinacao2):
    """
    Ângulo agudo (graus, 0-90) entre duas curvas com as inclinações
    dadas (dz por mês): diferença entre os atan das inclinações.
    """
    diferenca = abs(np.degrees(np.arctan(inclinacao1)
                               - np.arctan(inclinacao2)))
    return float(min(diferenca, 180.0 - diferenca))


def cruzamentos_curvas(y1, y2, normalizar_cor_pelo_maximo=False,
                       direcao=None):
    """
    Cruzamentos entre duas curvas amostradas mês a mês (sequências ou
    Series alinhadas, NaN ignorado). Devolve lista de dicts com:
      'posicao'      posição fracionária do cruzamento (em meses, 0 = 1º
                     ponto), interpolada linearmente entre os meses
      'y'            valor das curvas no cruzamento (interpolado)
      'angulo_graus' ângulo agudo entre as tangentes (0-90)
      'direcao'      'subindo' se y1 cruza y2 de baixo para cima
                     (y1 - y2: negativo -> positivo), 'descendo' se
                     y1 cruza y2 de cima para baixo
      'cor'          cor de preenchimento pelo ângulo; com
                     `normalizar_cor_pelo_maximo`, a escala é
                     normalizada pelo maior ângulo entre os
                     cruzamentos devolvidos — sem filtro, o máximo
                     GLOBAL (cor relativa, pode mudar com dados
                     novos). A borda (direção) vem de
                     COR_BORDA_CRUZAMENTO['direcao']
    `direcao` filtra os cruzamentos devolvidos: None (todos, padrão),
    'subindo' ou 'descendo'. O filtro é aplicado ANTES da
    normalização de cor, então com filtro o máximo é o dos exibidos.
    """
    if direcao not in (None, "subindo", "descendo"):
        raise ValueError(
            "direcao deve ser None, 'subindo' ou 'descendo': %r" % (direcao,))
    y1 = np.asarray(y1, dtype=float)
    y2 = np.asarray(y2, dtype=float)
    diferenca = y1 - y2
    cruzamentos = []
    for i in range(len(diferenca) - 1):
        d0, d1 = diferenca[i], diferenca[i + 1]
        if np.isnan(d0) or np.isnan(d1):
            continue
        # Cruzamento no segmento i -> i+1: troca de sinal, ou toque exato
        # no ponto i (d0 == 0) vindo de sinal oposto ao seguinte.
        if d0 == 0.0:
            if i == 0 or np.isnan(diferenca[i - 1]) \
                    or diferenca[i - 1] == 0.0 or d1 == 0.0:
                continue
            if diferenca[i - 1] * d1 > 0:
                continue  # toque sem trocar de lado: não é cruzamento
            fracao = 0.0
            sentido = "subindo" if d1 > 0 else "descendo"
        elif d0 * d1 < 0:
            fracao = d0 / (d0 - d1)
            sentido = "subindo" if d0 < 0 else "descendo"
        else:
            continue
        if direcao is not None and sentido != direcao:
            continue
        inclinacao1 = y1[i + 1] - y1[i]   # dz por mês no segmento
        inclinacao2 = y2[i + 1] - y2[i]
        angulo = angulo_cruzamento(inclinacao1, inclinacao2)
        cruzamentos.append({
            "posicao": i + fracao,
            "y": float(y1[i] + fracao * inclinacao1),
            "angulo_graus": angulo,
            "direcao": sentido,
            "cor": cor_por_angulo(angulo),
        })
    if normalizar_cor_pelo_maximo and cruzamentos:
        angulo_maximo = max(c["angulo_graus"] for c in cruzamentos)
        for cruzamento in cruzamentos:
            cruzamento["cor"] = cor_por_angulo(
                cruzamento["angulo_graus"], angulo_maximo=angulo_maximo)
    return cruzamentos
