# -*- coding: utf-8 -*-
"""Falha em Rendimento/Patrimonio é logada e mantém a sentinela."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'app'))

import core.Calcular as Calc

from tests.libs.core_helpers import (
    _HMIQuebrada, _LoggerFalso)


def test_rendimento_falha_loga_e_retorna_erro(monkeypatch):
    """
    Falha no rendimento é logada e retorna 'Erro'.

    Condições iniciais:
    - Usuário consulta o rendimento com os dados inacessíveis.
    - Sem internet necessária.

    Aspectos técnicos:
    - Falha e log simulados.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Simular DBManager levantando exceção e logger capturando.
    2 - Calcular o rendimento.
    3 - Conferir sentinela 'Erro' e log da exceção.
    """
    logger_falso = _LoggerFalso()
    monkeypatch.setattr(Calc, 'logger', logger_falso)
    calcular = Calc.Calcular(_HMIQuebrada())
    # <ACTION> Calcular rendimento com o banco quebrado </ACTION>
    resultado = calcular.Rendimento()
    # <RESULT> Sentinela mantida e exceção logada </RESULT>
    assert resultado == 'Erro'
    assert logger_falso.mensagens == ['Erro ao calcular o rendimento']


def test_patrimonio_falha_loga_e_retorna_menos_um(monkeypatch):
    """
    Falha no patrimônio é logada e retorna -1.

    Condições iniciais:
    - Usuário consulta o patrimônio com os dados inacessíveis.
    - Sem internet necessária.

    Aspectos técnicos:
    - Falha e log simulados.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Simular DBManager levantando exceção e logger capturando.
    2 - Calcular o patrimônio.
    3 - Conferir sentinela -1 e log da exceção.
    """
    logger_falso = _LoggerFalso()
    monkeypatch.setattr(Calc, 'logger', logger_falso)
    calcular = Calc.Calcular(_HMIQuebrada())
    # <ACTION> Calcular patrimônio com o banco quebrado </ACTION>
    resultado = calcular.Patrimonio()
    # <RESULT> Sentinela mantida e exceção logada </RESULT>
    assert resultado == -1
    assert logger_falso.mensagens == ['Erro ao calcular o patrimonio']
