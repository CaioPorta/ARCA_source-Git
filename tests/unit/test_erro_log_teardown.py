# -*- coding: utf-8 -*-
"""Testes da checagem de ERROR inesperado no teardown.

A fixture autouse em tests/conftest.py falha o teste se o app logar
ERROR+. Aqui só a lógica pura de
tests/libs/erro_log.py é exercitada, sem lançar a HMI.
"""

import logging

from tests.libs.erro_log import CapturaErrosLog, erros_inesperados
from tests.libs.core_helpers import _record


def test_erro_logado_e_inesperado():
    """
    Objetivo: ERROR logado pelo app é reportado como inesperado.

    Condições iniciais:
    - App registrou um erro.
    - Sem internet necessária.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1. <ACTION> Avaliar um ERROR capturado </ACTION>
       <RESULT> A mensagem volta como inesperada </RESULT>
    """
    # <ACTION> Avaliar um ERROR capturado </ACTION>
    inesperados = erros_inesperados(
        [_record("no such table: Perfil")])
    # <RESULT> A mensagem volta como inesperada </RESULT>
    assert inesperados == ["no such table: Perfil"]


def test_todos_os_erros_sao_inesperados():
    """
    Objetivo: nenhum ERROR é desculpado (não há marker de opt-out);
    todos os capturados são reportados, na ordem em que ocorreram.

    Condições iniciais:
    - App registrou dois erros.
    - Sem internet necessária.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1. <ACTION> Avaliar dois ERROR capturados </ACTION>
       <RESULT> As duas mensagens voltam como inesperadas </RESULT>
    """
    # <ACTION> Avaliar dois ERROR capturados </ACTION>
    inesperados = erros_inesperados([
        _record("GetDataDB sem conexão ativa: SELECT * FROM Perfil"),
        _record("ModifyDB sem conexão ativa: DELETE FROM Perfil"),
    ])
    # <RESULT> As duas mensagens voltam como inesperadas </RESULT>
    assert inesperados == [
        "GetDataDB sem conexão ativa: SELECT * FROM Perfil",
        "ModifyDB sem conexão ativa: DELETE FROM Perfil",
    ]


def test_handler_so_captura_error_ou_acima():
    """
    Objetivo: o handler da fixture ignora WARNING e captura ERROR.

    Condições iniciais:
    - App emite um aviso e um erro.
    - Sem internet necessária.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1. <ACTION> Emitir um WARNING e um ERROR no handler </ACTION>
       <RESULT> Só o ERROR fica registrado </RESULT>
    """
    captura = CapturaErrosLog()
    logger = logging.getLogger("APP.teste_erro_log")
    logger.addHandler(captura)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    try:
        # <ACTION> Emitir um WARNING e um ERROR no handler </ACTION>
        logger.warning("aviso qualquer")
        logger.error("erro qualquer")
    finally:
        logger.removeHandler(captura)
    # <RESULT> Só o ERROR fica registrado </RESULT>
    assert [r.getMessage() for r in captura.registros] == [
        "erro qualquer"]


def test_consumir_esperados_remove_so_o_trecho_declarado():
    """
    Objetivo: erro esperado consome só os ERROR do trecho declarado;
    qualquer outro ERROR continua inesperado no teardown.

    Condições iniciais:
    - App registrou dois erros, um deles esperado.
    - Sem internet necessária.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1. <ACTION> Consumir o trecho "Erro ModifyDB" de dois ERROR
       </ACTION>
       <RESULT> Só o ERROR declarado sai; o outro permanece
       </RESULT>
    """
    from tests.libs.erro_log import consumir_esperados

    registros = [
        _record("Erro ModifyDB: no such table: X"),
        _record("list index out of range"),
    ]
    # <ACTION> Consumir o trecho declarado </ACTION>
    consumidas = consumir_esperados(registros, "Erro ModifyDB")
    # <RESULT> Só o ERROR declarado foi consumido </RESULT>
    assert consumidas == ["Erro ModifyDB: no such table: X"]
    assert erros_inesperados(registros) == ["list index out of range"]


def test_consumir_esperados_sem_ocorrencia_devolve_vazio():
    """
    Objetivo: trecho esperado que não ocorreu devolve lista vazia,
    para a fixture falhar o teste (erro esperado é afirmado, não
    apenas tolerado).

    Condições iniciais:
    - Erro esperado não ocorreu.
    - Há outro erro registrado.
    - Sem internet necessária.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1. <ACTION> Consumir um trecho ausente dos registros </ACTION>
       <RESULT> Nenhuma mensagem é consumida </RESULT>
    """
    from tests.libs.erro_log import consumir_esperados

    registros = [_record("outro erro qualquer")]
    # <ACTION> Consumir um trecho ausente </ACTION>
    consumidas = consumir_esperados(registros, "Erro ModifyDB")
    # <RESULT> Nada foi consumido </RESULT>
    assert consumidas == []
    assert erros_inesperados(registros) == ["outro erro qualquer"]
