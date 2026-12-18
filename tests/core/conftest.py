"""
Testes de core/ não abrem a interface gráfica do app.

As fixtures autouse `window` e `teardown` de tests/conftest.py lançam o
app inteiro; aqui elas são substituídas por versões vazias para os testes
desta pasta (API de recomendações com rede simulada) rodarem sem abrir
a janela principal. Os testes de GUI do painel usam a HMI verdadeira e
moram em tests/ui/workflow/test_recomendacoes_cabrero.py.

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
