# -*- coding: utf-8 -*-
"""Saque cripto sem estoque anterior não crasha o recálculo.

Achado [HIGH] da análise de riscos de crash (#97): a primeira
operação sendo um saque (ou saque repetido sem estoque) dividia
por EstoqueAnterior == 0 em
CalcularCelsAutomatizadas_CriptoRefinado, com o Refinado já
dropado/recriado. O estoque negativo continua visível no
Refinado, pro aviso de estoque negativo.
"""
from tests.libs.core_helpers import _manager_cripto_saque_sem_estoque



def test_cripto_saque_sem_estoque_sem_taxa_nao_crasha(tmp_path):
    """
    Objetivo: saque cripto sem estoque anterior e sem taxa
    recalcula o Refinado sem ZeroDivisionError, com estoque
    final -1 visível.

    Condições iniciais:
    - Corretora cripto em BRL com um único saque de 1 BTC.
    - Taxa de 0 BTC.
    - Sem internet necessária.

    Aspectos técnicos:
    - SQLite temporário em tmp_path.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Criar corretora, Bruto com o saque e Refinado vazio.
    2 - Recalcular o Refinado.
    3 - Conferir estoque -1, Hold 0 e custo 0 na última linha.
    """
    manager = _manager_cripto_saque_sem_estoque(tmp_path, taxa=0.0)
    # <ACTION> Recalcular Refinado com saque sem estoque </ACTION>
    manager.CalcularCelsAutomatizadas_CriptoRefinado(
        'OPs¨Binance¨Cripto')
    # <RESULT> Estoque -1, Hold 0, custo 0, sem crash </RESULT>
    refinado, _ = manager.GetDataDB(
        'SELECT * FROM OPs¨Binance¨Cripto¨Refinado')
    assert refinado[-1][13] == -1.0
    assert refinado[-1][14] == 0.0
    assert refinado[-1][16] == 0.0
    manager.Disconnect()


def test_cripto_saque_sem_estoque_com_taxa_nao_crasha(tmp_path):
    """
    Objetivo: saque cripto sem estoque anterior e com taxa
    recalcula o Refinado sem ZeroDivisionError; a taxa sai do
    Hold e o estoque negativo não é escondido nele.

    Condições iniciais:
    - Corretora cripto em BRL com um único saque de 1 BTC.
    - Taxa de 0,1 BTC.
    - Sem internet necessária.

    Aspectos técnicos:
    - SQLite temporário em tmp_path.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Criar corretora, Bruto com o saque e Refinado vazio.
    2 - Recalcular o Refinado.
    3 - Conferir estoque -1, Hold -0,1 e custo 0 na última linha.
    """
    manager = _manager_cripto_saque_sem_estoque(tmp_path, taxa=0.1)
    # <ACTION> Recalcular Refinado com saque sem estoque </ACTION>
    manager.CalcularCelsAutomatizadas_CriptoRefinado(
        'OPs¨Binance¨Cripto')
    # <RESULT> Estoque -1, Hold -0,1, custo 0, sem crash </RESULT>
    refinado, _ = manager.GetDataDB(
        'SELECT * FROM OPs¨Binance¨Cripto¨Refinado')
    assert refinado[-1][13] == -1.0
    assert refinado[-1][14] == -0.1
    assert refinado[-1][16] == 0.0
    manager.Disconnect()
