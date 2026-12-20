# -*- coding: utf-8 -*-
"""Testes da guarda do banco oficial (tests/libs/official_db_guard.py).

Objetivo: garantir que, com --use-official-db, todo teste que altera
o banco oficial seja pulado automaticamente — em especial os dois
que apagam a conta oficial e a recriam vazia.
"""

import ast
from pathlib import Path

from tests.libs.official_db_guard import (
    TESTES_QUE_ALTERAM_BANCO_OFICIAL, altera_banco_oficial)

REPO_ROOT = Path(__file__).resolve().parents[2]

_FLAGS = """
    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).
"""


def test_destrutivos_da_conta_oficial_estao_na_guarda():
    """
    Objetivo: os testes que apagam a conta oficial estão na lista de
    skip automático com --use-official-db, inclusive parametrizados.

    Condições iniciais:
    - Lista da guarda do banco oficial.
    - Sem internet necessária.
""" + _FLAGS + """
    Main test steps:
    1. Conferir test_delete_account na guarda.
    2. Conferir test_delete_user_db_com_users_db_ativo na guarda.
    3. Conferir um nome parametrizado e um teste fora da lista.
    """
    # <ACTION> Conferir os dois testes destrutivos na guarda. </ACTION>
    apaga_conta = altera_banco_oficial(
        "tests/functional/ui/user_management/test_functionalities_user.py",
        "test_delete_account")
    apaga_db = altera_banco_oficial(
        "tests/functional/db/test_functionalities_db.py",
        "test_delete_user_db_com_users_db_ativo")

    # <RESULT> Ambos estão na guarda. </RESULT>
    assert apaga_conta is True, "test_delete_account fora da guarda"
    assert apaga_db is True, (
        "test_delete_user_db_com_users_db_ativo fora da guarda")

    # <ACTION> Conferir nome parametrizado e teste fora da lista. </ACTION>
    parametrizado = altera_banco_oficial(
        "tests/functional/ui/user_management/test_functionalities_user.py",
        "test_delete_account[caso]")
    fora = altera_banco_oficial(
        "tests/functional/ui/workflow/test_workflow.py",
        "test_login")

    # <RESULT> Parametrizado entra; teste de leitura não. </RESULT>
    assert parametrizado is True, "nome parametrizado fora da guarda"
    assert fora is False, "teste fora da lista entrou na guarda"


def test_entradas_da_guarda_existem():
    """
    Objetivo: cada entrada da guarda aponta para uma função de teste
    existente, para renomear um teste não desligar a proteção.

    Condições iniciais:
    - Arquivos de teste do repositório.
    - Sem internet necessária.

    Aspectos técnicos:
    - Só lê arquivos do repositório (AST, sem importar os testes).
""" + _FLAGS + """
    Main test steps:
    1. Listar as funções de teste de cada arquivo citado na guarda.
    2. Conferir que nenhuma entrada ficou órfã.
    """
    # <ACTION> Listar as funções de cada arquivo citado. </ACTION>
    orfas = []
    for caminho, nome in sorted(TESTES_QUE_ALTERAM_BANCO_OFICIAL):
        arvore = ast.parse(
            (REPO_ROOT / caminho).read_text(encoding="utf-8"))
        funcoes = {
            no.name for no in arvore.body
            if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef))}
        if nome not in funcoes:
            orfas.append(f"{caminho}::{nome}")

    # <RESULT> Nenhuma entrada órfã. </RESULT>
    assert orfas == [], f"entradas da guarda sem teste: {orfas}"
