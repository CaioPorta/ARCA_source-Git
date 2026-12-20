# -*- coding: utf-8 -*-
"""GetAllTickers preserva o primeiro ticker válido da lista."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'app'))

import pytest

import core.YahooFinance as YF

from tests.libs.core_helpers import criar_hmi_falsa


@pytest.mark.cotacao_sem_stub
def test_get_all_tickers_preserva_primeiro_ticker(monkeypatch):
    """
    O primeiro ticker válido não é descartado no parsing.

    Condições iniciais:
    - Fontes de ativos trazem tickers repetidos e inválidos.
    - Sem internet necessária.

    Aspectos técnicos:
    - Fontes e destino simulados; marker `cotacao_sem_stub` ativo.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Simular as fontes com tickers, duplicado, vazio e não-texto.
    2 - Executar GetAllTickers capturando a lista entregue ao DBManager.
    3 - Conferir lista ordenada, sem duplicado e com o primeiro ticker.
    """
    fontes = {
        'tickers_dow': ['ZZZ', 'AAA'],
        'tickers_ftse100': ['AAA', ''],
        'tickers_ftse250': [None],
        'tickers_ibovespa': ['PETR4'],
        'tickers_nasdaq': [],
        'tickers_nifty50': [],
        'tickers_niftybank': [],
        'tickers_other': ['  VALE3  '],
        'tickers_sp500': [],
    }
    for nome, tickers in fontes.items():
        monkeypatch.setattr(YF, nome, lambda tickers=tickers: tickers, raising=False)
    capturado = {}

    yahoo = YF.YahooFinance.__new__(YF.YahooFinance)
    yahoo.HMI = criar_hmi_falsa(capturado)
    # <ACTION> Executar GetAllTickers com as fontes simuladas </ACTION>
    yahoo.GetAllTickers()
    # <RESULT> AAA, o primeiro ticker válido, continua na lista </RESULT>
    assert capturado['tickers'] == ['AAA', 'PETR4', 'VALE3', 'ZZZ']
