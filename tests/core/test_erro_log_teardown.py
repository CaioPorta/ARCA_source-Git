# -*- coding: utf-8 -*-
"""Testes da checagem de ERROR inesperado no teardown.

A fixture autouse em tests/conftest.py falha o teste se o app logar
ERROR+ não declarado. Aqui só a lógica pura de
tests/libs/erro_log.py é exercitada, sem lançar a HMI.
"""

import logging

from tests.libs.erro_log import CapturaErrosLog, erros_inesperados


def _record(mensagem, nivel=logging.ERROR):
    return logging.LogRecord(
        "APP", nivel, __file__, 1, mensagem, (), None)


def test_erro_sem_marker_e_inesperado():
    """
    Objetivo: ERROR logado sem declaração de esperado é reportado.

    Main test steps:
    1. <ACTION> Avaliar um ERROR sem trechos esperados </ACTION>
       <RESULT> A mensagem volta como inesperada </RESULT>
    """
    # <ACTION> Avaliar um ERROR sem trechos esperados </ACTION>
    inesperados = erros_inesperados(
        [_record("no such table: Perfil")], [])
    # <RESULT> A mensagem volta como inesperada </RESULT>
    assert inesperados == ["no such table: Perfil"]


def test_erro_declarado_e_desculpado():
    """
    Objetivo: ERROR cuja mensagem contém o trecho declarado no
    marker erro_esperado não falha o teste.

    Main test steps:
    1. <ACTION> Avaliar um ERROR com trecho esperado correspondente
       </ACTION>
       <RESULT> Nenhum erro inesperado é reportado </RESULT>
    """
    # <ACTION> Avaliar um ERROR com trecho esperado correspondente
    # </ACTION>
    inesperados = erros_inesperados(
        [_record("GetDataDB sem conexão ativa: SELECT * FROM Perfil")],
        ["sem conexão ativa"])
    # <RESULT> Nenhum erro inesperado é reportado </RESULT>
    assert inesperados == []


def test_handler_so_captura_error_ou_acima():
    """
    Objetivo: o handler da fixture ignora WARNING e captura ERROR.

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
