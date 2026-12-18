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
    }
    convergentes = Rec.convergencias(por_fonte)
    assert set(convergentes) == {'PETR4'}
    assert convergentes['PETR4']['recomendacao'] == Rec.COMPRA
    assert len(convergentes['PETR4']['fontes']) == 2


def test_coletar_todas_isola_falha(monkeypatch):
    monkeypatch.setitem(Rec.COLETORES, Rec.FONTE_TRADINGVIEW,
                        lambda: [_reg('PETR4', Rec.FONTE_TRADINGVIEW, 0.5)])
    monkeypatch.setitem(Rec.COLETORES, Rec.FONTE_BRAPI,
                        lambda: (_ for _ in ()).throw(Rec.ErroFonte('caiu')))
    resultado = Rec.coletar_todas()
    assert resultado[Rec.FONTE_TRADINGVIEW]['erro'] is None
    assert resultado[Rec.FONTE_BRAPI]['erro'] == 'caiu'
    assert set(resultado) == set(Rec.FONTES)


# ------------------------------------------------- conexão com as APIs / offline
# (review da PR #9: o que vale testar é a conexão com a API, a
# recuperação dos dados e o comportamento sem internet — a rede é
# simulada no urlopen, sem depender de serviço externo no CI.)
import io
import json
import urllib.error

import pytest


class _RespostaFake(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
        return False


def _urlopen_ok(payload, capturado=None):
    def fake(req, timeout=None):
        if capturado is not None:
            capturado['url'] = req.full_url
            capturado['timeout'] = timeout
            capturado['corpo'] = (json.loads(req.data.decode('utf-8'))
                                  if req.data else None)
            capturado['headers'] = dict(req.header_items())
        return _RespostaFake(json.dumps(payload).encode('utf-8'))
    return fake


def test_api_tradingview_conexao_e_recuperacao(monkeypatch):
    capturado = {}
    payload = {'data': [
        {'s': 'BMFBOVESPA:PETR4', 'd': ['PETR4', 38.9, 0.65]},
        {'s': 'BMFBOVESPA:VALE3', 'd': ['VALE3', 54.6, -0.42]}]}
    monkeypatch.setattr(Rec.urllib.request, 'urlopen',
                        _urlopen_ok(payload, capturado))
    registros = Rec.coletar_tradingview()
    assert [r['ticker'] for r in registros] == ['PETR4', 'VALE3']
    assert 'scanner.tradingview.com' in capturado['url']
    # Sinal mensal (horizonte > 6 meses) e timeout finito: sem rede a
    # coleta falha em tempo limitado, não trava o app.
    assert 'Recommend.All|1M' in capturado['corpo']['columns']
    assert capturado['timeout'] and capturado['timeout'] <= 60


def test_api_brapi_conexao_e_recuperacao(monkeypatch):
    monkeypatch.setenv('BRAPI_TOKEN', 'token-de-teste')
    chamadas = []

    def fake(req, timeout=None):
        chamadas.append(req.full_url)
        assert req.get_header('Authorization') == 'Bearer token-de-teste'
        if '/quote/list' in req.full_url:
            payload = {'stocks': [{'stock': 'PETR4'}]}
        else:
            payload = {'results': [{
                'symbol': 'PETR4', 'regularMarketPrice': 38.9,
                'historicalDataPrice': [
                    {'close': 10.0 + i * 0.1,
                     'adjustedClose': 10.0 + i * 0.1}
                    for i in range(250)]}]}
        return _RespostaFake(json.dumps(payload).encode('utf-8'))

    monkeypatch.setattr(Rec.urllib.request, 'urlopen', fake)
    registros = Rec.coletar_brapi()
    assert [r['ticker'] for r in registros] == ['PETR4']
    assert len(chamadas) == 2  # lista de ativos + histórico


def test_api_brapi_sem_token_nao_chama_rede(monkeypatch):
    monkeypatch.delenv('BRAPI_TOKEN', raising=False)

    def proibido(req, timeout=None):
        raise AssertionError('não deveria chamar a rede sem token')

    monkeypatch.setattr(Rec.urllib.request, 'urlopen', proibido)
    with pytest.raises(Rec.ErroFonte, match='BRAPI_TOKEN'):
        Rec.coletar_brapi()


@pytest.mark.parametrize('falha', [
    urllib.error.URLError('sem internet'),
    urllib.error.HTTPError('https://x', 401, 'Unauthorized', None, None),
    TimeoutError('tempo esgotado'),
])
def test_api_offline_vira_erro_fonte(monkeypatch, falha):
    def fake(req, timeout=None):
        raise falha

    monkeypatch.setattr(Rec.urllib.request, 'urlopen', fake)
    with pytest.raises(Rec.ErroFonte):
        Rec.coletar_tradingview()


def test_api_resposta_invalida_vira_erro_fonte(monkeypatch):
    monkeypatch.setattr(
        Rec.urllib.request, 'urlopen',
        lambda req, timeout=None: _RespostaFake(b'<html>erro</html>'))
    with pytest.raises(Rec.ErroFonte):
        Rec.coletar_tradingview()


def test_api_lista_vazia_vira_erro_fonte(monkeypatch):
    monkeypatch.setattr(Rec.urllib.request, 'urlopen',
                        _urlopen_ok({'data': []}))
    with pytest.raises(Rec.ErroFonte, match='vazia'):
        Rec.coletar_tradingview()


def test_sem_internet_coletar_todas_coerente(monkeypatch):
    # App sem internet: nenhuma fonte levanta exceção pra fora; o
    # resultado é coerente pra tela (erro por fonte, zero registros).
    def fake(req, timeout=None):
        raise urllib.error.URLError('sem internet')

    monkeypatch.setattr(Rec.urllib.request, 'urlopen', fake)
    monkeypatch.setenv('BRAPI_TOKEN', 'token-de-teste')
    resultado = Rec.coletar_todas()
    assert set(resultado) == set(Rec.FONTES)
    for dados in resultado.values():
        assert dados['registros'] == []
        assert dados['erro']
    assert Rec.convergencias(resultado) == {}
    assert Rec.top_compra(resultado[Rec.FONTE_TRADINGVIEW]['registros']) == []
