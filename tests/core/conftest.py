"""
Testes de core/ são unitários e não abrem a interface gráfica.

As fixtures autouse `window` e `teardown` de tests/conftest.py lançam o
app inteiro; aqui elas são substituídas por versões vazias para os testes
desta pasta rodarem sem GUI (e sem PyQt instalado, se for o caso).
"""
import pytest


@pytest.fixture(scope="function")
def window():
    yield None


@pytest.fixture(scope="function")
def teardown():
    yield
