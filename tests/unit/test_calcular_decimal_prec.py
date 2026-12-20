# -*- coding: utf-8 -*-
"""float_to_str preserva valores grandes sem arredondar em 10 dígitos."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'app'))

from core.Calcular import Calcular


def test_float_to_str_valor_grande_sem_perda():
    """
    Valor de patrimônio grande mantém todos os dígitos.

    Condições iniciais:
    - Sem HMI, sem banco de usuário e sem internet; entradas sintéticas
      montadas no próprio teste.

    Main test steps:
    1 - Converter um valor com 15 dígitos significativos.
    2 - Conferir a string completa, sem arredondamento em 10 dígitos.
    """
    calcular = Calcular(None)
    # <ACTION> Converter 123456789012.345 para string </ACTION>
    texto = calcular.float_to_str(123456789012.345)
    # <RESULT> Todos os dígitos preservados </RESULT>
    assert texto == '123456789012.345'
