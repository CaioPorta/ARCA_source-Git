# -*- coding: utf-8 -*-
"""CRUD funcional das tabelas de trade da Bolsa — Test Case.

Objetivo: adicionar, alterar e deletar operações de Bolsa pela
HMI verdadeira, conferindo estoque, custo total, custo médio e
resultado com números precisos, incluindo lógica errada
(estoque negativo e data futura).
"""
import pytest




@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_compra():
    """
    Objetivo: adicionar uma compra de 100 PETR4 a R$ 10,00 com
    corretagem de R$ 5,00 e TaxaB3 de 0,03% registra estoque
    100, TaxaB3 de R$ 0,30, custo total de R$ 1.005,30 e custo
    médio de R$ 10,053.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de Bolsa e ativo PETR4 registrados.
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
    1. Abrir Registros da Bolsa para PETR4: tabela vazia.
    2. Adicionar compra de 100 a R$ 10,00, corretagem R$ 5,00,
       TaxaB3 0,03%: operação registrada.
    3. Conferir a tabela: estoque 100, TaxaB3 R$ 0,30, custo
       total R$ 1.005,30, custo médio R$ 10,053.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa abre, com a corretora de Bolsa selecionada </RESULT>

    # <ACTION> Clicar em alterar operações da Bolsa </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela de operações vazia e campo Em estoque igual a 0 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Quantidade com 100, Preço com 10,00, Corretagem com 5,00 e Taxa B3 com 0,03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10,00, corretagem 5,00 e Taxa B3 0,03% </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>

    # <ACTION> Conferir a linha registrada e o campo Em estoque em RegistrosBolsa </ACTION>
    # <RESULT> Tabela tem 1 operação de compra de 100 a R$ 10,00, corretagem R$ 5,00, Taxa B3 0,03% e Taxa B3 de R$ 0,30; Em estoque é 100, custo total R$ 1.005,30 e custo médio R$ 10,053 </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_venda_parcial():
    """
    Objetivo: vender 40 dos 100 PETR4 comprados a custo médio
    de R$ 10,053, por R$ 12,00, em dia diferente da compra,
    registra resultado de R$ 72,74, estoque 60 e custo total
    de R$ 603,18.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de Bolsa e ativo PETR4 registrados.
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
    1. Adicionar compra de 100 a R$ 10,00, corretagem R$ 5,00,
       TaxaB3 0,03%: estoque 100, custo médio R$ 10,053.
    2. Adicionar venda de 40 a R$ 12,00 em dia diferente:
       operação registrada.
    3. Conferir a tabela: resultado R$ 72,74, estoque 60,
       custo total R$ 603,18.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa abre, com a corretora de Bolsa selecionada </RESULT>

    # <ACTION> Clicar em alterar operações da Bolsa </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela de operações vazia e campo Em estoque igual a 0 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Quantidade com 100, Preço com 10,00, Corretagem com 5,00 e Taxa B3 com 0,03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10,00, corretagem 5,00 e Taxa B3 0,03% </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>

    # <ACTION> Conferir a compra registrada em RegistrosBolsa </ACTION>
    # <RESULT> Em estoque é 100 e custo médio é R$ 10,053 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo VENDA </ACTION>
    # <RESULT> Tipo VENDA fica selecionado </RESULT>

    # <ACTION> Preencher Quantidade com 40, Preço com 12,00, Corretagem com 5,00 e Taxa B3 com 0,03% </ACTION>
    # <RESULT> Campos mostram quantidade 40, preço 12,00, corretagem 5,00 e Taxa B3 0,03% </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>

    # <ACTION> Conferir a linha da venda e o campo Em estoque em RegistrosBolsa </ACTION>
    # <RESULT> Tabela tem 2 operações; a venda de 40 a R$ 12,00 em 2026/01/06 registra resultado de R$ 72,74, Em estoque é 60 e custo total é R$ 603,18 </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_desdobramento():
    """
    Objetivo: desdobramento 2:1 sobre 100 PETR4 com custo
    total de R$ 1.005,30 registra estoque 200, custo total
    de R$ 1.005,30 e custo médio de R$ 5,0265.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de Bolsa e ativo PETR4 registrados.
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
    1. Adicionar compra de 100 a R$ 10,00, corretagem R$ 5,00,
       TaxaB3 0,03%: estoque 100, custo total R$ 1.005,30.
    2. Adicionar desdobramento 2:1: operação registrada.
    3. Conferir a tabela: estoque 200, custo total
       R$ 1.005,30, custo médio R$ 5,0265.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa abre, com a corretora de Bolsa selecionada </RESULT>

    # <ACTION> Clicar em alterar operações da Bolsa </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela de operações vazia e campo Em estoque igual a 0 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Quantidade com 100, Preço com 10,00, Corretagem com 5,00 e Taxa B3 com 0,03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10,00, corretagem 5,00 e Taxa B3 0,03% </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>

    # <ACTION> Conferir a compra registrada em RegistrosBolsa </ACTION>
    # <RESULT> Em estoque é 100 e custo total é R$ 1.005,30 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo VENDA e depois em Desdobramento </ACTION>
    # <RESULT> Tipo VENDA fica selecionado, a observação passa a começar com "Desdobramento;" e Quantidade, Preço, Corretagem e Taxa B3 são preenchidos com 100, R$ 10,053, 0 e 0 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro e Em estoque é 0 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:01:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:01:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado e a observação passa a começar com "Desdobramento;" </RESULT>

    # <ACTION> Preencher Quantidade com 200, Preço com 5,0265, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 200, preço 5,0265, corretagem 0 e Taxa B3 0 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>

    # <ACTION> Conferir as linhas do desdobramento e o campo Em estoque em RegistrosBolsa </ACTION>
    # <RESULT> Tabela tem 3 operações; Em estoque é 200, custo total é R$ 1.005,30 e custo médio é R$ 5,0265 </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_grupamento():
    """
    Objetivo: grupamento 5:1 sobre 100 PETR4 com custo total
    de R$ 1.005,30 registra estoque 20, custo total de
    R$ 1.005,30 e custo médio de R$ 50,265.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de Bolsa e ativo PETR4 registrados.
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
    1. Adicionar compra de 100 a R$ 10,00, corretagem R$ 5,00,
       TaxaB3 0,03%: estoque 100, custo total R$ 1.005,30.
    2. Adicionar grupamento 5:1: operação registrada.
    3. Conferir a tabela: estoque 20, custo total
       R$ 1.005,30, custo médio R$ 50,265.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa abre, com a corretora de Bolsa selecionada </RESULT>

    # <ACTION> Clicar em alterar operações da Bolsa </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela de operações vazia e campo Em estoque igual a 0 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Quantidade com 100, Preço com 10,00, Corretagem com 5,00 e Taxa B3 com 0,03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10,00, corretagem 5,00 e Taxa B3 0,03% </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>

    # <ACTION> Conferir a compra registrada em RegistrosBolsa </ACTION>
    # <RESULT> Em estoque é 100 e custo total é R$ 1.005,30 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo VENDA e depois em Grupamento </ACTION>
    # <RESULT> Tipo VENDA fica selecionado, a observação passa a começar com "Grupamento;" e Quantidade, Preço, Corretagem e Taxa B3 são preenchidos com 100, R$ 10,053, 0 e 0 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro e Em estoque é 0 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:01:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:01:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado e a observação passa a começar com "Grupamento;" </RESULT>

    # <ACTION> Preencher Quantidade com 20, Preço com 50,265, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 20, preço 50,265, corretagem 0 e Taxa B3 0 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>

    # <ACTION> Conferir as linhas do grupamento e o campo Em estoque em RegistrosBolsa </ACTION>
    # <RESULT> Tabela tem 3 operações; Em estoque é 20, custo total é R$ 1.005,30 e custo médio é R$ 50,265 </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_bonificacao():
    """
    Objetivo: bonificação de 10 PETR4 a R$ 0,00 sobre 100 com
    custo total de R$ 1.005,30 registra estoque 110, custo
    total de R$ 1.005,30 e custo médio de aproximadamente R$ 9,1391.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de Bolsa e ativo PETR4 registrados.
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
    1. Adicionar compra de 100 a R$ 10,00, corretagem R$ 5,00,
       TaxaB3 0,03%: estoque 100, custo total R$ 1.005,30.
    2. Adicionar bonificação de 10 a R$ 0,00: operação
       registrada.
    3. Conferir a tabela: estoque 110, custo total
       R$ 1.005,30, custo médio aproximadamente R$ 9,1391.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa abre, com a corretora de Bolsa selecionada </RESULT>

    # <ACTION> Clicar em alterar operações da Bolsa </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela de operações vazia e campo Em estoque igual a 0 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Quantidade com 100, Preço com 10,00, Corretagem com 5,00 e Taxa B3 com 0,03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10,00, corretagem 5,00 e Taxa B3 0,03% </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>

    # <ACTION> Conferir a compra registrada em RegistrosBolsa </ACTION>
    # <RESULT> Em estoque é 100 e custo total é R$ 1.005,30 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado e a observação passa a começar com "Bonificação;" </RESULT>

    # <ACTION> Preencher Quantidade com 10, Preço com 0, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 10, preço 0, corretagem 0 e Taxa B3 0 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>

    # <ACTION> Conferir a linha da bonificação e o campo Em estoque em RegistrosBolsa </ACTION>
    # <RESULT> Tabela tem 2 operações; a bonificação de 10 a R$ 0,00 registra Em estoque igual a 110, custo total de R$ 1.005,30 e custo médio de aproximadamente R$ 9,1391 </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_alterar_preco_compra():
    """
    Objetivo: alterar o preço da compra de 100 PETR4 de
    R$ 10,00 para R$ 11,00, com corretagem de R$ 5,00 e
    TaxaB3 de 0,03%, registra TaxaB3 de R$ 0,33, custo total
    de R$ 1.105,33 e custo médio de R$ 11,0533.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de Bolsa e ativo PETR4 registrados.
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
    1. Adicionar compra de 100 a R$ 10,00, corretagem R$ 5,00,
       TaxaB3 0,03%: custo total R$ 1.005,30.
    2. Alterar o preço da compra para R$ 11,00: operação
       alterada.
    3. Conferir a tabela: TaxaB3 R$ 0,33, custo total
       R$ 1.105,33, custo médio R$ 11,0533.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa abre, com a corretora de Bolsa selecionada </RESULT>

    # <ACTION> Clicar em alterar operações da Bolsa </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela de operações vazia e campo Em estoque igual a 0 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Quantidade com 100, Preço com 10,00, Corretagem com 5,00 e Taxa B3 com 0,03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10,00, corretagem 5,00 e Taxa B3 0,03% </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>

    # <ACTION> Conferir a compra registrada em RegistrosBolsa </ACTION>
    # <RESULT> Custo total é R$ 1.005,30 </RESULT>

    # <ACTION> Selecionar a linha da compra de 100 na tabela de operações </ACTION>
    # <RESULT> Linha da compra fica selecionada e os botões Alterar operação e Deletar operação ficam habilitados </RESULT>

    # <ACTION> Clicar em Alterar operação </ACTION>
    # <RESULT> Página AlterarOperacoesBolsa abre mostrando a alteração na operação 1 de 1, com quantidade 100, preço R$ 10,00, corretagem R$ 5,00 e Taxa B3 0,03% </RESULT>

    # <ACTION> Alterar o campo Preço de 10,00 para 11,00, sem mexer nos outros campos </ACTION>
    # <RESULT> Campo Preço mostra 11,00 e os demais campos continuam como estavam </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>

    # <ACTION> Conferir a linha alterada e o campo Em estoque em RegistrosBolsa </ACTION>
    # <RESULT> Tabela tem 1 operação de compra de 100 a R$ 11,00 com Taxa B3 de R$ 0,33; Em estoque é 100, custo total é R$ 1.105,33 e custo médio é R$ 11,0533 </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_deletar_compra():
    """
    Objetivo: deletar a compra de 50 PETR4 a R$ 12,00,
    restando a compra de 100 a R$ 10,00 sem taxas, registra
    estoque 100, custo total de R$ 1.000,00 e custo médio
    de R$ 10,00.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de Bolsa e ativo PETR4 registrados.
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
    1. Adicionar compra de 100 a R$ 10,00 sem taxas: estoque
       100, custo total R$ 1.000,00.
    2. Adicionar compra de 50 a R$ 12,00 sem taxas: estoque
       150.
    3. Deletar a compra de 50: operação removida.
    4. Conferir a tabela: estoque 100, custo total
       R$ 1.000,00, custo médio R$ 10,00.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa abre, com a corretora de Bolsa selecionada </RESULT>

    # <ACTION> Clicar em alterar operações da Bolsa </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela de operações vazia e campo Em estoque igual a 0 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Quantidade com 100, Preço com 10,00, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10,00, corretagem 0 e Taxa B3 0 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>

    # <ACTION> Conferir a primeira compra registrada em RegistrosBolsa </ACTION>
    # <RESULT> Em estoque é 100 e custo total é R$ 1.000,00 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Quantidade com 50, Preço com 12,00, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 50, preço 12,00, corretagem 0 e Taxa B3 0 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>

    # <ACTION> Conferir as duas compras registradas em RegistrosBolsa </ACTION>
    # <RESULT> Tabela tem 2 operações e Em estoque é 150 </RESULT>

    # <ACTION> Selecionar a linha da compra de 50 a R$ 12,00 na tabela de operações </ACTION>
    # <RESULT> Linha da compra de 50 fica selecionada e os botões Alterar operação e Deletar operação ficam habilitados </RESULT>

    # <ACTION> Clicar em Deletar operação </ACTION>
    # <RESULT> Página DeletarOperacoesBolsa abre mostrando somente a compra de 50 a R$ 12,00 selecionada para ser deletada </RESULT>

    # <ACTION> Clicar em Deletar operações </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>

    # <ACTION> Conferir a tabela e o campo Em estoque em RegistrosBolsa </ACTION>
    # <RESULT> Tabela tem 1 operação, a compra de 100 a R$ 10,00; Em estoque é 100, custo total é R$ 1.000,00 e custo médio é R$ 10,00 </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_deletar_compra_que_sustenta_venda():
    """
    Objetivo: deletar a compra de 100 PETR4 a R$ 10,00 que
    sustenta a venda de 60 a R$ 12,00 gera lógica errada
    visível: estoque -60, custo total de R$ -720,00, custo
    médio de R$ 12,00 e aviso de ESTOQUE NEGATIVO.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de Bolsa e ativo PETR4 registrados.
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
    1. Adicionar compra de 100 a R$ 10,00 sem taxas: estoque
       100.
    2. Adicionar venda de 60 a R$ 12,00 em dia diferente:
       estoque 40.
    3. Deletar a compra de 100: operação removida.
    4. Conferir a tabela: estoque -60, custo total
       R$ -720,00, custo médio R$ 12,00, aviso de ESTOQUE
       NEGATIVO.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa abre, com a corretora de Bolsa selecionada </RESULT>

    # <ACTION> Clicar em alterar operações da Bolsa </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela de operações vazia e campo Em estoque igual a 0 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Quantidade com 100, Preço com 10,00, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10,00, corretagem 0 e Taxa B3 0 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>

    # <ACTION> Conferir a compra registrada em RegistrosBolsa </ACTION>
    # <RESULT> Em estoque é 100 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo VENDA </ACTION>
    # <RESULT> Tipo VENDA fica selecionado </RESULT>

    # <ACTION> Preencher Quantidade com 60, Preço com 12,00, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 60, preço 12,00, corretagem 0 e Taxa B3 0 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>

    # <ACTION> Conferir a venda registrada em RegistrosBolsa </ACTION>
    # <RESULT> Tabela tem 2 operações e Em estoque é 40 </RESULT>

    # <ACTION> Selecionar a linha da compra de 100 a R$ 10,00 na tabela de operações </ACTION>
    # <RESULT> Linha da compra de 100 fica selecionada e os botões Alterar operação e Deletar operação ficam habilitados </RESULT>

    # <ACTION> Clicar em Deletar operação </ACTION>
    # <RESULT> Página DeletarOperacoesBolsa abre mostrando somente a compra de 100 a R$ 10,00 selecionada para ser deletada </RESULT>

    # <ACTION> Clicar em Deletar operações </ACTION>
    # <RESULT> Aviso "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!" aparece e, ao fechar o aviso, volta para RegistrosBolsa </RESULT>

    # <ACTION> Conferir a tabela e o campo Em estoque em RegistrosBolsa </ACTION>
    # <RESULT> Tabela tem 1 operação, a venda de 60 a R$ 12,00; Em estoque é -60, custo total é R$ -720,00 e custo médio é R$ 12,00 </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_venda_maior_que_estoque():
    """
    Objetivo: vender 150 PETR4 com estoque de 100 comprados
    a custo médio de R$ 10,053, por R$ 12,00, gera lógica
    errada visível: resultado de R$ 286,51, estoque -50,
    custo total de R$ -502,65 e aviso de ESTOQUE NEGATIVO.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de Bolsa e ativo PETR4 registrados.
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
    1. Adicionar compra de 100 a R$ 10,00, corretagem R$ 5,00,
       TaxaB3 0,03%: estoque 100, custo médio R$ 10,053.
    2. Adicionar venda de 150 a R$ 12,00 em dia diferente:
       operação registrada.
    3. Conferir a tabela: resultado R$ 286,51, estoque -50,
       custo total R$ -502,65, aviso de ESTOQUE NEGATIVO.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa abre, com a corretora de Bolsa selecionada </RESULT>

    # <ACTION> Clicar em alterar operações da Bolsa </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela de operações vazia e campo Em estoque igual a 0 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/05, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/05 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Quantidade com 100, Preço com 10,00, Corretagem com 5,00 e Taxa B3 com 0,03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10,00, corretagem 5,00 e Taxa B3 0,03% </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>

    # <ACTION> Conferir a compra registrada em RegistrosBolsa </ACTION>
    # <RESULT> Em estoque é 100 e custo médio é R$ 10,053 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2026/01/06, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/01/06 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo VENDA </ACTION>
    # <RESULT> Tipo VENDA fica selecionado </RESULT>

    # <ACTION> Preencher Quantidade com 150, Preço com 12,00, Corretagem com 5,00 e Taxa B3 com 0,03% </ACTION>
    # <RESULT> Campos mostram quantidade 150, preço 12,00, corretagem 5,00 e Taxa B3 0,03% </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Aviso "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!" aparece e, ao fechar o aviso, volta para RegistrosBolsa </RESULT>

    # <ACTION> Conferir a linha da venda e o campo Em estoque em RegistrosBolsa </ACTION>
    # <RESULT> Tabela tem 2 operações; a venda de 150 a R$ 12,00 registra resultado de R$ 286,51, Em estoque é -50 e custo total é R$ -502,65 </RESULT>
    pass


@pytest.mark.skip("Test under development: only Test Case written")
@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_compra_data_futura():
    """
    Objetivo: adicionar compra de 100 PETR4 com data futura
    de 2099-01-01 é recusada e nenhuma operação fica
    registrada.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de Bolsa e ativo PETR4 registrados.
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
    1. Abrir Registros da Bolsa para PETR4: tabela vazia.
    2. Adicionar compra de 100 a R$ 10,00 com data
       2099-01-01: operação recusada.
    3. Conferir a tabela: 0 operações registradas.
    """
    # <ACTION> Abrir Negociações a partir da Home e depois Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa abre, com a corretora de Bolsa selecionada </RESULT>

    # <ACTION> Clicar em alterar operações da Bolsa </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela de operações vazia e campo Em estoque igual a 0 </RESULT>

    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>

    # <ACTION> Abrir o calendário e selecionar a data 2099/01/01, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2099/01/01 e botão de relógio mostra 10:00:00 </RESULT>

    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo COMPRA fica selecionado </RESULT>

    # <ACTION> Preencher Quantidade com 100, Preço com 10,00, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10,00, corretagem 0 e Taxa B3 0 </RESULT>

    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Continua em InformarNovaOperacaoBolsa e o rótulo de erro mostra "Data inválida." </RESULT>

    # <ACTION> Clicar em voltar em InformarNovaOperacaoBolsa </ACTION>
    # <RESULT> Página RegistrosBolsa abre com a tabela com 0 operações registradas e Em estoque igual a 0 </RESULT>
    pass
