# -*- coding: utf-8 -*-
"""CRUD funcional das tabelas de trade de Cripto — Test Case.

Objetivo: adicionar, alterar e deletar operações de criptomoedas
pela HMI verdadeira, conferindo estoque, custo e preço médio de
cada moeda do par com números precisos, incluindo lógica errada
(estoque negativo e data futura). Cripto não tem desdobramento,
grupamento nem bonificação: os tipos próprios são compra, venda,
depósito, saque, drop, burn, stake, unstake, hold e unhold.
"""
import pytest


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_compra():
    """
    Objetivo: adicionar um depósito de 10.000 BRL (preço 1,
    conversão 1, taxa 0) e depois uma compra de 0,5 BTC/BRL a R$
    10.000,00 com taxa de 5 BRL registra estoque de 0,5 BTC e 4.995
    BRL, custo de R$ 5.000,00 em BTC e R$ 5.000,00 em BRL, preço
    médio de R$ 10.000,00 por BTC e de aproximadamente R$ 1,00100100
    por BRL.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas, alteradas e deletadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Abrir Registros de Cripto: tabela vazia.
    2. Adicionar depósito de 10.000 BRL a preço 1, conversão 1 e
       taxa 0: estoque de 10.000 BRL, custo de R$ 10.000,00 e preço
       médio de R$ 1,00.
    3. Adicionar compra de 0,5 BTC/BRL a R$ 10.000,00, conversão 1 e
       taxa de 5 BRL: operação registrada.
    4. Conferir a tabela: estoque de 0,5 BTC e 4.995 BRL, custo de
       R$ 5.000,00 em cada moeda, preço médio de R$ 10.000,00 por
       BTC e de aproximadamente R$ 1,00100100 por BRL.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>

    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo depósito fica selecionado </RESULT>

    # <ACTION> Preencher Par com BRL/BRL, Quantidade com 10000, Preço com 1, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BRL/BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 10.000 BRL, custo de R$ 10.000,00 e preço médio de R$ 1,00 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0,5, Preço com 10000,00, Taxa com 5, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0,5, preço 10000,00, taxa 5, moeda da taxa BRL e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e 4.995 BRL, custo de R$ 5.000,00 em cada moeda, preço médio de R$ 10.000,00 por BTC e de aproximadamente R$ 1,00100100 por BRL </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_venda_parcial():
    """
    Objetivo: vender 0,2 dos 0,5 BTC comprados a preço médio de R$
    10.000,00, por R$ 12.000,00 e taxa 0, registra estoque de 0,3
    BTC e 7.400 BRL, custo de R$ 3.000,00 em BTC e R$ 7.000,00 em
    BRL, preço médio de R$ 10.000,00 por BTC e de aproximadamente R$
    0,94594595 por BRL, com resultado 0.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas, alteradas e deletadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Adicionar depósito de 10.000 BRL a preço 1, conversão 1 e
       taxa 0: estoque de 10.000 BRL e custo de R$ 10.000,00.
    2. Adicionar compra de 0,5 BTC/BRL a R$ 10.000,00 e taxa 0:
       estoque de 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada
       moeda.
    3. Adicionar venda de 0,2 BTC/BRL a R$ 12.000,00 e taxa 0:
       operação registrada.
    4. Conferir a tabela: estoque de 0,3 BTC e 7.400 BRL, custo de
       R$ 3.000,00 em BTC e R$ 7.000,00 em BRL, preço médio de R$
       10.000,00 por BTC e de aproximadamente R$ 0,94594595 por BRL,
       resultado 0.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>

    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo depósito fica selecionado </RESULT>

    # <ACTION> Preencher Par com BRL/BRL, Quantidade com 10000, Preço com 1, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BRL/BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 10.000 BRL e custo de R$ 10.000,00 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0,5, Preço com 10000,00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0,5, preço 10000,00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/07, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/07 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo venda </ACTION>
    # <RESULT> Tipo venda fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0,2, Preço com 12000,00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0,2, preço 12000,00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,3 BTC e 7.400 BRL, custo de R$ 3.000,00 em BTC e R$ 7.000,00 em BRL, preço médio de R$ 10.000,00 por BTC e de aproximadamente R$ 0,94594595 por BRL, resultado 0 </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_deposito():
    """
    Objetivo: adicionar um depósito de 2 BTC a preço de R$
    300.000,00, conversão 1 e taxa 0 registra estoque de 2 BTC,
    custo de R$ 600.000,00 e preço médio de R$ 300.000,00.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas, alteradas e deletadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Abrir Registros de Cripto: tabela vazia.
    2. Adicionar depósito de 2 BTC a preço de R$ 300.000,00,
       conversão 1 e taxa 0 em BTC: operação registrada.
    3. Conferir a tabela: estoque de 2 BTC, custo de R$ 600.000,00 e
       preço médio de R$ 300.000,00.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>

    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo depósito fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BTC, Quantidade com 2, Preço com 300000,00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BTC, quantidade 2, preço 300000,00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 2 BTC, custo de R$ 600.000,00 e preço médio de R$ 300.000,00 </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_saque_parcial():
    """
    Objetivo: sacar 0,5 dos 2 BTC depositados a preço médio de R$
    300.000,00, com taxa 0, registra estoque de 1,5 BTC, custo de R$
    450.000,00, preço médio de R$ 300.000,00 e resultado 0.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas, alteradas e deletadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Adicionar depósito de 2 BTC a preço de R$ 300.000,00,
       conversão 1 e taxa 0: estoque de 2 BTC e custo de R$
       600.000,00.
    2. Adicionar saque de 0,5 BTC com taxa 0: operação registrada.
    3. Conferir a tabela: estoque de 1,5 BTC, custo de R$
       450.000,00, preço médio de R$ 300.000,00 e resultado 0.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>

    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo depósito fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BTC, Quantidade com 2, Preço com 300000,00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BTC, quantidade 2, preço 300000,00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 2 BTC e custo de R$ 600.000,00 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo saque </ACTION>
    # <RESULT> Tipo saque fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BTC, Quantidade com 0,5, Preço com 300000,00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BTC, quantidade 0,5, preço 300000,00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 1,5 BTC, custo de R$ 450.000,00, preço médio de R$ 300.000,00 e resultado 0 </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_drop():
    """
    Objetivo: adicionar um drop de 0,25 BTC sobre 1 BTC depositado a
    preço de R$ 200.000,00 registra estoque de 1,25 BTC, custo
    inalterado de R$ 200.000,00 e preço médio de R$ 160.000,00.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas, alteradas e deletadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Adicionar depósito de 1 BTC a preço de R$ 200.000,00,
       conversão 1 e taxa 0: estoque de 1 BTC, custo de R$
       200.000,00 e preço médio de R$ 200.000,00.
    2. Adicionar drop de 0,25 BTC com taxa 0: operação registrada.
    3. Conferir a tabela: estoque de 1,25 BTC, custo de R$
       200.000,00 e preço médio de R$ 160.000,00.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>

    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo depósito fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BTC, Quantidade com 1, Preço com 200000,00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BTC, quantidade 1, preço 200000,00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 1 BTC, custo de R$ 200.000,00 e preço médio de R$ 200.000,00 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo drop </ACTION>
    # <RESULT> Tipo drop fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BTC, Quantidade com 0,25, Preço com 0, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BTC, quantidade 0,25, preço 0, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 1,25 BTC, custo de R$ 200.000,00 e preço médio de R$ 160.000,00 </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_burn():
    """
    Objetivo: adicionar um burn de 0,25 BTC sobre 1 BTC depositado a
    preço de R$ 200.000,00 registra estoque de 0,75 BTC, custo de R$
    150.000,00, preço médio de R$ 200.000,00 e resultado de -R$
    50.000,00.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas, alteradas e deletadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Adicionar depósito de 1 BTC a preço de R$ 200.000,00,
       conversão 1 e taxa 0: estoque de 1 BTC e custo de R$
       200.000,00.
    2. Adicionar burn de 0,25 BTC com taxa 0: operação registrada.
    3. Conferir a tabela: estoque de 0,75 BTC, custo de R$
       150.000,00, preço médio de R$ 200.000,00 e resultado de -R$
       50.000,00.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>

    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo depósito fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BTC, Quantidade com 1, Preço com 200000,00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BTC, quantidade 1, preço 200000,00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 1 BTC e custo de R$ 200.000,00 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo burn </ACTION>
    # <RESULT> Tipo burn fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BTC, Quantidade com 0,25, Preço com 200000,00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BTC, quantidade 0,25, preço 200000,00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,75 BTC, custo de R$ 150.000,00, preço médio de R$ 200.000,00 e resultado de -R$ 50.000,00 </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_stake_unstake():
    """
    Objetivo: fazer stake de 0,4 BTC e depois unstake de 0,4 BTC
    sobre 1 BTC depositado a preço de R$ 200.000,00 move o estoque
    para 0,6 BTC com 0,4 em stake e de volta para 1 BTC com 0 em
    stake, custo inalterado de R$ 200.000,00.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas, alteradas e deletadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Adicionar depósito de 1 BTC a preço de R$ 200.000,00,
       conversão 1 e taxa 0: estoque de 1 BTC e custo de R$
       200.000,00.
    2. Adicionar stake de 0,4 BTC com taxa 0: estoque de 0,6 BTC,
       stake de 0,4 BTC e custo de R$ 200.000,00.
    3. Adicionar unstake de 0,4 BTC com taxa 0: estoque de 1 BTC,
       stake de 0 BTC e custo de R$ 200.000,00.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>

    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo depósito fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BTC, Quantidade com 1, Preço com 200000,00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BTC, quantidade 1, preço 200000,00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 1 BTC e custo de R$ 200.000,00 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo stake </ACTION>
    # <RESULT> Tipo stake fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BTC, Quantidade com 0,4, Preço com 200000,00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BTC, quantidade 0,4, preço 200000,00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,6 BTC, stake de 0,4 BTC e custo de R$ 200.000,00 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/07, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/07 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo unstake </ACTION>
    # <RESULT> Tipo unstake fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BTC, Quantidade com 0,4, Preço com 200000,00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BTC, quantidade 0,4, preço 200000,00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 1 BTC, stake de 0 BTC e custo de R$ 200.000,00 </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_hold_unhold():
    """
    Objetivo: fazer hold de 0,3 BTC e depois unhold de 0,3 BTC sobre
    1 BTC depositado a preço de R$ 200.000,00 move o estoque para
    0,7 BTC com 0,3 em hold e de volta para 1 BTC com 0 em hold,
    custo inalterado de R$ 200.000,00.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas, alteradas e deletadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Adicionar depósito de 1 BTC a preço de R$ 200.000,00,
       conversão 1 e taxa 0: estoque de 1 BTC e custo de R$
       200.000,00.
    2. Adicionar hold de 0,3 BTC com taxa 0: estoque de 0,7 BTC,
       hold de 0,3 BTC e custo de R$ 200.000,00.
    3. Adicionar unhold de 0,3 BTC com taxa 0: estoque de 1 BTC,
       hold de 0 BTC e custo de R$ 200.000,00.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>

    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo depósito fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BTC, Quantidade com 1, Preço com 200000,00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BTC, quantidade 1, preço 200000,00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 1 BTC e custo de R$ 200.000,00 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo hold </ACTION>
    # <RESULT> Tipo hold fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BTC, Quantidade com 0,3, Preço com 200000,00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BTC, quantidade 0,3, preço 200000,00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,7 BTC, hold de 0,3 BTC e custo de R$ 200.000,00 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/07, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/07 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo unhold </ACTION>
    # <RESULT> Tipo unhold fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BTC, Quantidade com 0,3, Preço com 200000,00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BTC, quantidade 0,3, preço 200000,00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 1 BTC, hold de 0 BTC e custo de R$ 200.000,00 </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_alterar_preco_compra():
    """
    Objetivo: alterar o preço da compra de 0,5 BTC/BRL de R$
    10.000,00 para R$ 12.000,00, sobre um depósito de 10.000 BRL,
    registra estoque de 0,5 BTC e 4.000 BRL, custo de R$ 6.000,00 em
    BTC e R$ 4.000,00 em BRL, preço médio de R$ 12.000,00 por BTC e
    de R$ 1,00 por BRL.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas, alteradas e deletadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Adicionar depósito de 10.000 BRL a preço 1, conversão 1 e
       taxa 0: estoque de 10.000 BRL e custo de R$ 10.000,00.
    2. Adicionar compra de 0,5 BTC/BRL a R$ 10.000,00 e taxa 0:
       estoque de 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada
       moeda.
    3. Alterar o preço da compra para R$ 12.000,00: operação
       alterada.
    4. Conferir a tabela: estoque de 0,5 BTC e 4.000 BRL, custo de
       R$ 6.000,00 em BTC e R$ 4.000,00 em BRL, preço médio de R$
       12.000,00 por BTC e de R$ 1,00 por BRL.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>

    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo depósito fica selecionado </RESULT>

    # <ACTION> Preencher Par com BRL/BRL, Quantidade com 10000, Preço com 1, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BRL/BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 10.000 BRL e custo de R$ 10.000,00 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0,5, Preço com 10000,00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0,5, preço 10000,00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda </RESULT>

    # <ACTION> Selecionar a linha da compra de 0,5 BTC/BRL a R$ 10.000,00 na tabela de operações </ACTION>
    # <RESULT> Linha da compra fica selecionada e os botões Alterar operação e Deletar operação ficam habilitados </RESULT>

    # <ACTION> Clicar em Alterar operação em RegistrosCripto </ACTION>
    # <RESULT> Página AlterarOperacaoCripto abre mostrando Alteração na operação 1 de 1, com par BTC/BRL, quantidade 0,5 e preço 10000,00 </RESULT>

    # <ACTION> Alterar o campo Preço de 10000,00 para 12000,00 </ACTION>
    # <RESULT> Campo Preço mostra 12000,00 e os demais campos ficam inalterados </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e 4.000 BRL, custo de R$ 6.000,00 em BTC e R$ 4.000,00 em BRL, preço médio de R$ 12.000,00 por BTC e de R$ 1,00 por BRL </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_deletar_compra():
    """
    Objetivo: deletar a segunda compra, de 0,25 BTC/BRL a R$
    12.000,00, volta ao estado da primeira compra: estoque de 0,5
    BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda e preço
    médio de R$ 10.000,00 por BTC.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas, alteradas e deletadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Adicionar depósito de 10.000 BRL a preço 1, conversão 1 e
       taxa 0: estoque de 10.000 BRL e custo de R$ 10.000,00.
    2. Adicionar compra de 0,5 BTC/BRL a R$ 10.000,00 e taxa 0:
       estoque de 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada
       moeda.
    3. Adicionar compra de 0,25 BTC/BRL a R$ 12.000,00 e taxa 0:
       estoque de 0,75 BTC e 2.000 BRL, custo de R$ 8.000,00 em BTC
       e R$ 2.000,00 em BRL, preço médio de aproximadamente R$
       10.666,66666667 por BTC.
    4. Deletar a segunda compra: operação deletada.
    5. Conferir a tabela: estoque de 0,5 BTC e 5.000 BRL, custo de
       R$ 5.000,00 em cada moeda e preço médio de R$ 10.000,00 por
       BTC.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>

    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo depósito fica selecionado </RESULT>

    # <ACTION> Preencher Par com BRL/BRL, Quantidade com 10000, Preço com 1, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BRL/BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 10.000 BRL e custo de R$ 10.000,00 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0,5, Preço com 10000,00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0,5, preço 10000,00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/07, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/07 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0,25, Preço com 12000,00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0,25, preço 12000,00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,75 BTC e 2.000 BRL, custo de R$ 8.000,00 em BTC e R$ 2.000,00 em BRL, preço médio de aproximadamente R$ 10.666,66666667 por BTC </RESULT>

    # <ACTION> Selecionar a linha da segunda compra de 0,25 BTC/BRL a R$ 12.000,00 na tabela de operações </ACTION>
    # <RESULT> Linha da segunda compra de 0,25 BTC/BRL a R$ 12.000,00 fica selecionada e os botões Alterar operação e Deletar operação ficam habilitados </RESULT>

    # <ACTION> Clicar em Deletar operação em RegistrosCripto </ACTION>
    # <RESULT> Página DeletarOperacaoCripto abre mostrando somente a segunda compra de 0,25 BTC/BRL a R$ 12.000,00 selecionada para ser deletada </RESULT>

    # <ACTION> Clicar em Deletar operações </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda e preço médio de R$ 10.000,00 por BTC </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_deletar_deposito_que_sustenta_compra():
    """
    Objetivo: deletar o depósito de 10.000 BRL que sustenta a compra
    de 0,5 BTC/BRL a R$ 10.000,00 deixa estoque de 0,5 BTC e -5.000
    BRL, custo de R$ 0,00 nas duas moedas, preço médio de R$ 0,00
    por BTC e aviso de estoque negativo.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas, alteradas e deletadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Adicionar depósito de 10.000 BRL a preço 1, conversão 1 e
       taxa 0: estoque de 10.000 BRL e custo de R$ 10.000,00.
    2. Adicionar compra de 0,5 BTC/BRL a R$ 10.000,00 e taxa 0:
       estoque de 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada
       moeda.
    3. Deletar o depósito: operação deletada e aviso "ESTOQUE
       NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!" aparece.
    4. Conferir a tabela: estoque de 0,5 BTC e -5.000 BRL, custo de
       R$ 0,00 nas duas moedas e preço médio de R$ 0,00 por BTC.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>

    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo depósito fica selecionado </RESULT>

    # <ACTION> Preencher Par com BRL/BRL, Quantidade com 10000, Preço com 1, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BRL/BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 10.000 BRL e custo de R$ 10.000,00 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0,5, Preço com 10000,00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0,5, preço 10000,00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda </RESULT>

    # <ACTION> Selecionar a linha do depósito de 10.000 BRL na tabela de operações </ACTION>
    # <RESULT> Linha do depósito de 10.000 BRL fica selecionada e os botões Alterar operação e Deletar operação ficam habilitados </RESULT>

    # <ACTION> Clicar em Deletar operação em RegistrosCripto </ACTION>
    # <RESULT> Página DeletarOperacaoCripto abre mostrando somente o depósito de 10.000 BRL selecionada para ser deletada </RESULT>

    # <ACTION> Clicar em Deletar operações </ACTION>
    # <RESULT> Aviso "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!" aparece e, ao fechar o aviso, volta para RegistrosCripto </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e -5.000 BRL, custo de R$ 0,00 nas duas moedas e preço médio de R$ 0,00 por BTC </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_venda_maior_que_estoque():
    """
    Objetivo: vender 0,75 BTC/BRL a R$ 12.000,00 tendo só 0,5 BTC
    registra estoque de -0,25 BTC e 14.000 BRL, custo de -R$
    2.500,00 em BTC e R$ 12.500,00 em BRL, preço médio de R$ 0,00
    por BTC e de aproximadamente R$ 0,89285714 por BRL, com aviso de
    estoque negativo.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas, alteradas e deletadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Adicionar depósito de 10.000 BRL a preço 1, conversão 1 e
       taxa 0: estoque de 10.000 BRL e custo de R$ 10.000,00.
    2. Adicionar compra de 0,5 BTC/BRL a R$ 10.000,00 e taxa 0:
       estoque de 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada
       moeda.
    3. Adicionar venda de 0,75 BTC/BRL a R$ 12.000,00 e taxa 0:
       operação registrada e aviso "ESTOQUE NEGATIVO! VERIFIQUE AS
       SUAS OPERAÇÕES!" aparece.
    4. Conferir a tabela: estoque de -0,25 BTC e 14.000 BRL, custo
       de -R$ 2.500,00 em BTC e R$ 12.500,00 em BRL, preço médio de
       R$ 0,00 por BTC e de aproximadamente R$ 0,89285714 por BRL.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>

    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo depósito fica selecionado </RESULT>

    # <ACTION> Preencher Par com BRL/BRL, Quantidade com 10000, Preço com 1, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BRL/BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 10.000 BRL e custo de R$ 10.000,00 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0,5, Preço com 10000,00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0,5, preço 10000,00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/07, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/07 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo venda </ACTION>
    # <RESULT> Tipo venda fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0,75, Preço com 12000,00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0,75, preço 12000,00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Aviso "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!" aparece e, ao fechar o aviso, volta para RegistrosCripto </RESULT>

    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é -0,25 BTC e 14.000 BRL, custo de -R$ 2.500,00 em BTC e R$ 12.500,00 em BRL, preço médio de R$ 0,00 por BTC e de aproximadamente R$ 0,89285714 por BRL </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_compra_data_futura():
    """
    Objetivo: tentar adicionar uma compra de 0,5 BTC/BRL a R$
    10.000,00 com data de 01/01/2099 é recusado com "Data inválida."
    e nenhuma operação fica registrada.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas, alteradas e deletadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Abrir Registros de Cripto: tabela vazia.
    2. Tentar adicionar compra de 0,5 BTC/BRL a R$ 10.000,00, taxa 0
       e data de 01/01/2099: continua na página de nova operação com
       "Data inválida.".
    3. Voltar para Registros de Cripto: tabela continua vazia, 0
       operações registradas.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>

    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2099/01/01, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2099/01/01 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0,5, Preço com 10000,00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0,5, preço 10000,00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Continua em InformarNovaOperacaoCripto e o rótulo de erro mostra "Data inválida." </RESULT>

    # <ACTION> Clicar em voltar em InformarNovaOperacaoCripto </ACTION>
    # <RESULT> Volta para RegistrosCripto, tabela de operações continua vazia e 0 operações registradas </RESULT>
    pass
