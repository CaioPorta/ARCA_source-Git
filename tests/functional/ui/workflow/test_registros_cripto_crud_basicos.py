# -*- coding: utf-8 -*-
"""Sequências específicas de Cripto — Testes básicos.

Objetivo: inserir pela UI as operações das planilhas de
referência (dados.xlsx, dados2.xlsx e dados3.xlsx) e conferir
cada linha contra a planilha. Estes testes rodam no run
"Testes básicos" da CI (scripts/ci_partitions.py).
"""
import pytest

import tests.libs.crud_cripto_helpers as crud
import tests.libs.ui_nav_helpers as nav
from tests.libs.logger_setup import logger


# 227 operações pela UI: acima do timeout padrão de 90s no runner.
@pytest.mark.timeout(300)
@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_sequencia_especifica_1(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: inserir pela UI as 227 operações da sequência
    específica 1 (2021-02-07 a 2021-08-31, 18 moedas) e conferir
    cada linha da tabela de RegistrosCripto e, a cada registro,
    resultado, cotação BRL, volume, estoque, custo e preço médio
    de cada moeda contra a planilha de referência.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas; dados em
      `tests/assets/cripto_sequencia_especifica.csv`.
    - Usuário insere data (UTC-3), par, tipo, preço, quantidade,
      taxa e moeda da taxa; harness insere conversão e
      observação.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Inserir as 227 operações pela UI, conferindo o Refinado
       a cada registro: sem divergência da planilha.
    2. Voltar a RegistrosCripto: cada linha da tabela da UI é
       a operação correspondente da planilha.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    # <ACTION> Inserir as 227 operações da sequência específica 1 pela UI, conferindo o Refinado a cada registro </ACTION>
    # <RESULT> Nenhuma divergência da planilha em resultado, cotação BRL, volume, estoque, custo e preço médio </RESULT>
    resultado = crud.executar_sequencia_especifica(
        harness, "cripto_sequencia_especifica.csv")
    assert resultado["operacoes"] == 227
    assert resultado["divergencias"] == [], resultado["divergencias"][:30]
    logger.info('[OK] Nenhuma divergência da planilha em resultado, cotação BRL, volume, estoque, custo e preço médio.')
    # <ACTION> Conferir cada linha da tabela de operações em RegistrosCripto </ACTION>
    # <RESULT> Cada linha da UI é a operação correspondente da planilha, sem popup de erro </RESULT>
    assert resultado["linhas_ui"] == resultado["esperado_ui"]
    assert popups == []
    logger.info('[OK] Cada linha da UI é a operação correspondente da planilha, sem popup de erro.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_sequencia_especifica_2(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: inserir pela UI as 10 operações da sequência
    específica 2 (drops de BAT, ADA e BCH) e conferir cada linha
    da tabela de RegistrosCripto e, a cada registro, resultado,
    cotação BRL, volume, estoque, custo e preço médio de cada
    moeda contra a planilha de referência.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas; dados em
      `tests/assets/cripto_sequencia_especifica_2.csv`.
    - Usuário insere data (UTC-3), par, tipo, preço, quantidade,
      taxa e moeda da taxa; harness insere conversão e
      observação.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Inserir as 10 operações pela UI, conferindo o Refinado a
       cada registro: sem divergência da planilha.
    2. Voltar a RegistrosCripto: cada linha da tabela da UI é
       a operação correspondente da planilha.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    # <ACTION> Inserir as 10 operações da sequência específica 2 pela UI, conferindo o Refinado a cada registro </ACTION>
    # <RESULT> Nenhuma divergência da planilha em resultado, cotação BRL, volume, estoque, custo e preço médio </RESULT>
    resultado = crud.executar_sequencia_especifica(
        harness, "cripto_sequencia_especifica_2.csv")
    assert resultado["operacoes"] == 10
    assert resultado["divergencias"] == [], resultado["divergencias"][:30]
    logger.info('[OK] Nenhuma divergência da planilha em resultado, cotação BRL, volume, estoque, custo e preço médio.')
    # <ACTION> Conferir cada linha da tabela de operações em RegistrosCripto </ACTION>
    # <RESULT> Cada linha da UI é a operação correspondente da planilha, sem popup de erro </RESULT>
    assert resultado["linhas_ui"] == resultado["esperado_ui"]
    assert popups == []
    logger.info('[OK] Cada linha da UI é a operação correspondente da planilha, sem popup de erro.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_sequencia_especifica_3(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: inserir pela UI as 25 operações da sequência
    específica 3 (BCH, DOT, ETC, IOTA, DCR, LINK, ETH e BTC) e
    conferir cada linha da tabela de RegistrosCripto e, a cada
    registro, resultado, cotação BRL, volume, estoque, custo e
    preço médio de cada moeda contra a planilha de referência.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas; dados em
      `tests/assets/cripto_sequencia_especifica_3.csv`.
    - Usuário insere data (UTC-3), par, tipo, preço, quantidade,
      taxa e moeda da taxa; harness insere conversão e
      observação.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Inserir as 25 operações pela UI, conferindo o Refinado a
       cada registro: sem divergência da planilha.
    2. Voltar a RegistrosCripto: cada linha da tabela da UI é
       a operação correspondente da planilha.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    # <ACTION> Inserir as 25 operações da sequência específica 3 pela UI, conferindo o Refinado a cada registro </ACTION>
    # <RESULT> Nenhuma divergência da planilha em resultado, cotação BRL, volume, estoque, custo e preço médio </RESULT>
    resultado = crud.executar_sequencia_especifica(
        harness, "cripto_sequencia_especifica_3.csv")
    assert resultado["operacoes"] == 25
    assert resultado["divergencias"] == [], resultado["divergencias"][:30]
    logger.info('[OK] Nenhuma divergência da planilha em resultado, cotação BRL, volume, estoque, custo e preço médio.')
    # <ACTION> Conferir cada linha da tabela de operações em RegistrosCripto </ACTION>
    # <RESULT> Cada linha da UI é a operação correspondente da planilha, sem popup de erro </RESULT>
    assert resultado["linhas_ui"] == resultado["esperado_ui"]
    assert popups == []
    logger.info('[OK] Cada linha da UI é a operação correspondente da planilha, sem popup de erro.')
