# -*- coding: utf-8 -*-
"""Ordenação da tabela Moeda/Estoque de Registros de Cripto."""
import tests.libs.estoque_cripto_helpers as estoque


def test_ordenacao_tabela_estoque_cripto(qtbot):
    """
    Objetivo: clicar em "Moeda" ordena a tabela de moedas e
    estoque de A a Z e o clique seguinte alterna para Z a A;
    clicar em "Estoque" ordena do maior estoque para o menor
    e o clique seguinte alterna para o menor para o maior.

    Condições iniciais:
    - Página Registros de Cripto com 3 moedas em estoque:
      ETH com 2, BTC com 10 e ADA com 5, nessa ordem.
    - Sem internet necessária.

    Aspectos técnicos:
    - Tabelas verdadeiras com dados de estoque fixos; o banco
      oficial não é tocado.

    Flags:
    - `--visual-check`: não compatível.
      - Sem janela principal nem pausa de transição.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela principal).

    Main test steps:
    1. Clicar em "Moeda": tabela de A a Z (ADA, BTC, ETH).
    2. Clicar em "Moeda" de novo: tabela de Z a A (ETH, BTC, ADA).
    3. Clicar em "Estoque": maior para o menor (BTC, ADA, ETH).
    4. Clicar em "Estoque" de novo: menor para o maior
       (ETH, ADA, BTC).
    """
    hmi = estoque.montar_tabela_estoque(
        qtbot, [('ETH', 2.0), ('BTC', 10.0), ('ADA', 5.0)])
    moedas = estoque.moedas_na_tabela_estoque(hmi)
    assert moedas == ['ETH', 'BTC', 'ADA'], (
        f"Ordem inicial das moedas: esperado ['ETH', 'BTC', 'ADA'], "
        f"observado {moedas!r}")

    # <ACTION> Clicar em "Moeda" no cabeçalho da tabela </ACTION>
    estoque.clicar_cabecalho_estoque(qtbot, hmi, 0)
    # <RESULT> Tabela ordenada de A a Z: ADA, BTC, ETH </RESULT>
    moedas = estoque.moedas_na_tabela_estoque(hmi)
    assert moedas == ['ADA', 'BTC', 'ETH'], (
        f"Moedas após 1º clique em Moeda: esperado "
        f"['ADA', 'BTC', 'ETH'], observado {moedas!r}")

    # <ACTION> Clicar em "Moeda" no cabeçalho da tabela de novo </ACTION>
    estoque.clicar_cabecalho_estoque(qtbot, hmi, 0)
    # <RESULT> Tabela ordenada de Z a A: ETH, BTC, ADA </RESULT>
    moedas = estoque.moedas_na_tabela_estoque(hmi)
    assert moedas == ['ETH', 'BTC', 'ADA'], (
        f"Moedas após 2º clique em Moeda: esperado "
        f"['ETH', 'BTC', 'ADA'], observado {moedas!r}")

    # <ACTION> Clicar em "Estoque" no cabeçalho da tabela </ACTION>
    estoque.clicar_cabecalho_estoque(qtbot, hmi, 1)
    # <RESULT> Tabela do maior estoque para o menor: BTC, ADA, ETH </RESULT>
    moedas = estoque.moedas_na_tabela_estoque(hmi)
    assert moedas == ['BTC', 'ADA', 'ETH'], (
        f"Moedas após 1º clique em Estoque: esperado "
        f"['BTC', 'ADA', 'ETH'], observado {moedas!r}")

    # <ACTION> Clicar em "Estoque" no cabeçalho da tabela de novo </ACTION>
    estoque.clicar_cabecalho_estoque(qtbot, hmi, 1)
    # <RESULT> Tabela do menor estoque para o maior: ETH, ADA, BTC </RESULT>
    moedas = estoque.moedas_na_tabela_estoque(hmi)
    assert moedas == ['ETH', 'ADA', 'BTC'], (
        f"Moedas após 2º clique em Estoque: esperado "
        f"['ETH', 'ADA', 'BTC'], observado {moedas!r}")
