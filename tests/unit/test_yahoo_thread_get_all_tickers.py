# -*- coding: utf-8 -*-
"""Thread_GetAllTickers pode ser chamada mais de uma vez."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'app'))

import core.YahooFinance as YF

from tests.libs.core_helpers import criar_thread_falsa


def test_thread_get_all_tickers_duas_chamadas(monkeypatch):
    """
    Chamar Thread_GetAllTickers duas vezes inicia duas threads.

    Condições iniciais:
    - Sem HMI, sem banco de usuário e sem internet; entradas sintéticas
      montadas no próprio teste.
    - Classe de thread de fundo substituída por falsa que só conta
      partidas; nenhuma thread nem rede real.

    Main test steps:
    1 - Substituir a thread de fundo por uma falsa que conta partidas.
    2 - Chamar o método duas vezes na mesma instância.
    3 - Conferir duas partidas e método ainda chamável.
    """
    partidas = []

    monkeypatch.setattr(YF, 'BP', criar_thread_falsa(partidas))
    yahoo = YF.YahooFinance.__new__(YF.YahooFinance)
    yahoo.HMI = None
    # <ACTION> Chamar Thread_GetAllTickers pela primeira vez </ACTION>
    yahoo.Thread_GetAllTickers()
    # <RESULT> Uma thread GetAllTickers iniciou </RESULT>
    assert partidas == ['GetAllTickers']
    # <ACTION> Chamar Thread_GetAllTickers pela segunda vez </ACTION>
    yahoo.Thread_GetAllTickers()
    # <RESULT> Segunda thread iniciou, sem TypeError </RESULT>
    assert partidas == ['GetAllTickers', 'GetAllTickers']
    assert callable(yahoo.Thread_GetAllTickers)
