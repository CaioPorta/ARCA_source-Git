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
    - Usuário com quantidade negativa de BTC em cripto.
    - Sem internet necessária.

    Aspectos técnicos:
    - Demais saldos zerados na simulação.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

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
    - Usuário com quantidade positiva de BTC em cripto.
    - Sem internet necessária.

    Aspectos técnicos:
    - Demais saldos zerados na simulação.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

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
