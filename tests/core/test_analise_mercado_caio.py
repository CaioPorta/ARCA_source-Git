"""
Testes unitários do mecanismo da Análise do Mercado — Modelo Cabrero
(core/AnaliseMercadoCaio.py), com dados sintéticos, sem rede e sem GUI.
"""
import numpy as np
import pandas as pd
import pytest

from core import AnaliseMercadoCaio as amc


def _serie(valores):
    indice = pd.date_range("2020-01-01", periods=len(valores), freq="MS")
    return pd.Series(valores, index=indice, dtype=float)


def test_correlacao_ponderada_perfeita_e_inversa():
    x = _serie([1, 2, 3, 4, 5])
    w = _serie([1, 1, 1, 1, 1])
    assert amc.correlacao_ponderada(x, x * 2, w) == pytest.approx(1.0)
    assert amc.correlacao_ponderada(x, -x, w) == pytest.approx(-1.0)


def test_correlacao_ponderada_respeita_pesos():
    # O último ponto quebra a relação; com peso ~0 nele, r volta a ~1.
    x = _serie([1, 2, 3, 4, 100])
    y = _serie([1, 2, 3, 4, -100])
    w_sem_peso = _serie([1, 1, 1, 1, 1])
    w_com_peso = _serie([1, 1, 1, 1, 0.0000001])
    assert amc.correlacao_ponderada(x, y, w_sem_peso) < 0
    assert amc.correlacao_ponderada(x, y, w_com_peso) == pytest.approx(1.0, abs=0.01)


def test_z_ponderado_media_zero_e_desvio_um():
    serie = _serie([10, 12, 14, 16, 18, 20])
    pesos = _serie([1, 1, 0.25, 0.25, 1, 1])
    z = amc.z_ponderado(serie, pesos)
    assert np.average(z, weights=pesos) == pytest.approx(0.0, abs=1e-9)
    assert np.sqrt(np.average(z ** 2, weights=pesos)) == pytest.approx(1.0)


def test_preparar_curvas_razao_e_pesos():
    meses = pd.date_range("2014-01-01", periods=36, freq="MS")
    df = pd.DataFrame({
        "admissoes": 1000.0,
        "desligamentos": 900.0,   # razão constante de 90%
        "ibovespa": np.linspace(50000, 80000, 36),
    }, index=meses)
    curvas = amc.preparar_curvas(df)
    assert curvas["razao_12m"].dropna().iloc[-1] == pytest.approx(90.0)
    assert curvas["derivada_razao"].dropna().abs().max() == pytest.approx(0.0)
    # Dilma 2 (jan/2015-ago/2016) com peso reduzido; fora dela, peso 1.
    assert curvas.loc[pd.Timestamp("2015-06-01"), "peso"] == amc.PESO_REDUZIDO
    assert curvas.loc[pd.Timestamp("2014-06-01"), "peso"] == 1.0


def test_defasagem_otima_encontra_defasagem_conhecida():
    # ibov_mm6 é a derivada_mm6 adiantada de 3 meses e invertida:
    # a defasagem ótima deve ser -3 (bolsa 3 meses antes), com r = -1.
    rng = np.random.RandomState(42)
    base = pd.Series(rng.randn(120),
                     index=pd.date_range("2010-01-01", periods=120, freq="MS"))
    df = pd.DataFrame({
        "derivada_mm6": base,
        "ibov_mm6": -base.shift(-3),
        "peso": 1.0,
    })
    otima, r_otimo, resultados = amc.defasagem_otima(df)
    assert otima == -3
    assert r_otimo == pytest.approx(-1.0)
    assert set(resultados) == set(range(-24, 25))


def test_coleta_falha_de_rede_vira_erro_claro(monkeypatch):
    def urlopen_quebrado(*args, **kwargs):
        raise OSError("sem rede")

    monkeypatch.setattr(amc.urllib.request, "urlopen", urlopen_quebrado)
    with pytest.raises(amc.ErroColetaDados):
        amc.coletar_dados(timeout=1)


def test_cor_por_angulo_escala_verde_ao_vermelho():
    assert amc.cor_por_angulo(0) == "#90ee90"     # verde claro
    assert amc.cor_por_angulo(10) != "#f44336"    # toque suave: longe do vermelho
    assert amc.cor_por_angulo(90) == "#f44336"    # perpendicular: vermelho
    # Fora da faixa, satura nos extremos.
    assert amc.cor_por_angulo(-5) == amc.cor_por_angulo(0)
    assert amc.cor_por_angulo(120) == amc.cor_por_angulo(90)
    # Canal verde cai monotonicamente: a cor esquenta com o ângulo.
    verdes = [int(amc.cor_por_angulo(a)[3:5], 16)
              for a in (0, 15, 30, 45, 60, 75, 90)]
    assert verdes == sorted(verdes, reverse=True)


def test_cruzamento_perpendicular_e_vermelho():
    # Inclinações +1 e -1 dz/mês: tangentes a +45° e -45°, ângulo de 90°.
    cruzamentos = amc.cruzamentos_curvas([0.0, 1.0], [1.0, 0.0])
    assert len(cruzamentos) == 1
    cruzamento = cruzamentos[0]
    assert cruzamento["posicao"] == pytest.approx(0.5)
    assert cruzamento["y"] == pytest.approx(0.5)
    assert cruzamento["angulo_graus"] == pytest.approx(90.0)
    assert cruzamento["cor"] == "#f44336"


def test_cruzamento_suave_e_verde():
    # Inclinações rasas e opostas: curvas quase se encostam, ângulo pequeno.
    cruzamentos = amc.cruzamentos_curvas([0.0, 0.02], [0.02, 0.0])
    assert len(cruzamentos) == 1
    assert cruzamentos[0]["angulo_graus"] < 10.0
    assert cruzamentos[0]["cor"] != "#f44336"


def test_cruzamentos_interpolacao_e_nan():
    # y1 sobe de 0 a 3 em 3 meses; y2 constante em 1: cruza em posicao 1.
    cruzamentos = amc.cruzamentos_curvas(
        [0.0, 1.5, 3.0, float("nan"), 0.0], [1.0, 1.0, 1.0, 1.0, 1.0])
    assert len(cruzamentos) == 1  # segmento com NaN não gera cruzamento
    assert cruzamentos[0]["posicao"] == pytest.approx(2.0 / 3.0)
    assert cruzamentos[0]["y"] == pytest.approx(1.0)


def test_sem_cruzamento_sem_bolinha():
    assert amc.cruzamentos_curvas([2.0, 3.0, 4.0], [0.0, 1.0, 2.0]) == []


def test_cor_por_angulo_normalizada_pelo_maximo():
    # Máximo da série fica vermelho, mesmo abaixo de 90° absolutos.
    assert amc.cor_por_angulo(67.6, angulo_maximo=67.6) == "#f44336"
    assert amc.cor_por_angulo(0, angulo_maximo=67.6) == "#90ee90"
    # Metade do máximo = metade da escala absoluta (45°).
    assert amc.cor_por_angulo(33.8, angulo_maximo=67.6) \
        == amc.cor_por_angulo(45)
    # Acima do máximo satura; máximo zero/negativo não divide por zero.
    assert amc.cor_por_angulo(80, angulo_maximo=67.6) == "#f44336"
    assert amc.cor_por_angulo(0, angulo_maximo=0) == "#90ee90"


def test_cruzamentos_cor_normalizada_pelo_maximo():
    # Cruzamentos: um suave (~2,3°) e um fechado (~72°). Na escala
    # absoluta nenhum é vermelho; normalizada, o mais fechado é.
    y1 = [0.0, 0.02, 0.0, 1.0]
    y2 = [0.02, 0.0, 0.5, 0.0]
    absolutos = amc.cruzamentos_curvas(y1, y2)
    normalizados = amc.cruzamentos_curvas(
        y1, y2, normalizar_cor_pelo_maximo=True)
    assert len(normalizados) == 3
    mais_fechado = max(normalizados, key=lambda c: c["angulo_graus"])
    assert mais_fechado["cor"] == "#f44336"
    assert all(c["cor"] != "#f44336" for c in absolutos)
    # Ângulos/posições não mudam com a normalização, só a cor.
    assert [c["angulo_graus"] for c in normalizados] \
        == [c["angulo_graus"] for c in absolutos]


def test_cruzamento_unico_normalizado_e_vermelho():
    # Um único cruzamento é o máximo da série: vermelho, mesmo suave.
    cruzamentos = amc.cruzamentos_curvas(
        [0.0, 0.02], [0.02, 0.0], normalizar_cor_pelo_maximo=True)
    assert len(cruzamentos) == 1
    assert cruzamentos[0]["angulo_graus"] < 10.0
    assert cruzamentos[0]["cor"] == "#f44336"


def test_cruzamentos_direcao_e_borda():
    # y1 sobe cruzando y2 (subindo) e depois cai cruzando de volta
    # (descendo): bolinha nos dois sentidos, borda verde/vermelha.
    cruzamentos = amc.cruzamentos_curvas(
        [0.0, 2.0, 0.0], [1.0, 1.0, 1.0])
    assert [c["direcao"] for c in cruzamentos] == ["subindo", "descendo"]
    assert amc.COR_BORDA_CRUZAMENTO["subindo"] == "#00e676"
    assert amc.COR_BORDA_CRUZAMENTO["descendo"] == "#ff1744"
    # Preenchimento continua só pelo ângulo, igual nas duas direções.
    for cruzamento in cruzamentos:
        assert cruzamento["cor"] == amc.cor_por_angulo(
            cruzamento["angulo_graus"])
    # Filtro por direção.
    so_descendo = amc.cruzamentos_curvas(
        [0.0, 2.0, 0.0], [1.0, 1.0, 1.0], direcao="descendo")
    assert len(so_descendo) == 1
    assert so_descendo[0]["direcao"] == "descendo"
    with pytest.raises(ValueError):
        amc.cruzamentos_curvas([0.0, 1.0], [1.0, 0.0], direcao="lado")


def test_normalizacao_global_entre_direcoes():
    # O máximo global normaliza o preenchimento dos dois sentidos:
    # o cruzamento mais fechado fica vermelho e o suave, claro.
    y1 = [0.0, 0.02, 0.0, 1.0]
    y2 = [0.02, 0.0, 0.5, 0.0]
    normalizados = amc.cruzamentos_curvas(
        y1, y2, normalizar_cor_pelo_maximo=True)
    mais_fechado = max(normalizados, key=lambda c: c["angulo_graus"])
    assert mais_fechado["cor"] == "#f44336"
    suave = min(normalizados, key=lambda c: c["angulo_graus"])
    assert suave["cor"] != "#f44336"


def test_eventos_cataclismicos_estrutura_e_alias():
    # Cada evento é (nome, início, fim, peso) válido; alias antigo derivado.
    amc.validar_eventos_cataclismicos(amc.EVENTOS_CATACLISMICOS)
    assert amc.EPISODIOS_PESO_REDUZIDO == [
        (inicio, fim) for _n, inicio, fim, _p in amc.EVENTOS_CATACLISMICOS]
    assert all(peso == amc.PESO_REDUZIDO
               for _n, _i, _f, peso in amc.EVENTOS_CATACLISMICOS)


def test_eventos_cataclismicos_validacao():
    with pytest.raises(ValueError):
        amc.validar_eventos_cataclismicos([("X", "2020-13", "2020-12", 0.25)])
    with pytest.raises(ValueError):
        amc.validar_eventos_cataclismicos([("X", "2020-12", "2020-01", 0.25)])
    with pytest.raises(ValueError):
        amc.validar_eventos_cataclismicos([("X", "2020-01", "2020-12", 1.5)])
    with pytest.raises(ValueError):
        amc.validar_eventos_cataclismicos([("X", "2020-01", "2020-12")])


def test_adicionar_evento_cataclismico_hipotetico():
    # Adicionar um evento é só uma linha nova na lista.
    meses = pd.date_range("2019-01-01", periods=36, freq="MS")
    df = pd.DataFrame({"admissoes": 1000.0, "desligamentos": 900.0,
                       "ibovespa": np.linspace(50000, 80000, 36)},
                      index=meses)
    eventos = amc.EVENTOS_CATACLISMICOS + [
        ("Evento hipotético", "2019-06", "2019-08", 0.1)]
    curvas = amc.preparar_curvas(df, eventos=eventos)
    assert curvas.loc[pd.Timestamp("2019-07-01"), "peso"] == 0.1
    assert curvas.loc[pd.Timestamp("2019-09-01"), "peso"] == 1.0


def _df_bruto_sintetico(meses=240, ruido=0.0, semente=7):
    """Dados brutos onde ibov_var12 é a derivada da razão adiantada de
    1 mês e invertida (com ruído opcional): a relação existe já sem
    suavização, então a MM ótima deve ser a menor (empate técnico)."""
    rng = np.random.RandomState(semente)
    indice = pd.date_range("2005-01-01", periods=meses, freq="MS")
    # Razão 12m oscilando; admissões constantes, desligamentos seguem
    # a razão (soma 12m aproxima a razão mensal aqui).
    razao = 90 + 5 * np.sin(np.arange(meses) / 9.0) \
        + rng.randn(meses) * ruido
    admissoes = pd.Series(1000.0, index=indice)
    desligamentos = admissoes * razao / 100.0
    # Ibovespa: var12 proporcional a -derivada da razão adiantada 1 mês.
    derivada = pd.Series(razao, index=indice).diff()
    var12 = -20 * derivada.shift(-1)
    nivel = 50000 * np.exp(np.cumsum(
        np.log1p(var12.fillna(0).values / 100.0) / 12.0))
    return pd.DataFrame({"admissoes": admissoes,
                         "desligamentos": desligamentos,
                         "ibovespa": nivel}, index=indice)


def test_mm_otima_defasagem_padrao_e_inteiros():
    df = _df_bruto_sintetico()
    mm, r, resultados = amc.mm_otima_para_defasagem(df)
    assert set(resultados) == set(range(amc.MM_MINIMA, amc.MM_MAXIMA + 1))
    assert isinstance(mm, int) and amc.MM_MINIMA <= mm <= amc.MM_MAXIMA
    assert r == resultados[mm]
    # Defasagem padrão é -1 mês.
    assert amc.DEFASAGEM_PADRAO == -1
    mm_explicito, r_explicito, _ = amc.mm_otima_para_defasagem(
        df, defasagem=-1)
    assert (mm, r) == (mm_explicito, r_explicito)
    # Só meses inteiros: fração e fora da faixa são erro claro.
    with pytest.raises(ValueError):
        amc.mm_otima_para_defasagem(df, defasagem=-1.5)
    with pytest.raises(ValueError):
        amc.mm_otima_para_defasagem(df, defasagem=25)
    with pytest.raises(ValueError):
        amc.preparar_curvas(df, janela_mm=6.5)


def test_mm_otima_empate_tecnico_escolhe_menor_janela():
    # Sem ruído, várias MM têm |r| quase igual (platô): a escolhida é
    # a menor dentro do epsilon do máximo, nunca uma maior empatada.
    df = _df_bruto_sintetico(ruido=0.0)
    mm, r, resultados = amc.mm_otima_para_defasagem(df, defasagem=-1)
    maior = max(abs(v) for v in resultados.values())
    candidatas = [j for j, v in resultados.items()
                  if abs(v) >= maior - amc.EPSILON_EMPATE_MM]
    assert mm == min(candidatas)


def test_analisar_com_cache_e_mm_dinamica():
    df = _df_bruto_sintetico(ruido=0.3)
    resultado = amc.analisar(dados_brutos=df)   # defasagem padrão -1
    assert resultado["defasagem"] == -1
    assert resultado["defasagem_otima"] == -1   # compatibilidade
    assert resultado["dados_brutos"] is df      # cache reaproveitável
    mm = resultado["mm_otima"]
    assert resultado["r_otimo"] == resultado["correlacoes_mm"][mm]
    # Curvas preparadas com a MM escolhida (nomes novo e antigo iguais).
    curvas = resultado["dados"]
    pd.testing.assert_series_equal(
        curvas["derivada_mm"], curvas["derivada_mm6"], check_names=False)
    esperado = curvas["derivada_razao"].rolling(mm, center=True).mean()
    pd.testing.assert_series_equal(
        curvas["derivada_mm"], esperado, check_names=False)
    # Trocar a defasagem reaproveita o cache, sem recoletar.
    outro = amc.analisar(defasagem=3, dados_brutos=df)
    assert outro["defasagem"] == 3
    assert set(outro["correlacoes_mm"]) == set(range(1, 25))
