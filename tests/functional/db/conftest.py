# -*- coding: utf-8 -*-
"""Fixtures dos testes de tests/functional/db/."""
from pathlib import Path

import pytest
import toml


@pytest.fixture
def login_tester():
    """Credenciais descartáveis de tests/assets/login_tester.toml."""
    login_file = (Path(__file__).resolve().parents[2] / "assets"
                  / "login_tester.toml")
    with open(login_file, "r") as f:
        return toml.load(f)


@pytest.fixture
def no_live_quotes(window):
    """Detach window.DBManager from the live quote-fetching machinery so DB methods stay pure.

    Única fixture deste padrão: antes havia uma cópia idêntica
    (_sem_cotacao_ao_vivo) em test_get_all_operacoes_none.py,
    com o mesmo nome da fixture autouse global de
    tests/conftest.py. Os dois arquivos pedem no_live_quotes.

    Emitting QuoteRequest signals runs GUI/quote-fetch code that crashes outside the app event loop,
    so crypto operations are exercised as isolated DB writes (the same condition a fresh manager with
    QuoteRequest=None provides)."""
    saved = window.DBManager.QuoteRequest
    window.DBManager.QuoteRequest = None
    yield
    window.DBManager.QuoteRequest = saved
