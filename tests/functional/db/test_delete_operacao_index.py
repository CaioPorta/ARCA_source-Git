# -*- coding: utf-8 -*-
import pytest
"""DeleteOperacao apaga a operação selecionada na tela.

Objetivo: a tabela de registros mostra o Bruto invertido, então
o índice selecionado na tela não é o rowid da operação. Com um
buraco nos rowids do Bruto, converter o índice por
len(tabela)-índice apaga outra operação; o delete tem que
resolver o rowid real da linha selecionada.

Um caso por teste, sem desvio condicional no teste. Corretoras
XPDel e BinanceDel são próprias deste arquivo para não
interferir nos seeds de test_functionalities_db.py.
"""
from datetime import datetime

from tests.libs.logger_setup import logger


@pytest.mark.official_db_risks_to_be_modified
def test_delete_operacao_bolsa_apaga_linha_selecionada_com_buraco_no_rowid(
        window, assure_account_exists, no_live_quotes):
    """
    Objetivo: deletar a primeira linha da tela (operação mais
    recente) apaga essa operação, mesmo com um buraco nos
    rowids do Bruto.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora XPDel com quatro compras de PETR4DEL em datas
      distintas e a segunda operação removida direto do Bruto,
      deixando os rowids 1, 3 e 4.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - `QuoteRequest=None` (`no_live_quotes`), sem sinal de cotação ao
      vivo.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Seed da corretora XPDel com quatro compras de PETR4DEL.
    2. Remover a segunda operação direto do Bruto. Restam os
       rowids 1, 3 e 4.
    3. Deletar o índice 0 da tabela da tela, como a HMI chama.
       A operação mais recente é apagada e restam a primeira e
       a terceira.
    """
    # <ACTION> Seed da corretora XPDel com quatro compras de
    # PETR4DEL </ACTION>
    # <Result> As quatro operações existem no banco </RESULT>
    window.DBManager.AddCorretora("Bolsa", "XPDel", "BRL")
    window.DBManager.AddAtivo("PETR4DEL", "Manual",
                              "Ações e Negócios",
                              "Ações Nacionais", "Financiamento",
                              0.0, "XPDel", "Bolsa")
    for dia in (10, 11, 12, 13):
        window.DBManager.AddOperacao_Bolsa(
            Corretora="XPDel",
            data=datetime(2024, 3, dia, 10, 30, 0),
            Preco_text="25.50",
            Qqt_text="100",
            ativo="PETR4DEL",
            TipoDeOperacao="Compra",
            TaxaB3_text="0.0048",
            Corretagem_text="2.50",
            Obs_text="",
        )
    logger.info("[OK] As quatro operações existem no banco.")

    # <ACTION> Remover a segunda operação direto do Bruto
    # </ACTION>
    # <Result> Restam os rowids 1, 3 e 4 no Bruto </RESULT>
    window.DBManager.ModifyDB(
        "DELETE FROM OPs¨PETR4DEL¨XPDel¨Bolsa¨Bruto WHERE rowid = 2")
    retorno, _ = window.DBManager.GetDataDB(
        "SELECT rowid FROM OPs¨PETR4DEL¨XPDel¨Bolsa¨Bruto "
        "ORDER BY rowid")
    assert [row[0] for row in retorno] == [1, 3, 4]
    logger.info("[OK] Restam os rowids 1, 3 e 4 no Bruto.")

    # <ACTION> Deletar o índice 0 da tabela da tela, como a HMI
    # chama </ACTION>
    # <Result> A operação mais recente é apagada e restam a
    # primeira e a terceira </RESULT>
    table_data = window.DBManager.GetAllOperacoes(
        "Bolsa", "XPDel", "PETR4DEL", "")[::-1]
    apagou, _ = window.DBManager.DeleteOperacao(
        [0], table_data, "XPDel", "Bolsa", "PETR4DEL")
    assert apagou is True
    retorno = window.DBManager.GetAllOperacoes(
        "Bolsa", "XPDel", "PETR4DEL", "")
    assert [row[0] for row in retorno] == [
        "2024-03-10 10:30:00", "2024-03-12 10:30:00"]
    logger.info(
        "[OK] A operação mais recente foi apagada, restam a "
        "primeira e a terceira.")


@pytest.mark.official_db_risks_to_be_modified
def test_delete_operacao_cripto_apaga_linha_selecionada_com_buraco_no_rowid(
        window, assure_account_exists, no_live_quotes):
    """
    Objetivo: deletar a primeira linha da tela (operação mais
    recente) apaga essa operação, mesmo com um buraco nos
    rowids do Bruto.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora BinanceDel com quatro compras de BTC em datas
      distintas e a segunda operação removida direto do Bruto,
      deixando os rowids 1, 3 e 4.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - `QuoteRequest=None` (`no_live_quotes`), sem sinal de cotação ao
      vivo.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Seed da corretora BinanceDel com quatro compras de BTC.
    2. Remover a segunda operação direto do Bruto. Restam os
       rowids 1, 3 e 4.
    3. Deletar o índice 0 da tabela da tela, como a HMI chama.
       A operação mais recente é apagada e restam a primeira e
       a terceira.
    """
    # <ACTION> Seed da corretora BinanceDel com quatro compras
    # de BTC </ACTION>
    # <Result> As quatro operações existem no banco </RESULT>
    window.DBManager.AddCorretora("Cripto", "BinanceDel", "USD")
    for dia in (10, 11, 12, 13):
        window.DBManager.AddOperacao_Cripto(
            Corretora="BinanceDel",
            data=datetime(2024, 3, dia, 10, 30, 0),
            Preco_text="50000.00",
            Qqt_text="0.01",
            ativo="BTC",
            TipoDeOperacao="Compra",
            Taxa_text="1.50",
            MoedaDaTaxa_text="USD",
            Conversao_text="1.0",
            Par_Esquerda_text="BTC",
            Par_Direita_text="USD",
            Obs_text="",
        )
    logger.info("[OK] As quatro operações existem no banco.")

    # <ACTION> Remover a segunda operação direto do Bruto
    # </ACTION>
    # <Result> Restam os rowids 1, 3 e 4 no Bruto </RESULT>
    window.DBManager.ModifyDB(
        "DELETE FROM OPs¨BinanceDel¨Cripto¨Bruto WHERE rowid = 2")
    retorno, _ = window.DBManager.GetDataDB(
        "SELECT rowid FROM OPs¨BinanceDel¨Cripto¨Bruto "
        "ORDER BY rowid")
    assert [row[0] for row in retorno] == [1, 3, 4]
    logger.info("[OK] Restam os rowids 1, 3 e 4 no Bruto.")

    # <ACTION> Deletar o índice 0 da tabela da tela, como a HMI
    # chama </ACTION>
    # <Result> A operação mais recente é apagada e restam a
    # primeira e a terceira </RESULT>
    table_data = window.DBManager.GetAllOperacoes(
        "Cripto", "BinanceDel", None, "")[::-1]
    apagou, _ = window.DBManager.DeleteOperacao(
        [0], table_data, "BinanceDel", "Cripto")
    assert apagou is True
    retorno = window.DBManager.GetAllOperacoes(
        "Cripto", "BinanceDel", None, "")
    assert [row[0] for row in retorno] == [
        "2024-03-10 10:30:00", "2024-03-12 10:30:00"]
    logger.info(
        "[OK] A operação mais recente foi apagada, restam a "
        "primeira e a terceira.")
