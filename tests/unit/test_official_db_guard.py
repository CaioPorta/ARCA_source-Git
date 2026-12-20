# -*- coding: utf-8 -*-
"""Trava do marker official_db_risks_to_be_modified.

Com ``--use-official-db``, o conftest pula (skip) todo teste marcado
``official_db_risks_to_be_modified``. Os dois testes que apagam a
conta oficial e a recriam vazia precisam manter o marker — remover
o decorator de um deles não pode desligar a proteção em silêncio.
"""
import ast
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

# (arquivo, função) dos testes que apagam a conta oficial.
DESTRUTIVOS = (
    ("tests/functional/ui/user_management/test_functionalities_user.py",
     "test_delete_account"),
    ("tests/functional/db/test_functionalities_db.py",
     "test_delete_user_db_com_users_db_ativo"),
)


def _markers(caminho_relativo, nome_teste):
    with open(os.path.join(RAIZ, caminho_relativo),
              encoding="utf-8") as fh:
        arvore = ast.parse(fh.read())
    for no in arvore.body:
        if isinstance(no, ast.FunctionDef) and no.name == nome_teste:
            return {ast.unparse(d) for d in no.decorator_list}
    raise AssertionError(f"{nome_teste} não encontrado em {caminho_relativo}")


def test_destrutivos_marcados_official_db_risks_to_be_modified():
    """Os dois destrutivos carregam o marker de risco ao banco oficial."""
    # <ACTION> Ler os decorators dos dois testes destrutivos </ACTION>
    # <RESULT> Ambos têm official_db_risks_to_be_modified </RESULT>
    for caminho, nome in DESTRUTIVOS:
        markers = _markers(caminho, nome)
        assert "pytest.mark.official_db_risks_to_be_modified" in markers, (
            f"{nome} sem marker official_db_risks_to_be_modified: "
            f"com --use-official-db ele apagaria a conta oficial")
