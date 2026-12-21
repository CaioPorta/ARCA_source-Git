# -*- coding: utf-8 -*-
"""
Recomendações compra/neutro/venda de ativos da B3, por fonte.

Fontes:
- TradingView: API interna (não oficial/documentada) do scanner,
  ``scanner.tradingview.com/brazil/scan``. Score = ``Recommend.All``
  em [-1, 1] (médias móveis + osciladores). Pode mudar sem aviso.
- brapi.dev: API pública de dados da B3, mas SEM sinal pronto.
  O score aqui é CALCULADO por nós a partir do histórico de preços
  da brapi (tendência de médias móveis + RSI + momentum), no mesmo
  formato [-1, 1] para permitir comparação/convergência.
(Investing.com foi removido: sem API pública e com extração
automatizada proibida nos Termos de Uso, era inutilizável de forma
legítima. Para adicionar uma fonte nova: constante FONTE_*, função
coletar_* retornando registros normalizados e entrada em COLETORES.)

Horizonte: a Análise do Mercado do Cabrero busca retorno de longo
prazo (> 6 meses), então os sinais usam timeframe MENSAL / janelas
longas, não osciladores de curto prazo. Mesmo mensal, sinal técnico
tem evidência fraca como previsão de retorno; serve como filtro de
tendência longa, não como recomendação de investimento.
"""
import json
import os
import time
import urllib.error
import urllib.request

FONTE_TRADINGVIEW = 'TradingView'
FONTE_BRAPI = 'brapi (calculado)'
FONTES = [FONTE_TRADINGVIEW, FONTE_BRAPI]

COMPRA = 'Compra'
VENDA = 'Venda'
NEUTRO = 'Neutro'

# Horizonte-alvo da página: retorno além de 6 meses (longo prazo).
HORIZONTE_MESES = 6
# Timeframe do sinal do TradingView alinhado ao horizonte: '|1M' mensal
# ('' seria diário, '|1W' semanal — curto demais para o objetivo).
TIMEFRAME_TRADINGVIEW = '|1M'

# Universo brapi: N ativos de maior volume (respeita limites da API).
BRAPI_TOP_VOLUME = 100
BRAPI_LOTE = 10  # tickers por requisição de histórico

# Cache local do TradingView (~/.arca/, junto do cache do gráfico e
# do token brapi): sinal mensal não muda a cada abertura da página.
# Fresco dispensa a rede; vencido tenta rede e, se falhar, usa o
# cache vencido em vez de deixar o painel sem TradingView.
VALIDADE_CACHE_TRADINGVIEW_SEGUNDOS = 24 * 60 * 60
VALIDADE_CACHE_BRAPI_SEGUNDOS = 24 * 60 * 60
_ULTIMA_AQUISICAO = {}  # fonte -> timestamp da última aquisição

LIMIAR = 0.1  # |score| <= 0.1 -> Neutro (mesmos buckets do TradingView)


class ErroFonte(Exception):
    """Falha ao coletar uma fonte; as outras fontes seguem normalmente."""


def classificar(score):
    if score is None:
        return NEUTRO
    if score > LIMIAR:
        return COMPRA
    if score < -LIMIAR:
        return VENDA
    return NEUTRO


def _registro(ticker, fonte, score, preco=None):
    return {'ticker': ticker, 'fonte': fonte, 'score': score,
            'recomendacao': classificar(score), 'preco': preco}


def _http_json(url, payload=None, headers=None, timeout=45):
    dados = json.dumps(payload).encode('utf-8') if payload else None
    cabecalhos = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    if payload:
        cabecalhos['Content-Type'] = 'application/json'
    if headers:
        cabecalhos.update(headers)
    req = urllib.request.Request(url, data=dados, headers=cabecalhos)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode('utf-8'))
    except (OSError, ValueError) as erro:  # URLError/HTTPError/timeout/offline
        raise ErroFonte('falha de rede/dados: %s' % erro)


# ---------------------------------------------------------------- TradingView
def normalizar_tradingview(payload):
    """Payload do scanner -> registros. Espera colunas [name, close, Recommend.All]."""
    registros = []
    for item in payload.get('data', []):
        valores = item.get('d') or []
        if len(valores) < 3 or valores[2] is None:
            continue
        registros.append(_registro(valores[0], FONTE_TRADINGVIEW,
                                   float(valores[2]), valores[1]))
    return registros


def caminho_cache_tradingview():
    return os.path.join(os.path.expanduser('~'), '.arca',
                        'tradingview_cache.json')


def caminho_cache_brapi():
    return os.path.join(os.path.expanduser('~'), '.arca',
                        'brapi_cache.json')


def _ler_cache(caminho, fonte):
    """(registros, timestamp); ([], None) se ausente/corrompido."""
    try:
        with open(caminho, encoding='utf-8') as arquivo:
            dados = json.load(arquivo)
        registros = [_registro(r['ticker'], fonte,
                               float(r['score']), r.get('preco'))
                     for r in dados['registros']]
        return registros, float(dados['timestamp'])
    except (OSError, ValueError, KeyError, TypeError):
        return [], None


def _ler_cache_tradingview():
    return _ler_cache(caminho_cache_tradingview(), FONTE_TRADINGVIEW)


def _ler_cache_brapi():
    return _ler_cache(caminho_cache_brapi(), FONTE_BRAPI)


def _salvar_cache(caminho, registros, timestamp):
    """Grava o cache (escrita atômica); falha de disco não derruba a coleta."""
    try:
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        temporario = caminho + '.tmp'
        with open(temporario, 'w', encoding='utf-8') as arquivo:
            json.dump({'timestamp': timestamp, 'registros': registros},
                      arquivo)
        os.replace(temporario, caminho)
    except OSError:
        pass


def _salvar_cache_tradingview(registros, timestamp):
    _salvar_cache(caminho_cache_tradingview(), registros, timestamp)


def _salvar_cache_brapi(registros, timestamp):
    _salvar_cache(caminho_cache_brapi(), registros, timestamp)


def ultima_aquisicao(fonte):
    """Timestamp da última aquisição da fonte, ou None."""
    return _ULTIMA_AQUISICAO.get(fonte)


def coletar_tradingview():
    cache, timestamp = _ler_cache_tradingview()
    if cache and time.time() - timestamp < VALIDADE_CACHE_TRADINGVIEW_SEGUNDOS:
        _ULTIMA_AQUISICAO[FONTE_TRADINGVIEW] = timestamp
        return cache
    try:
        registros = _coletar_tradingview_rede()
    except ErroFonte:
        if cache:
            _ULTIMA_AQUISICAO[FONTE_TRADINGVIEW] = timestamp
            return cache
        raise
    agora = time.time()
    _salvar_cache_tradingview(registros, agora)
    _ULTIMA_AQUISICAO[FONTE_TRADINGVIEW] = agora
    return registros


def _coletar_tradingview_rede():
    payload = {
        'filter': [
            {'left': 'type', 'operation': 'equal', 'right': 'stock'},
            # Liquidez mínima: sem isso, papel ilíquido com score 1.0
            # (ex.: EBTA11) lidera o Top 10 Compra sem significado.
            {'left': 'volume', 'operation': 'greater', 'right': 100000},
        ],
        'options': {'lang': 'pt'},
        'symbols': {'query': {'types': []}, 'tickers': []},
        'columns': ['name', 'close', 'Recommend.All' + TIMEFRAME_TRADINGVIEW],
        'sort': {'sortBy': 'Recommend.All' + TIMEFRAME_TRADINGVIEW,
                 'sortOrder': 'desc'},
        'range': [0, 1000],
    }
    dados = _http_json('https://scanner.tradingview.com/brazil/scan', payload)
    registros = normalizar_tradingview(dados)
    if not registros:
        raise ErroFonte('scanner do TradingView retornou lista vazia')
    return registros


# ---------------------------------------------------------------------- brapi
def _media(valores):
    return sum(valores) / len(valores) if valores else None


def _rsi(fechamentos, periodo=14):
    if len(fechamentos) <= periodo:
        return None
    ganhos, perdas = [], []
    for i in range(1, periodo + 1):
        diferenca = fechamentos[-periodo - 1 + i] - fechamentos[-periodo - 2 + i]
        ganhos.append(max(diferenca, 0.0))
        perdas.append(max(-diferenca, 0.0))
    media_perda = _media(perdas)
    if not media_perda:
        return 100.0
    rs = _media(ganhos) / media_perda
    return 100.0 - 100.0 / (1.0 + rs)


def calcular_score_brapi(fechamentos):
    """Score técnico de LONGO prazo em [-1, 1] (horizonte > 6 meses).

    Votos, todos de janela longa: preço vs SMA200, SMA50 vs SMA200
    (golden/death cross), momentum de 6 e 12 meses e RSI calculado
    sobre fechamentos semanais. Sem oscilador de curto prazo.
    Retorna None sem histórico suficiente (< 200 pregões).
    """
    fechamentos = [float(c) for c in fechamentos if c]
    if len(fechamentos) < 200:
        return None
    preco = fechamentos[-1]
    votos = [1.0 if preco > _media(fechamentos[-200:]) else -1.0,
             1.0 if _media(fechamentos[-50:]) > _media(fechamentos[-200:])
             else -1.0]
    for pregoes, escala in ((126, 0.30), (252, 0.50)):  # ~6 e ~12 meses
        if len(fechamentos) > pregoes:
            momentum = preco / fechamentos[-pregoes - 1] - 1.0
            votos.append(max(-1.0, min(1.0, momentum / escala)))
    semanais = fechamentos[::5]
    rsi = _rsi(semanais)
    if rsi is not None:
        votos.append(max(-1.0, min(1.0, (rsi - 50.0) / 25.0)))
    return sum(votos) / len(votos) if votos else None


def normalizar_brapi(resultados):
    registros = []
    for item in resultados:
        historico = item.get('historicalDataPrice') or []
        fechamentos = [h.get('adjustedClose') or h.get('close')
                       for h in historico]
        score = calcular_score_brapi(fechamentos)
        if score is None:
            continue
        registros.append(_registro(item.get('symbol'), FONTE_BRAPI, score,
                                   item.get('regularMarketPrice')))
    return registros


# Token da brapi: inserido pelo usuário na GUI (botão "Token brapi" do
# painel) e guardado localmente, fora do repositório, junto do cache
# do gráfico (~/.arca/). O usuário nunca mexe em variável de ambiente.
def caminho_token_brapi():
    return os.path.join(os.path.expanduser('~'), '.arca', 'brapi_token')


def carregar_token_brapi():
    try:
        with open(caminho_token_brapi(), encoding='utf-8') as arquivo:
            return arquivo.read().strip() or None
    except OSError:
        return None


def salvar_token_brapi(token):
    token = (token or '').strip()
    if not token or any(c.isspace() for c in token):
        raise ValueError('token inválido: cole a chave sem espaços')
    caminho = caminho_token_brapi()
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, 'w', encoding='utf-8') as arquivo:
        arquivo.write(token)
    try:  # só o dono lê (no Windows é best-effort)
        os.chmod(caminho, 0o600)
    except OSError:
        pass
    return token


def remover_token_brapi():
    try:
        os.remove(caminho_token_brapi())
    except OSError:
        pass


def coletar_brapi(token=None):
    cache, timestamp = _ler_cache_brapi()
    if cache and time.time() - timestamp < VALIDADE_CACHE_BRAPI_SEGUNDOS:
        _ULTIMA_AQUISICAO[FONTE_BRAPI] = timestamp
        return cache
    try:
        registros = _coletar_brapi_rede(token=token)
    except ErroFonte:
        if cache:
            _ULTIMA_AQUISICAO[FONTE_BRAPI] = timestamp
            return cache
        raise
    agora = time.time()
    _salvar_cache_brapi(registros, agora)
    _ULTIMA_AQUISICAO[FONTE_BRAPI] = agora
    return registros


def _coletar_brapi_rede(token=None):
    # A brapi exige token (gratuito) para histórico fora dos tickers de
    # teste (PETR4/MGLU3/VALE3/...): sem ele a API responde 401.
    token = token or carregar_token_brapi()
    if not token:
        raise ErroFonte(
            'brapi exige token gratuito para o histórico completo: crie '
            'uma chave em https://brapi.dev/dashboard e insira pelo '
            'botão "Token brapi" deste painel.')
    headers = {'Authorization': 'Bearer ' + token}
    lista = _http_json(
        'https://brapi.dev/api/quote/list?sortBy=volume&sortOrder=desc'
        '&limit=%d' % BRAPI_TOP_VOLUME, headers=headers)
    tickers = [s['stock'] for s in lista.get('stocks', []) if s.get('stock')]
    if not tickers:
        raise ErroFonte('brapi não retornou a lista de ativos')
    registros = []
    for i in range(0, len(tickers), BRAPI_LOTE):
        lote = tickers[i:i + BRAPI_LOTE]
        dados = _http_json(
            'https://brapi.dev/api/quote/%s?range=2y&interval=1d'
            % ','.join(lote), headers=headers)
        registros.extend(normalizar_brapi(dados.get('results', [])))
    if not registros:
        raise ErroFonte('brapi não retornou histórico suficiente')
    return registros


COLETORES = {
    FONTE_TRADINGVIEW: coletar_tradingview,
    FONTE_BRAPI: coletar_brapi,
}


def coletar_todas():
    """{fonte: {'registros': [...], 'erro': str|None}}; uma fonte que
    falha não derruba as outras nem a página."""
    resultado = {}
    for fonte in FONTES:
        try:
            resultado[fonte] = {'registros': COLETORES[fonte](),
                                'erro': None,
                                'coletado_em': ultima_aquisicao(fonte)}
        except ErroFonte as erro:
            resultado[fonte] = {'registros': [], 'erro': str(erro),
                                'coletado_em': None}
        except Exception as erro:  # rede/serviço fora do ar etc.
            resultado[fonte] = {'registros': [],
                                'erro': 'erro inesperado: %s' % erro,
                                'coletado_em': None}
    return resultado


# ------------------------------------------------------------- ranking/converge
def top_compra(registros, n=10):
    compras = [r for r in registros if r['recomendacao'] == COMPRA]
    return sorted(compras, key=lambda r: -r['score'])[:n]


def top_venda(registros, n=10):
    vendas = [r for r in registros if r['recomendacao'] == VENDA]
    return sorted(vendas, key=lambda r: r['score'])[:n]


def convergencias(por_fonte):
    """{ticker: {'recomendacao': Compra|Venda, 'fontes': [...]}}.

    Convergente = pelo menos 2 fontes disponíveis concordam em Compra
    ou em Venda para o mesmo ticker (Neutro não conta como convergência).
    """
    votos = {}
    for fonte, dados in por_fonte.items():
        for registro in dados.get('registros', []):
            if registro['recomendacao'] == NEUTRO:
                continue
            chave = (registro['ticker'], registro['recomendacao'])
            votos.setdefault(chave, []).append(fonte)
    resultado = {}
    for (ticker, recomendacao), fontes in votos.items():
        if len(fontes) >= 2:
            resultado[ticker] = {'recomendacao': recomendacao,
                                 'fontes': sorted(fontes)}
    return resultado
