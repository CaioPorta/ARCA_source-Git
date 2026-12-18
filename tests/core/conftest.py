"""
Testes de core/ não abrem a interface gráfica do app.

As fixtures autouse `window` e `teardown` de tests/conftest.py lançam o
app inteiro; aqui elas são substituídas por versões vazias para os testes
desta pasta (API de recomendações com rede simulada e painel GUI isolado,
via qapp) rodarem sem abrir a janela principal.

Na PR #8 este arquivo foi removido junto com os unit tests do gráfico;
ele volta nesta PR porque os testes de recomendações moram em tests/core/.
"""
import pytest


@pytest.fixture(scope="function")
def window():
    yield None


@pytest.fixture(scope="function")
def teardown():
    yield
