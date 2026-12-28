# -*- coding: utf-8 -*-
"""tickers_nifty50 local lê o HTML via StringIO, sem FutureWarning."""
import os
import sys
from io import StringIO

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'app'))

import pandas as pd

import core.YahooFinance as YF


class _RespostaFalsa:
    text = "<table><tr><th>Symbol</th></tr></table>"


def test_tickers_nifty50_usa_stringio_no_read_html(monkeypatch):
    """
    A fonte NIFTY 50 entrega os símbolos ordenados lendo via StringIO.

    Condições iniciais:
    - Página de componentes do NIFTY 50 acessível, com a tabela de
      símbolos.

    Aspectos técnicos:
    - Rede e pd.read_html simulados, sem rede real: o read_html falso
      captura o argumento recebido e devolve a tabela pronta.
    - A versão do yahoo_fin passava o HTML literal e gerava
      FutureWarning do pandas; a local envolve o HTML em StringIO.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Simular a página do NIFTY 50 e capturar o read_html.
    2 - Pedir os tickers da fonte.
    3 - Conferir StringIO no read_html e símbolos ordenados.
    """
    capturado = {}

    def get_falso(url, headers, timeout):
        capturado['url'] = url
        capturado['headers'] = headers
        capturado['timeout'] = timeout
        return _RespostaFalsa()

    def read_html_falso(html):
        capturado['html'] = html
        return [pd.DataFrame({'Symbol': ['TCS.NS', 'INFY.NS']})]

    monkeypatch.setattr(YF.requests, 'get', get_falso)
    monkeypatch.setattr(YF.pd, 'read_html', read_html_falso)
    # <ACTION> Pedir os tickers do NIFTY 50 </ACTION>
    tickers = YF.tickers_nifty50()
    # <RESULT> HTML foi via StringIO e os símbolos vieram ordenados </RESULT>
    assert isinstance(capturado['html'], StringIO)
    assert capturado['html'].getvalue() == _RespostaFalsa.text
    assert capturado['url'] == (
        'https://finance.yahoo.com/quote/%5ENSEI/components?p=%5ENSEI')
    assert capturado['timeout'] == 5
    assert tickers == ['INFY.NS', 'TCS.NS']
