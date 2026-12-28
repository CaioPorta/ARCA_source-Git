# -*- coding: utf-8 -*-
import pytest
"""GetAllOperacoes com ativo=None e com corretora=None.

Objetivo: o chamador cripto da HMI passa ativo=None de
propósito, porque as operações cripto são por corretora e não
por ativo. GetAllOperacoes não pode quebrar com None: ativo=None
equivale a nenhum ativo e corretora=None equivale a nenhuma
corretora, com o mesmo retorno sentinela VAZIO que o método já
devolve para ativo vazio e para corretora vazia.

Um caso por teste, sem desvio condicional no teste. As
corretoras XPNone e BinanceNone são próprias deste arquivo para
não interferir nos seeds de test_functionalities_db.py.
"""
from tests.libs.db_helpers import (
    _VAZIO_BOLSA, _VAZIO_CRIPTO, _seed_bolsa_com_operacao,
    _seed_cripto_com_operacao)
from tests.libs.logger_setup import logger


@pytest.mark.official_db_risks_to_be_modified
def test_get_all_operacoes_cripto_ativo_none_retorna_operacoes(
        window, assure_account_exists, no_live_quotes):
    """
    Objetivo: GetAllOperacoes cripto com ativo=None, exatamente
    como o chamador cripto da HMI chama, retorna as operações da
    corretora sem quebrar.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora BinanceNone com exatamente uma compra de BTC, nenhuma
      operação anterior.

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
    1. Seed da corretora BinanceNone com uma operação de compra
       de BTC.
    2. Chamar GetAllOperacoes com ativo=None. A operação de
       compra de BTC/USD é retornada.
    """
    # <ACTION> Seed da corretora BinanceNone com uma operação de
    # compra de BTC </ACTION>
    # <Result> A corretora e a operação existem no banco
    # </RESULT>
    _seed_cripto_com_operacao(window)
    logger.info("[OK] A corretora e a operação existem no banco.")

    # <ACTION> Chamar GetAllOperacoes cripto com ativo=None
    # </ACTION>
    # <Result> A operação de compra do par BTC/USD é retornada,
    # sem exceção </RESULT>
    retorno = window.DBManager.GetAllOperacoes(
        "Cripto", "BinanceNone", None, "Bruto")
    assert len(retorno) == 1
    assert retorno[0][1] == "BTC/USD"
    assert retorno[0][2] == "Compra"
    logger.info("[OK] Cripto com ativo=None retorna operações.")


@pytest.mark.official_db_risks_to_be_modified
def test_get_all_operacoes_cripto_ativo_texto_retorna_operacoes(
        window, assure_account_exists, no_live_quotes):
    """
    Objetivo: GetAllOperacoes cripto com ativo em texto retorna
    as mesmas operações da corretora, porque o ramo cripto não
    usa o ativo. Regressão do comportamento atual.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora BinanceNone com exatamente uma compra de BTC, nenhuma
      operação anterior.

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
    1. Seed da corretora BinanceNone com uma operação de compra
       de BTC.
    2. Chamar GetAllOperacoes com ativo="BTC". A operação de
       compra de BTC/USD é retornada.
    """
    # <ACTION> Seed da corretora BinanceNone com uma operação de
    # compra de BTC </ACTION>
    # <Result> A corretora e a operação existem no banco
    # </RESULT>
    _seed_cripto_com_operacao(window)
    logger.info("[OK] A corretora e a operação existem no banco.")

    # <ACTION> Chamar GetAllOperacoes cripto com ativo em texto
    # </ACTION>
    # <Result> A operação de compra do par BTC/USD é retornada
    # </RESULT>
    retorno = window.DBManager.GetAllOperacoes(
        "Cripto", "BinanceNone", "BTC", "Bruto")
    assert len(retorno) == 1
    assert retorno[0][1] == "BTC/USD"
    assert retorno[0][2] == "Compra"
    logger.info("[OK] Cripto com ativo em texto retorna operações.")


def test_get_all_operacoes_cripto_corretora_vazia_retorna_vazio(
        window, assure_account_exists):
    """
    Objetivo: GetAllOperacoes cripto com corretora vazia e
    ativo=None retorna o sentinela VAZIO cripto, sem quebrar.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Nenhum cadastro prévio.
    - Consulta sem corretora nem ativo informados.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Chamada com corretora vazia e ativo `None`, sem seed.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: compatível.
      - O corpo do teste não escreve nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Chamar GetAllOperacoes cripto com corretora vazia e
       ativo=None. O sentinela VAZIO cripto é retornado.
    """
    # <ACTION> Chamar GetAllOperacoes cripto com corretora vazia
    # e ativo=None </ACTION>
    # <Result> O sentinela VAZIO cripto é retornado, sem exceção
    # </RESULT>
    retorno = window.DBManager.GetAllOperacoes(
        "Cripto", "", None, "Bruto")
    assert retorno == _VAZIO_CRIPTO
    logger.info("[OK] Cripto sem corretora retorna VAZIO.")


def test_get_all_operacoes_cripto_corretora_none_retorna_vazio(
        window, assure_account_exists):
    """
    Objetivo: GetAllOperacoes cripto com corretora=None e
    ativo=None retorna o sentinela VAZIO cripto, sem quebrar.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Nenhum cadastro prévio.
    - Consulta sem corretora nem ativo informados.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Chamada com corretora `None` e ativo `None`, sem seed.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: compatível.
      - O corpo do teste não escreve nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Chamar GetAllOperacoes cripto com corretora=None e
       ativo=None. O sentinela VAZIO cripto é retornado.
    """
    # <ACTION> Chamar GetAllOperacoes cripto com corretora=None
    # e ativo=None </ACTION>
    # <Result> O sentinela VAZIO cripto é retornado, sem exceção
    # </RESULT>
    retorno = window.DBManager.GetAllOperacoes(
        "Cripto", None, None, "Bruto")
    assert retorno == _VAZIO_CRIPTO
    logger.info("[OK] Cripto com corretora=None retorna VAZIO.")


def test_get_all_operacoes_bolsa_ativo_none_retorna_vazio(
        window, assure_account_exists):
    """
    Objetivo: GetAllOperacoes bolsa com ativo=None retorna o
    sentinela VAZIO bolsa, o mesmo de ativo vazio, sem quebrar.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Nenhum cadastro prévio.
    - Consulta sem ativo informado.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Chamada com ativo `None`, sem seed.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: compatível.
      - O corpo do teste não escreve nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Chamar GetAllOperacoes bolsa com ativo=None. O sentinela
       VAZIO bolsa é retornado.
    """
    # <ACTION> Chamar GetAllOperacoes bolsa com ativo=None
    # </ACTION>
    # <Result> O sentinela VAZIO bolsa é retornado, sem exceção
    # </RESULT>
    retorno = window.DBManager.GetAllOperacoes(
        "Bolsa", "XPNone", None, "Bruto")
    assert retorno == _VAZIO_BOLSA
    logger.info("[OK] Bolsa com ativo=None retorna VAZIO.")


def test_get_all_operacoes_bolsa_ativo_vazio_retorna_vazio(
        window, assure_account_exists):
    """
    Objetivo: GetAllOperacoes bolsa com ativo vazio continua
    retornando o sentinela VAZIO bolsa. Regressão do
    comportamento atual, que é o comportamento que ativo=None
    passa a compartilhar.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Nenhum cadastro prévio.
    - Consulta sem ativo informado.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Chamada com ativo vazio, sem seed.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: compatível.
      - O corpo do teste não escreve nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Chamar GetAllOperacoes bolsa com ativo vazio. O
       sentinela VAZIO bolsa é retornado.
    """
    # <ACTION> Chamar GetAllOperacoes bolsa com ativo vazio
    # </ACTION>
    # <Result> O sentinela VAZIO bolsa é retornado </RESULT>
    retorno = window.DBManager.GetAllOperacoes(
        "Bolsa", "XPNone", "", "Bruto")
    assert retorno == _VAZIO_BOLSA
    logger.info("[OK] Bolsa com ativo vazio retorna VAZIO.")


def test_get_all_operacoes_bolsa_corretora_none_retorna_vazio(
        window, assure_account_exists):
    """
    Objetivo: GetAllOperacoes bolsa com corretora=None retorna
    o sentinela VAZIO bolsa, sem quebrar. Sem corretora, a
    tabela de operações do ativo não existe e o método já cai no
    sentinela.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Nenhum cadastro prévio.
    - Consulta sem corretora informada.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Chamada com corretora `None`, sem seed; a tabela de operações do
      ativo não existe.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: compatível.
      - O corpo do teste não escreve nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Chamar GetAllOperacoes bolsa com corretora=None e
       ativo="PETR4". O sentinela VAZIO bolsa é retornado.
    """
    # <ACTION> Chamar GetAllOperacoes bolsa com corretora=None
    # </ACTION>
    # <Result> O sentinela VAZIO bolsa é retornado, sem exceção
    # </RESULT>
    retorno = window.DBManager.GetAllOperacoes(
        "Bolsa", None, "PETR4", "Bruto")
    assert retorno == _VAZIO_BOLSA
    logger.info("[OK] Bolsa com corretora=None retorna VAZIO.")


@pytest.mark.official_db_risks_to_be_modified
def test_get_all_operacoes_bolsa_retorna_operacoes(
        window, assure_account_exists):
    """
    Objetivo: GetAllOperacoes bolsa com corretora e ativo em
    texto continua retornando as operações do ativo. Regressão
    do caminho normal do chamador bolsa da HMI, que passa o
    texto do combo de ativos.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora XPNone, ativo PETR4 e uma compra de PETR4 registrados.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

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
    1. Seed da corretora XPNone, do ativo PETR4 e de uma
       operação de compra.
    2. Chamar GetAllOperacoes bolsa com ativo="PETR4". A
       operação de compra é retornada.
    """
    # <ACTION> Seed da corretora XPNone, do ativo PETR4 e de uma
    # operação de compra </ACTION>
    # <Result> A corretora, o ativo e a operação existem no
    # banco </RESULT>
    _seed_bolsa_com_operacao(window)
    logger.info("[OK] A corretora, o ativo e a operação existem no banco.")

    # <ACTION> Chamar GetAllOperacoes bolsa com ativo em texto
    # </ACTION>
    # <Result> A operação de compra de PETR4 é retornada
    # </RESULT>
    retorno = window.DBManager.GetAllOperacoes(
        "Bolsa", "XPNone", "PETR4", "Bruto")
    assert retorno != _VAZIO_BOLSA
    assert len(retorno) >= 1
    assert retorno[0][1] == "Compra"
    logger.info("[OK] Bolsa retorna as operações do ativo.")


@pytest.mark.official_db_risks_to_be_modified
def test_get_all_operacoes_bolsa_dtest_vazio_retorna_brutos(
        window, assure_account_exists):
    """
    Objetivo: GetAllOperacoes bolsa com DTeST vazio retorna as
    operações brutas, exatamente como a HMI chama ao selecionar
    "Visualizar Trades Brutos" (a HMI usa DTeST vazio para os
    brutos, não o texto "Bruto"). Sem isso a tabela de Registros
    fica vazia e nenhuma linha pode ser selecionada para alterar.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora XPNone, ativo PETR4 e uma compra de PETR4 registrados.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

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
    1. Seed da corretora XPNone, do ativo PETR4 e de uma
       operação de compra.
    2. Chamar GetAllOperacoes bolsa com DTeST vazio. A
       operação de compra é retornada.
    """
    # <ACTION> Seed da corretora XPNone, do ativo PETR4 e de uma
    # operação de compra </ACTION>
    # <Result> A corretora, o ativo e a operação existem no
    # banco </RESULT>
    _seed_bolsa_com_operacao(window)
    logger.info("[OK] A corretora, o ativo e a operação existem no banco.")

    # <ACTION> Chamar GetAllOperacoes bolsa com DTeST vazio
    # </ACTION>
    # <Result> A operação de compra de PETR4 é retornada
    # </RESULT>
    retorno = window.DBManager.GetAllOperacoes(
        "Bolsa", "XPNone", "PETR4", "")
    assert retorno != _VAZIO_BOLSA
    assert len(retorno) >= 1
    assert retorno[0][1] == "Compra"
    logger.info("[OK] Bolsa com DTeST vazio retorna os brutos.")


@pytest.mark.official_db_risks_to_be_modified
def test_get_all_operacoes_cripto_dtest_vazio_retorna_brutos(
        window, assure_account_exists, no_live_quotes):
    """
    Objetivo: GetAllOperacoes cripto com DTeST vazio retorna as
    operações brutas, exatamente como a HMI chama ao selecionar
    "Visualizar Trades Brutos" (a HMI usa DTeST vazio para os
    brutos, não o texto "Bruto").

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora BinanceNone com exatamente uma compra de BTC, nenhuma
      operação anterior.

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
    1. Seed da corretora BinanceNone com uma operação de compra
       de BTC.
    2. Chamar GetAllOperacoes cripto com DTeST vazio. A
       operação de compra de BTC/USD é retornada.
    """
    # <ACTION> Seed da corretora BinanceNone com uma operação de
    # compra de BTC </ACTION>
    # <Result> A corretora e a operação existem no banco
    # </RESULT>
    _seed_cripto_com_operacao(window)
    logger.info("[OK] A corretora e a operação existem no banco.")

    # <ACTION> Chamar GetAllOperacoes cripto com DTeST vazio
    # </ACTION>
    # <Result> A operação de compra do par BTC/USD é retornada
    # </RESULT>
    retorno = window.DBManager.GetAllOperacoes(
        "Cripto", "BinanceNone", None, "")
    assert len(retorno) == 1
    assert retorno[0][1] == "BTC/USD"
    assert retorno[0][2] == "Compra"
    logger.info("[OK] Cripto com DTeST vazio retorna os brutos.")
