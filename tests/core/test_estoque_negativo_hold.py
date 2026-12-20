# -*- coding: utf-8 -*-
"""VerificarSeTemEstoqueNegativo: Hold negativo conta, positivo não."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'app'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.app.core.DBManager import DBManager


def _manager_com_hold(hold):
    manager = DBManager.__new__(DBManager)
    cabecalhos = [('col%d' % i,) for i in range(13)]
    cabecalhos += [('EstoqueDe¨BTC',), ('HoldDe¨BTC',), ('StakeDe¨BTC',),
                   ('CustoDe¨BTC',)]
    linha = [0] * 13 + [0, hold, 0, 0]
    manager.GetDataDB = lambda command, params='': ([linha], cabecalhos)
    return manager


def test_estoque_negativo_hold_negativo_case_1():
    """
    Hold negativo é detectado como estoque negativo.
    Main test steps:
    1 - Simular tabela refinada com Hold negativo e demais colunas zeradas.
    2 - Verificar estoque negativo em cripto.
    3 - Conferir detecção positiva.
    """
    manager = _manager_com_hold(-1)
    # <ACTION> Verificar estoque negativo com Hold em -1 </ACTION>
    status = manager.VerificarSeTemEstoqueNegativo('Cripto', 'Corretora', None)
    # <RESULT> Estoque negativo detectado </RESULT>
    assert status is True


def test_estoque_negativo_hold_positivo_case_2():
    """
    Hold positivo não é detectado como estoque negativo.
    Main test steps:
    1 - Simular tabela refinada com Hold positivo e demais colunas zeradas.
    2 - Verificar estoque negativo em cripto.
    3 - Conferir ausência de detecção.
    """
    manager = _manager_com_hold(1)
    # <ACTION> Verificar estoque negativo com Hold em +1 </ACTION>
    status = manager.VerificarSeTemEstoqueNegativo('Cripto', 'Corretora', None)
    # <RESULT> Nenhum estoque negativo detectado </RESULT>
    assert status is False
