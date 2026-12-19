# -*- coding: utf-8 -*-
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
from datetime import datetime

import pytest

from tests.libs.logger_setup import logger


_VAZIO_BOLSA = [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0",
                 "0", "0", " ")]
_VAZIO_CRIPTO = [("00-00-0000 00:00:00", "VAZIO", "VAZIO", "0",
                  "0", "0", "VAZIO", "0", " ")]


@pytest.fixture
def _sem_cotacao_ao_vivo(window):
    """Desligar a busca de cotação ao vivo do DBManager.

    Mesmo padrão do fixture no_live_quotes de
    test_functionalities_db.py: emitir os sinais de cotação fora
    do loop da HMI quebra a escrita cripto.
    """
    salvo = window.DBManager.QuoteRequest
    window.DBManager.QuoteRequest = None
    yield
    window.DBManager.QuoteRequest = salvo


def _seed_cripto_com_operacao(window):
    window.DBManager.AddCorretora("Cripto", "BinanceNone", "USD")
    window.DBManager.AddOperacao_Cripto(
        Corretora="BinanceNone",
        data=datetime(2024, 3, 15, 10, 30, 0),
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


def _seed_bolsa_com_operacao(window):
    window.DBManager.AddCorretora("Bolsa", "XPNone", "BRL")
    window.DBManager.AddAtivo("PETR4", "Manual",
                              "Ações e Negócios",
                              "Ações Nacionais", "Financiamento",
                              0.0, "XPNone", "Bolsa")
    window.DBManager.AddOperacao_Bolsa(
        Corretora="XPNone",
        data=datetime(2024, 3, 15, 10, 30, 0),
        Preco_text="25.50",
        Qqt_text="100",
        ativo="PETR4",
        TipoDeOperacao="Compra",
        TaxaB3_text="0.0048",
        Corretagem_text="2.50",
        Obs_text="",
    )


def test_get_all_operacoes_cripto_ativo_none_retorna_operacoes(
        window, assure_account_exists, _sem_cotacao_ao_vivo):
    """
    Objetivo: GetAllOperacoes cripto com ativo=None, exatamente
    como o chamador cripto da HMI chama, retorna as operações da
    corretora sem quebrar.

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


def test_get_all_operacoes_cripto_ativo_texto_retorna_operacoes(
        window, assure_account_exists, _sem_cotacao_ao_vivo):
    """
    Objetivo: GetAllOperacoes cripto com ativo em texto retorna
    as mesmas operações da corretora, porque o ramo cripto não
    usa o ativo. Regressão do comportamento atual.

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


def test_get_all_operacoes_bolsa_retorna_operacoes(
        window, assure_account_exists):
    """
    Objetivo: GetAllOperacoes bolsa com corretora e ativo em
    texto continua retornando as operações do ativo. Regressão
    do caminho normal do chamador bolsa da HMI, que passa o
    texto do combo de ativos.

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
