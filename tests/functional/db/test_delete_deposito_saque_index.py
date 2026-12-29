# -*- coding: utf-8 -*-
import pytest
"""DeleteDepositoOuSaque apaga a linha selecionada na tela.

Objetivo: a tabela de depósitos e saques mostra DepSaq
invertido, então o índice selecionado na tela não é o rowid.
Com um buraco nos rowids, converter o índice por
len(tabela)-índice apaga outra movimentação; o delete tem que
resolver o rowid real da linha selecionada.

Corretora XPDep é própria deste arquivo para não interferir
nos seeds de outros testes.
"""
from datetime import datetime

from tests.libs.logger_setup import logger


@pytest.mark.official_db_risks_to_be_modified
def test_delete_deposito_saque_apaga_linha_selecionada_com_buraco_no_rowid(
        window, assure_account_exists, no_live_quotes):
    """
    Objetivo: deletar a primeira linha da tela (movimentação
    mais recente) apaga essa movimentação, mesmo com um buraco
    nos rowids de DepSaq.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora XPDep com quatro depósitos em datas distintas
      e o segundo removido direto de DepSaq, deixando os
      rowids 1, 3 e 4.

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
    1. Seed da corretora XPDep com quatro depósitos.
    2. Remover o segundo depósito direto de DepSaq. Restam os
       rowids 1, 3 e 4.
    3. Deletar o índice 0 da tabela da tela, como a HMI chama.
       A movimentação mais recente é apagada e restam a
       primeira e a terceira.
    """
    # <ACTION> Seed da corretora XPDep com quatro depósitos
    # </ACTION>
    # <Result> Os quatro depósitos existem no banco </RESULT>
    window.DBManager.AddCorretora("Bolsa", "XPDep", "BRL")
    for dia, valor in ((10, 100.0), (11, 200.0), (12, 300.0),
                       (13, 400.0)):
        window.DBManager.AddDepositoOuSaque(
            datetime(2024, 3, dia, 10, 30, 0), valor,
            "Bolsa", "XPDep")
    logger.info("[OK] Os quatro depósitos existem no banco.")

    # <ACTION> Remover o segundo depósito direto de DepSaq
    # </ACTION>
    # <Result> Restam os rowids 1, 3 e 4 em DepSaq </RESULT>
    window.DBManager.ModifyDB(
        "DELETE FROM ¨XPDep¨Bolsa¨DepSaq WHERE rowid = 2")
    retorno, _ = window.DBManager.GetDataDB(
        "SELECT rowid FROM ¨XPDep¨Bolsa¨DepSaq ORDER BY rowid")
    assert [row[0] for row in retorno] == [1, 3, 4]
    logger.info("[OK] Restam os rowids 1, 3 e 4 em DepSaq.")

    # <ACTION> Deletar o índice 0 da tabela da tela, como a HMI
    # chama </ACTION>
    # <Result> A movimentação mais recente é apagada e restam a
    # primeira e a terceira </RESULT>
    data_24_1 = window.DBManager.GetDepositosESaques(
        "Bolsa", "XPDep")
    apagou = window.DBManager.DeleteDepositoOuSaque(
        "Bolsa", "XPDep", [0], data_24_1)
    assert apagou is True
    retorno = window.DBManager.GetDepositosESaques(
        "Bolsa", "XPDep")
    assert [row[1] for row in retorno] == [300.0, 100.0]
    logger.info(
        "[OK] A movimentação mais recente foi apagada, restam a "
        "primeira e a terceira.")
