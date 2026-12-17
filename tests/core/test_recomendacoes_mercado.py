# -*- coding: utf-8 -*-
"""Testes unitários de core/RecomendacoesMercado (sem rede, sem GUI)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'app'))

import core.RecomendacoesMercado as Rec


def _reg(ticker, fonte, score):
    return {'ticker': ticker, 'fonte': fonte, 'score': score,
            'recomendacao': Rec.classificar(score), 'preco': None}


def test_classificar_buckets():
    assert Rec.classificar(0.9) == Rec.COMPRA
    assert Rec.classificar(0.1) == Rec.NEUTRO
    assert Rec.classificar(0.0) == Rec.NEUTRO
    assert Rec.classificar(-0.1) == Rec.NEUTRO
    assert Rec.classificar(-0.9) == Rec.VENDA
    assert Rec.classificar(None) == Rec.NEUTRO


def test_normalizar_tradingview():
    payload = {'data': [
        {'s': 'BMFBOVESPA:PETR4', 'd': ['PETR4', 38.9, 0.65]},
        {'s': 'BMFBOVESPA:VALE3', 'd': ['VALE3', 54.6, -0.42]},
        {'s': 'BMFBOVESPA:XXXX3', 'd': ['XXXX3', 1.0, None]},
    ]}
    registros = Rec.normalizar_tradingview(payload)
    assert [r['ticker'] for r in registros] == ['PETR4', 'VALE3']
    assert registros[0]['recomendacao'] == Rec.COMPRA
    assert registros[1]['recomendacao'] == Rec.VENDA


def test_score_brapi_tendencia_alta_e_baixa():
    alta = [10.0 + i * 0.1 for i in range(250)]
    baixa = [35.0 - i * 0.1 for i in range(250)]
    assert Rec.calcular_score_brapi(alta) > 0.5
    assert Rec.calcular_score_brapi(baixa) < -0.5
    assert Rec.calcular_score_brapi([10.0] * 30) is None


def test_normalizar_brapi():
    resultados = [{
        'symbol': 'PETR4', 'regularMarketPrice': 38.9,
        'historicalDataPrice': [
            {'close': 10.0 + i * 0.1, 'adjustedClose': 10.0 + i * 0.1}
            for i in range(250)],
    }, {'symbol': 'SEM3', 'regularMarketPrice': 1.0,
        'historicalDataPrice': []}]
    registros = Rec.normalizar_brapi(resultados)
    assert len(registros) == 1
    assert registros[0]['ticker'] == 'PETR4'
    assert registros[0]['recomendacao'] == Rec.COMPRA


def test_top_compra_venda():
    registros = [_reg('A%d' % i, 'F', 0.2 + i * 0.05) for i in range(15)]
    registros += [_reg('V%d' % i, 'F', -0.2 - i * 0.05) for i in range(15)]
    registros.append(_reg('NEUTRO3', 'F', 0.0))
    compras = Rec.top_compra(registros)
    vendas = Rec.top_venda(registros)
    assert len(compras) == 10 and compras[0]['ticker'] == 'A14'
    assert len(vendas) == 10 and vendas[0]['ticker'] == 'V14'
    assert all(r['recomendacao'] == Rec.COMPRA for r in compras)


def test_convergencias():
    por_fonte = {
        Rec.FONTE_TRADINGVIEW: {'erro': None, 'registros': [
            _reg('PETR4', Rec.FONTE_TRADINGVIEW, 0.6),
            _reg('VALE3', Rec.FONTE_TRADINGVIEW, -0.6),
            _reg('ITUB4', Rec.FONTE_TRADINGVIEW, 0.0)]},
        Rec.FONTE_BRAPI: {'erro': None, 'registros': [
            _reg('PETR4', Rec.FONTE_BRAPI, 0.4),
            _reg('VALE3', Rec.FONTE_BRAPI, 0.4),
            _reg('ITUB4', Rec.FONTE_BRAPI, 0.0)]},
        Rec.FONTE_INVESTING: {'erro': 'indisponível', 'registros': []},
    }
    convergentes = Rec.convergencias(por_fonte)
    assert set(convergentes) == {'PETR4'}
    assert convergentes['PETR4']['recomendacao'] == Rec.COMPRA
    assert len(convergentes['PETR4']['fontes']) == 2


def test_investing_indisponivel_sem_dados_inventados():
    try:
        Rec.coletar_investing()
        assert False, 'deveria levantar ErroFonte'
    except Rec.ErroFonte as erro:
        assert 'API pública' in str(erro)


def test_coletar_todas_isola_falha(monkeypatch):
    monkeypatch.setitem(Rec.COLETORES, Rec.FONTE_TRADINGVIEW,
                        lambda: [_reg('PETR4', Rec.FONTE_TRADINGVIEW, 0.5)])
    monkeypatch.setitem(Rec.COLETORES, Rec.FONTE_BRAPI,
                        lambda: (_ for _ in ()).throw(Rec.ErroFonte('caiu')))
    resultado = Rec.coletar_todas()
    assert resultado[Rec.FONTE_TRADINGVIEW]['erro'] is None
    assert resultado[Rec.FONTE_BRAPI]['erro'] == 'caiu'
    assert resultado[Rec.FONTE_INVESTING]['registros'] == []
