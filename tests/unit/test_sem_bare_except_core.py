# -*- coding: utf-8 -*-
"""Testes unitários da remoção dos bare ``except:`` do core.

``DBManager.py`` e ``VersionChecker.py`` não têm mais ``except:``
nu (que engolia inclusive ``KeyboardInterrupt``/``SystemExit``):
cada handler nomeia as exceções esperadas e loga. Os de
``YahooFinance.py`` ficam para a PR das fontes externas frágeis,
que reescreve aquele arquivo.
"""

import ast
from pathlib import Path

from tests.libs.core_helpers import _manager_banco_vazio

REPO_ROOT = Path(__file__).resolve().parents[2]


def _bare_excepts(relpath):
    arvore = ast.parse((REPO_ROOT / relpath).read_text(encoding="utf-8"))
    return [no.lineno for no in ast.walk(arvore)
            if isinstance(no, ast.ExceptHandler) and no.type is None]


def test_unit_sem_bare_except_dbmanager_e_versionchecker():
    """
    Objetivo: nenhum ``except:`` nu resta em DBManager.py nem em
    VersionChecker.py.

    Condições iniciais:
    - Código-fonte do repositório, sem banco nem janela.

    Flags:
    - `--visual-check`: não compatível.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.

    Main test steps:
    1 - Ler os dois arquivos do core.
    """
    # <ACTION> Ler os dois arquivos do core </ACTION>
    # <RESULT> Nenhum handler sem tipo de exceção nos dois
    # </RESULT>
    assert _bare_excepts("src/app/core/DBManager.py") == []
    assert _bare_excepts("src/app/core/VersionChecker.py") == []


def test_unit_estoque_ausente_retorna_zero(tmp_path):
    """
    Objetivo: ativo sem tabela na corretora continua retornando
    estoque 0 (ausência esperada, agora com exceção nomeada e
    log em DEBUG em vez de ``except:`` nu).

    Condições iniciais:
    - Banco vazio conectado, sem nenhuma operação.

    Aspectos técnicos:
    - Manager novo, `QuoteRequest=None`; sem HMI/internet.

    Flags:
    - `--visual-check`: não compatível.
    - `--use-official-db`: compatível.
      - Sem efeito: banco temporário próprio.
    - `--no-teardown`: não compatível.

    Main test steps:
    1 - Consultar o estoque de um ativo inexistente.
    """
    manager = _manager_banco_vazio(tmp_path)
    # <ACTION> Consultar o estoque de um ativo inexistente </ACTION>
    # <RESULT> Retorna 0 sem levantar exceção </RESULT>
    assert manager.GetEstoque("Bolsa", "XP", "PETR4") == 0.
