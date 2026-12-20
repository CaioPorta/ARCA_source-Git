# -*- coding: utf-8 -*-
"""VerificarSeTemEstoqueNegativo: Hold negativo conta, positivo não."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'app'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from tests.libs.core_helpers import _manager_com_hold


def test_estoque_negativo_hold_negativo_case_1():
    """
    Hold negativo é detectado como estoque negativo.

    Condições iniciais:
    - Sem HMI, sem banco de usuário e sem internet; entradas sintéticas
      montadas no próprio teste.
    - Manager falso com tabela refinada sintética: Hold de BTC negativo
      e demais colunas zeradas.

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

    Condições iniciais:
    - Sem HMI, sem banco de usuário e sem internet; entradas sintéticas
      montadas no próprio teste.
    - Manager falso com tabela refinada sintética: Hold de BTC positivo
      e demais colunas zeradas.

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
