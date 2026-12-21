# -*- coding: utf-8 -*-
"""Fixtures dos testes de tests/unit/ (sem HMI).

Só o isolamento do token da brapi. Não há override de window/
teardown aqui: window não é autouse (tests/conftest.py), então
teste core que não declara window/harness não lança o app.
Quem precisa do token isolado pede a fixture ou usa
pytestmark = pytest.mark.usefixtures("_token_isolado").
"""
import pytest

import core.RecomendacoesMercado as Rec


@pytest.fixture
def _token_isolado(tmp_path, monkeypatch):
    # Token da brapi isolado em tmp: teste nunca lê/grava o real (~/.arca).
    caminho = str(tmp_path / 'brapi_token')
    monkeypatch.setattr(Rec, 'caminho_token_brapi', lambda: caminho)
    cache = str(tmp_path / 'tradingview_cache.json')
    monkeypatch.setattr(Rec, 'caminho_cache_tradingview', lambda: cache)
    cache_brapi = str(tmp_path / 'brapi_cache.json')
    monkeypatch.setattr(Rec, 'caminho_cache_brapi', lambda: cache_brapi)
    return caminho
