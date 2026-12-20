# -*- coding: utf-8 -*-
"""Captura de logs ERROR+ do app durante um teste.

O app engole várias exceções e só loga (logger "APP", nível ERROR,
muitas vezes com traceback). Sem esta checagem, um teste passa mesmo
com o app tendo quebrado por dentro. A fixture autouse em
tests/conftest.py instala o handler no setup e, no teardown, falha o
teste se algum ERROR inesperado foi logado.

Não há marker de opt-out: todo ERROR+ logado durante o teste falha
o teste no teardown. Se algo parecido for necessário, usa-se o
marker ``defect`` — e quem decide se é defect (bug do app) ou fail
(teste mal implementado) é o Caio; nenhum marker é aplicado
automaticamente. Em teste já marcado ``defect``, esta falha de
teardown é convertida para a categoria Defect por
tests/libs/custom_status.py, como qualquer outra falha do teste.
"""

import logging


class CapturaErrosLog(logging.Handler):
    """Handler que guarda os registros ERROR+ emitidos no teste."""

    def __init__(self):
        super().__init__(level=logging.ERROR)
        self.registros = []

    def emit(self, record):
        self.registros.append(record)


def _mensagem(record):
    texto = record.getMessage()
    if record.exc_info:
        texto = "%s\n%s" % (
            texto,
            logging.Formatter().formatException(record.exc_info),
        )
    return texto


def erros_inesperados(registros):
    """Mensagens de todos os ERROR+ capturados (nenhum é desculpado)."""
    return [_mensagem(record) for record in registros]
