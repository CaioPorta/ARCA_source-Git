# -*- coding: utf-8 -*-
"""get_data do yahoo_fin recebe start_date, não start."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'app'))

import pytest

import core.YahooFinance as YF

from tests.libs.core_helpers import criar_get_data_falso


@pytest.mark.cotacao_sem_stub
def test_get_cotacao_usa_start_date_do_yahoo_fin(monkeypatch):
    """
    GetCotacao chama get_data com o kwarg start_date do yahoo_fin.

    Condições iniciais:
    - Usuário pede a cotação de um ativo brasileiro, com internet
      disponível.

    Aspectos técnicos:
    - Internet e fonte de cotação simuladas, sem rede real.
    - Marker `cotacao_sem_stub` ativo.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Simular internet disponível e get_data capturando os kwargs.
    2 - Pedir a cotação de um ativo brasileiro.
    3 - Conferir kwarg start_date presente, start ausente e preço lido.
    """
    capturado = {}

    monkeypatch.setattr(YF.requests, 'get', lambda url, timeout: object())
    monkeypatch.setattr(YF, 'get_data',
                        criar_get_data_falso(capturado), raising=False)
    yahoo = YF.YahooFinance.__new__(YF.YahooFinance)
    yahoo.HMI = None
    # <ACTION> Pedir a cotação de PETR4 </ACTION>
    cotacao = yahoo.GetCotacao('PETR4', 'BRL')
    # <RESULT> get_data recebeu start_date e o preço veio do fechamento </RESULT>
    assert capturado['ticker'] == 'PETR4.SA'
    assert set(capturado['kwargs']) == {'start_date'}
    assert cotacao == 12.35
