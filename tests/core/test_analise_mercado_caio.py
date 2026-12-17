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
