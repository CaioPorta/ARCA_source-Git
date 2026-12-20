# -*- coding: utf-8 -*-
"""Captura de logs ERROR+ do app durante um teste.

O app engole várias exceções e só loga (logger "APP", nível ERROR,
muitas vezes com traceback). Sem esta checagem, um teste passa mesmo
com o app tendo quebrado por dentro. A fixture autouse em
tests/conftest.py instala o handler no setup e, no teardown, falha o
teste se algum ERROR inesperado foi logado.

Teste negativo que provoca erro de propósito declara o esperado com
``@pytest.mark.erro_esperado("trecho da mensagem")``: registros cuja
mensagem contém algum dos trechos são desculpados; qualquer outro
ERROR continua falhando o teste. Sem argumentos, o marker desculpa
todos os ERROR do teste (usar só quando a mensagem não é estável).

Interação com ``defect``: a falha de teardown de um teste marcado
``defect`` é convertida para a categoria Defect por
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


def erros_inesperados(registros, trechos_esperados):
    """Mensagens ERROR+ não desculpadas pelos trechos esperados.

    ``trechos_esperados=None`` desculpa tudo (marker sem argumentos);
    lista vazia não desculpa nada.
    """
    if trechos_esperados is None:
        return []
    inesperados = []
    for record in registros:
        mensagem = _mensagem(record)
        if any(trecho in mensagem for trecho in trechos_esperados):
            continue
        inesperados.append(mensagem)
    return inesperados


def trechos_do_marker(request):
    """Trechos do marker erro_esperado do teste (None = desculpa tudo)."""
    marker = request.node.get_closest_marker("erro_esperado")
    if marker is None:
        return []
    if not marker.args:
        return None
    return [str(arg) for arg in marker.args]
