# -*- coding: utf-8 -*-
"""Helpers do Modelo Cabrero e das recomendações de mercado.

Dados sintéticos, registros mínimos, fakes de rede (urlopen) e
instalação de coletores offline usados pelos testes de
tests/core/test_recomendacoes_mercado.py e pelos testes de UI do
painel (test_modelo_cabrero.py, test_recomendacoes_cabrero.py,
test_nav_atalhos_header.py). Antes cada arquivo definia a sua
cópia; aqui fica uma só.
"""
import io
import json
import urllib.error

import pandas as pd

import core.AnaliseMercadoCaio as AnaliseMercadoCaio
import core.RecomendacoesMercado as Rec


def registro_recomendacao(ticker, fonte, score, preco):
    """Registro mínimo de recomendação; preco explícito por chamador
    (None nos testes core, 10.0 nos de UI, como nas cópias antigas)."""
    return {'ticker': ticker, 'fonte': fonte, 'score': score,
            'recomendacao': Rec.classificar(score), 'preco': preco}


def _resultado_minimo(defasagem=-1, dados_brutos=None, **_kwargs):
    indice = pd.date_range("2020-01-01", periods=24, freq="MS")
    dados = pd.DataFrame(
        {
            "z_derivada": [0.1 * (i % 5 - 2) for i in range(24)],
            "z_ibov": [0.1 * (2 - i % 5) for i in range(24)],
        },
        index=indice,
    )
    return {
        "dados": dados,
        "dados_brutos": dados_brutos if dados_brutos is not None else object(),
        "defasagem": defasagem,
        "mm_otima": 8,
        "r_otimo": -0.5,
    }


def _dados_brutos_sinteticos():
    indice = pd.date_range("1999-05-01", periods=330, freq="MS")
    return pd.DataFrame(
        {
            "admissoes": [1000 + i for i in range(330)],
            "desligamentos": [900 + i for i in range(330)],
            "ibovespa": [10000 * (1.01 ** i) for i in range(330)],
        },
        index=indice,
    )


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


def _urlopen_brapi(chamadas):
    """urlopen falso da brapi: lista de ativos + histórico."""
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
    return fake


def _urlopen_proibido(req, timeout=None):
    raise AssertionError('não deveria chamar a rede sem token')


def _urlopen_falha(falha):
    """urlopen falso que levanta a falha dada (offline/HTTP/timeout)."""
    def fake(req, timeout=None):
        raise falha
    return fake


def _urlopen_sem_internet(req, timeout=None):
    raise urllib.error.URLError('sem internet')


def coletor_offline(mensagem="sem internet (teste)"):
    """Coletor falso: sempre levanta ErroFonte com a mensagem dada."""
    def offline():
        raise Rec.ErroFonte(mensagem)
    return offline


def instalar_coletores_offline(monkeypatch,
                               mensagem="sem internet (teste)"):
    """Sem rede de verdade: todas as fontes viram coletor offline.

    Abrir a página do Modelo Cabrero dispara a coleta em thread;
    sem isto ela bate na TradingView/brapi reais e o resultado
    enfileirado pode cair no teste seguinte (QListWidget deletado).
    """
    for fonte in Rec.FONTES:
        monkeypatch.setitem(Rec.COLETORES, fonte,
                            coletor_offline(mensagem))


def coletar_sem_rede(timeout=60):
    """coletar_dados falso: sempre ErroColetaDados (sem rede)."""
    raise AnaliseMercadoCaio.ErroColetaDados("sem rede (teste)")


def criar_analisar_bloqueado(liberar):
    """analisar falso que espera o evento liberar e devolve o
    resultado mínimo (gif de loading visível enquanto espera)."""
    def analisar_bloqueado(defasagem=-1, dados_brutos=None, **_kwargs):
        liberar.wait(timeout=30)
        return _resultado_minimo(defasagem, dados_brutos)
    return analisar_bloqueado


def gravar_cache_tradingview(registros, timestamp):
    """Grava o cache do TradingView no caminho (isolado) atual."""
    Rec._salvar_cache_tradingview(registros, timestamp)


def gravar_cache_brapi(registros, timestamp):
    """Grava o cache da brapi no caminho (isolado) atual."""
    Rec._salvar_cache_brapi(registros, timestamp)
