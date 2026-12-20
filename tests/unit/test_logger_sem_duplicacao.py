# -*- coding: utf-8 -*-
"""Logs não duplicam com import duplo do logger_setup.

O módulo é importado como ``core.logger_setup`` e como
``src.app.core.logger_setup``; sem guarda, cada import adicionava um
forwarder APP->Test e aninhava outro wrapper em sys.stdout, e cada
linha saía duas vezes no arquivo de log do teste.
"""

import logging
import sys

import core.logger_setup  # noqa: F401
import src.app.core.logger_setup  # noqa: F401


def test_um_unico_forwarder_app_para_test():
    """
    Objetivo: importar o logger_setup pelos dois nomes não duplica o
    encaminhamento APP -> arquivo de log do teste.

    Condições iniciais:
    - App iniciado normalmente.
    - Sem internet necessária.

    Aspectos técnicos:
    - Módulo de log importado pelos dois nomes.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1. <ACTION> Contar os forwarders no logger APP </ACTION>
       <RESULT> Existe no máximo um forwarder </RESULT>
    """
    # <ACTION> Contar os forwarders no logger APP </ACTION>
    forwarders = [
        h for h in logging.getLogger("APP").handlers
        if getattr(h, "_arca_forward_to_test", False)]
    # <RESULT> Existe no máximo um forwarder </RESULT>
    assert len(forwarders) <= 1


def test_stdout_nao_aninha_wrapper():
    """
    Objetivo: sys.stdout tem no máximo um wrapper de log, sem aninhar
    o wrapper do app dentro do wrapper dos testes.

    Condições iniciais:
    - App iniciado normalmente.
    - Sem internet necessária.

    Aspectos técnicos:
    - Saída do console como após importar os loggers.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1. <ACTION> Inspecionar sys.stdout </ACTION>
       <RESULT> O buffer interno não é outro wrapper de log </RESULT>
    """
    # <ACTION> Inspecionar sys.stdout </ACTION>
    interno = getattr(sys.stdout, "_buffer", None)
    # <RESULT> O buffer interno não é outro wrapper de log </RESULT>
    assert not getattr(interno, "_arca_print_to_logger", False)
