# -*- coding: utf-8 -*-
import pytest
"""Alterar operação altera a operação selecionada na tela.

Objetivo: a HMI passa a posição da operação no Bruto
(len(tabela)-selecionada-1) e o banco usava posição+1 como
rowid. Com um buraco nos rowids, a edição caía em outra
operação; o banco tem que resolver o rowid real da posição.

Um caso por teste, sem desvio condicional no teste. Corretoras
XPAlt e BinanceAlt são próprias deste arquivo para não
interferir nos seeds de outros testes.
"""
from datetime import datetime

from tests.libs.logger_setup import logger


@pytest.mark.official_db_risks_to_be_modified
def test_alterar_operacao_bolsa_altera_linha_selecionada_com_buraco_no_rowid(
        window, assure_account_exists, no_live_quotes):
    """
    Objetivo: alterar a primeira linha da tela (operação mais
    recente) altera essa operação, mesmo com um buraco nos
    rowids do Bruto.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora XPAlt com quatro compras de PETR4ALT em datas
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
    1. Seed da corretora XPAlt com quatro compras de PETR4ALT.
    2. Remover a segunda operação direto do Bruto. Restam os
       rowids 1, 3 e 4.
    3. Alterar o preço da operação mais recente, chamando como
       a HMI chama. Só o preço dela muda.
    """
    # <ACTION> Seed da corretora XPAlt com quatro compras de
    # PETR4ALT </ACTION>
    # <Result> As quatro operações existem no banco </RESULT>
    window.DBManager.AddCorretora("Bolsa", "XPAlt", "BRL")
    window.DBManager.AddAtivo("PETR4ALT", "Manual",
                              "Ações e Negócios",
                              "Ações Nacionais", "Financiamento",
                              0.0, "XPAlt", "Bolsa")
    for dia in (10, 11, 12, 13):
        window.DBManager.AddOperacao_Bolsa(
            Corretora="XPAlt",
            data=datetime(2024, 3, dia, 10, 30, 0),
            Preco_text="25.50",
            Qqt_text="100",
            ativo="PETR4ALT",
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
        "DELETE FROM OPs¨PETR4ALT¨XPAlt¨Bolsa¨Bruto WHERE rowid = 2")
    retorno, _ = window.DBManager.GetDataDB(
        "SELECT rowid FROM OPs¨PETR4ALT¨XPAlt¨Bolsa¨Bruto "
        "ORDER BY rowid")
    assert [row[0] for row in retorno] == [1, 3, 4]
    logger.info("[OK] Restam os rowids 1, 3 e 4 no Bruto.")

    # <ACTION> Alterar o preço da operação mais recente, como a
    # HMI chama </ACTION>
    # <Result> Só o preço da operação mais recente muda </RESULT>
    table_data = window.DBManager.GetAllOperacoes(
        "Bolsa", "XPAlt", "PETR4ALT", "")[::-1]
    item = len(table_data) - 0 - 1
    alterou = window.DBManager.AlterOperacao(
        "Bolsa", "XPAlt", "PETR4ALT", item,
        "2024/03/13 10:30:00", "Compra", "100", "99.90",
        "2.50", "0.0048", "0.0", "")
    assert alterou is True
    retorno, _ = window.DBManager.GetDataDB(
        "SELECT Preço FROM OPs¨PETR4ALT¨XPAlt¨Bolsa¨Bruto "
        "ORDER BY rowid")
    assert [row[0] for row in retorno] == [25.50, 25.50, 99.90]
    logger.info("[OK] Só o preço da operação mais recente mudou.")


@pytest.mark.official_db_risks_to_be_modified
def test_alterar_operacao_cripto_altera_linha_selecionada_com_buraco_no_rowid(
        window, assure_account_exists, no_live_quotes):
    """
    Objetivo: alterar a primeira linha da tela (operação mais
    recente) altera essa operação, mesmo com um buraco nos
    rowids do Bruto.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora BinanceAlt com quatro compras de BTC em datas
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
    1. Seed da corretora BinanceAlt com quatro compras de BTC.
    2. Remover a segunda operação direto do Bruto. Restam os
       rowids 1, 3 e 4.
    3. Alterar o preço da operação mais recente, chamando como
       a HMI chama. Só o preço dela muda.
    """
    # <ACTION> Seed da corretora BinanceAlt com quatro compras
    # de BTC </ACTION>
    # <Result> As quatro operações existem no banco </RESULT>
    window.DBManager.AddCorretora("Cripto", "BinanceAlt", "USD")
    for dia in (10, 11, 12, 13):
        window.DBManager.AddOperacao_Cripto(
            Corretora="BinanceAlt",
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
        "DELETE FROM OPs¨BinanceAlt¨Cripto¨Bruto WHERE rowid = 2")
    retorno, _ = window.DBManager.GetDataDB(
        "SELECT rowid FROM OPs¨BinanceAlt¨Cripto¨Bruto "
        "ORDER BY rowid")
    assert [row[0] for row in retorno] == [1, 3, 4]
    logger.info("[OK] Restam os rowids 1, 3 e 4 no Bruto.")

    # <ACTION> Alterar o preço da operação mais recente, como a
    # HMI chama </ACTION>
    # <Result> Só o preço da operação mais recente muda </RESULT>
    table_data = window.DBManager.GetAllOperacoes(
        "Cripto", "BinanceAlt", None, "")[::-1]
    item = len(table_data) - 0 - 1
    alterou = window.DBManager.AlterOperacao_Cripto(
        "Cripto", "BinanceAlt", item,
        "2024/03/13 10:30:00", "Compra", "BTC", "USD",
        "0.01", "99999.00", "1.50", "USD", "1.0", "")
    assert alterou is True
    retorno, _ = window.DBManager.GetDataDB(
        "SELECT Preço FROM OPs¨BinanceAlt¨Cripto¨Bruto "
        "ORDER BY rowid")
    assert [row[0] for row in retorno] == [
        50000.00, 50000.00, 99999.00]
    logger.info("[OK] Só o preço da operação mais recente mudou.")
