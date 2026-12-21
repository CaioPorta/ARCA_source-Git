# -*- coding: utf-8 -*-
"""CRUD funcional das tabelas de trade da Bolsa — Test Plan.

Objetivo: adicionar, alterar e deletar operações de Bolsa pela
HMI verdadeira, conferindo estoque, custo total, custo médio e
resultado com números precisos, incluindo lógica errada
(estoque negativo e data futura).
"""
import pytest




@pytest.mark.skip("Test under development: only Test Plan written")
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
    pass


@pytest.mark.skip("Test under development: only Test Plan written")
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
    pass


@pytest.mark.skip("Test under development: only Test Plan written")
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
    pass


@pytest.mark.skip("Test under development: only Test Plan written")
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
    pass


@pytest.mark.skip("Test under development: only Test Plan written")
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
    pass


@pytest.mark.skip("Test under development: only Test Plan written")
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
    pass


@pytest.mark.skip("Test under development: only Test Plan written")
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
    pass


@pytest.mark.skip("Test under development: only Test Plan written")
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
    pass


@pytest.mark.skip("Test under development: only Test Plan written")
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
    pass


@pytest.mark.skip("Test under development: only Test Plan written")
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
    pass
