# -*- coding: utf-8 -*-
"""CRUD funcional das tabelas de trade da Bolsa — Python Test.

Objetivo: adicionar, alterar e deletar operações de Bolsa pela
HMI verdadeira, conferindo estoque, custo total, custo médio e
resultado com números precisos, incluindo lógica errada
(estoque negativo e data futura).
"""
import pytest

import tests.libs.crud_bolsa_helpers as crud
import tests.libs.ui_nav_helpers as nav
from tests.libs.logger_setup import logger



@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_compra(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '5.00', '0.03%')
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 1 operação de compra de 100 a R$ 10,00 com Taxa B3 de R$ 0,30; Em estoque é 100, custo total R$ 1.005,30 e custo médio R$ 10,053 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 1
    assert estado["linhas"][0][1:7] == ("Compra", "100", "10.00", "5.00", "0.03", "0.30")
    assert float(estado["estoque"]) == 100
    operacoes = crud.operacoes_bruto(window)
    assert len(operacoes) == 1
    assert operacoes[0]["TaxaB3"] == 0.30
    assert operacoes[0]["Estoque"] == 100
    assert round(operacoes[0]["CustoTotal"], 4) == 1005.30
    assert round(operacoes[0]["CustoMedio"], 4) == 10.053
    logger.info('[OK] Tabela tem 1 operação de compra de 100 a R$ 10,00 com Taxa B3 de R$ 0,30; Em estoque é 100, custo total R$ 1.005,30 e custo médio R$ 10,053.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_venda_parcial(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: vender 40 dos 100 PETR4 comprados a custo médio
    de R$ 10,053, por R$ 12,00, em dia diferente da compra,
    registra resultado de R$ 72,73, estoque 60 e custo total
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
    3. Conferir a tabela: resultado R$ 72,73, estoque 60,
       custo total R$ 603,18.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '5.00', '0.03%')
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo VENDA </ACTION>
    # <RESULT> Tipo Venda fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Venda"), "Button_Venda"
    crud.clicar(window, qtbot, "Button_Venda", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Venda"
    logger.info('[OK] Tipo Venda fica selecionado.')
    # <ACTION> Preencher Quantidade com 40, Preço com 12.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 40, preço 12.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "40", "12.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('40', '12.00', '5.00', '0.03%')
    logger.info('[OK] Campos mostram quantidade 40, preço 12.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 2 operações; a venda de 40 a R$ 12,00 registra resultado de R$ 72,73, Em estoque é 60 e custo total é R$ 603,18 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 2
    assert float(estado["estoque"]) == 60
    operacoes = crud.operacoes_bruto(window)
    assert operacoes[-1]["Tipo"] == "Venda"
    assert round(operacoes[-1]["Resultado"], 4) == 72.73
    assert operacoes[-1]["Estoque"] == 60
    assert round(operacoes[-1]["CustoTotal"], 4) == 603.18
    logger.info('[OK] Tabela tem 2 operações; a venda de 40 a R$ 12,00 registra resultado de R$ 72,73, Em estoque é 60 e custo total é R$ 603,18.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_desdobramento(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '5.00', '0.03%')
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo VENDA e depois em Desdobramento </ACTION>
    # <RESULT> Tipo Venda fica selecionado e a observação começa com "Desdobramento;" </RESULT>
    assert nav.is_clickable(window, "Button_Venda"), "Button_Venda"
    crud.clicar(window, qtbot, "Button_Venda", harness.for_visual_check)
    assert nav.is_clickable(window, "Button_Desdobramento"), "Button_Desdobramento"
    crud.clicar(window, qtbot, "Button_Desdobramento", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Venda"
    assert formulario["obs"].startswith("Desdobramento;")
    logger.info('[OK] Tipo Venda fica selecionado e a observação começa com "Desdobramento;".')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.053, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.053, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.053", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.053', '0', '0')
    logger.info('[OK] Campos mostram quantidade 100, preço 10.053, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:01:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:01:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 1)
    assert data_hora == ("2026/1/6", "10:01:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:01:00.')
    # <ACTION> Clicar no tipo COMPRA e depois em Desdobramento </ACTION>
    # <RESULT> Tipo Compra fica selecionado e a observação começa com "Desdobramento;" </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    assert nav.is_clickable(window, "Button_Desdobramento"), "Button_Desdobramento"
    crud.clicar(window, qtbot, "Button_Desdobramento", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra"
    assert formulario["obs"].startswith("Desdobramento;")
    logger.info('[OK] Tipo Compra fica selecionado e a observação começa com "Desdobramento;".')
    # <ACTION> Preencher Quantidade com 200, Preço com 5.0265, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 200, preço 5.0265, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "200", "5.0265", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('200', '5.0265', '0', '0')
    logger.info('[OK] Campos mostram quantidade 200, preço 5.0265, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 3 operações; Em estoque é 200, custo total é R$ 1.005,30 e custo médio é R$ 5,0265 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 3
    assert float(estado["estoque"]) == 200
    operacoes = crud.operacoes_bruto(window)
    assert operacoes[-1]["Estoque"] == 200
    assert round(operacoes[-1]["CustoTotal"], 4) == 1005.30
    assert round(operacoes[-1]["CustoMedio"], 4) == 5.0265
    logger.info('[OK] Tabela tem 3 operações; Em estoque é 200, custo total é R$ 1.005,30 e custo médio é R$ 5,0265.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_grupamento(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '5.00', '0.03%')
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo VENDA e depois em Grupamento </ACTION>
    # <RESULT> Tipo Venda fica selecionado e a observação começa com "Grupamento;" </RESULT>
    assert nav.is_clickable(window, "Button_Venda"), "Button_Venda"
    crud.clicar(window, qtbot, "Button_Venda", harness.for_visual_check)
    assert nav.is_clickable(window, "Button_Grupamento"), "Button_Grupamento"
    crud.clicar(window, qtbot, "Button_Grupamento", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Venda"
    assert formulario["obs"].startswith("Grupamento;")
    logger.info('[OK] Tipo Venda fica selecionado e a observação começa com "Grupamento;".')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.053, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.053, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.053", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.053', '0', '0')
    logger.info('[OK] Campos mostram quantidade 100, preço 10.053, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:01:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:01:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 1)
    assert data_hora == ("2026/1/6", "10:01:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:01:00.')
    # <ACTION> Clicar no tipo COMPRA e depois em Grupamento </ACTION>
    # <RESULT> Tipo Compra fica selecionado e a observação começa com "Grupamento;" </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    assert nav.is_clickable(window, "Button_Grupamento"), "Button_Grupamento"
    crud.clicar(window, qtbot, "Button_Grupamento", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra"
    assert formulario["obs"].startswith("Grupamento;")
    logger.info('[OK] Tipo Compra fica selecionado e a observação começa com "Grupamento;".')
    # <ACTION> Preencher Quantidade com 20, Preço com 50.265, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 20, preço 50.265, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "20", "50.265", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('20', '50.265', '0', '0')
    logger.info('[OK] Campos mostram quantidade 20, preço 50.265, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 3 operações; Em estoque é 20, custo total é R$ 1.005,30 e custo médio é R$ 50,265 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 3
    assert float(estado["estoque"]) == 20
    operacoes = crud.operacoes_bruto(window)
    assert operacoes[-1]["Estoque"] == 20
    assert round(operacoes[-1]["CustoTotal"], 4) == 1005.30
    assert round(operacoes[-1]["CustoMedio"], 4) == 50.265
    logger.info('[OK] Tabela tem 3 operações; Em estoque é 20, custo total é R$ 1.005,30 e custo médio é R$ 50,265.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_bonificacao(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '5.00', '0.03%')
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA e depois em Bonificação </ACTION>
    # <RESULT> Tipo Compra fica selecionado e a observação começa com "Bonificação;" </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    assert nav.is_clickable(window, "Button_Bonificacao"), "Button_Bonificacao"
    crud.clicar(window, qtbot, "Button_Bonificacao", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra"
    assert formulario["obs"].startswith("Bonificação;")
    logger.info('[OK] Tipo Compra fica selecionado e a observação começa com "Bonificação;".')
    # <ACTION> Preencher Quantidade com 10, Preço com 0, Corretagem com 0 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 10, preço 0, corretagem 0 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "10", "0", "0", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('10', '0', '0', '0.03%')
    logger.info('[OK] Campos mostram quantidade 10, preço 0, corretagem 0 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 2 operações; a bonificação de 10 a R$ 0,00 registra Em estoque igual a 110, custo total de R$ 1.005,30 e custo médio de aproximadamente R$ 9,1391 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 2
    assert float(estado["estoque"]) == 110
    operacoes = crud.operacoes_bruto(window)
    assert operacoes[-1]["Obs"].startswith("Bonificação;")
    assert operacoes[-1]["Estoque"] == 110
    assert round(operacoes[-1]["CustoTotal"], 4) == 1005.30
    assert round(operacoes[-1]["CustoMedio"], 4) == 9.1391
    logger.info('[OK] Tabela tem 2 operações; a bonificação de 10 a R$ 0,00 registra Em estoque igual a 110, custo total de R$ 1.005,30 e custo médio de aproximadamente R$ 9,1391.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_alterar_preco_compra(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '5.00', '0.03%')
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Selecionar a linha da compra de 100 na tabela de operações </ACTION>
    # <RESULT> Linha da compra fica selecionada e Alterar operação e Deletar operação estão clicáveis </RESULT>
    selecionadas = crud.selecionar_linha(window, qtbot, 0, harness.for_visual_check)
    assert selecionadas == [0]
    assert nav.is_clickable(window, "Button_AlterarOperacao"), "Button_AlterarOperacao"
    assert nav.is_clickable(window, "Button_DeletarOperacao"), "Button_DeletarOperacao"
    logger.info('[OK] Linha da compra fica selecionada e Alterar operação e Deletar operação estão clicáveis.')
    # <ACTION> Clicar em Alterar operação </ACTION>
    # <RESULT> Página AlterarOperacoesBolsa abre na operação 1 de 1, com quantidade 100, preço 10.0, corretagem 5.0 e Taxa B3 0.03% </RESULT>
    crud.clicar(window, qtbot, "Button_AlterarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "AlterarOperacoesBolsa"
    assert crud.texto_rotulo(window, "Label_Msg1") == "Alteração na operação 1 de 1"
    formulario = crud.estado_formulario(window)
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ("100", "10.0", "5.0", "0.03%")
    logger.info('[OK] Página AlterarOperacoesBolsa abre na operação 1 de 1, com quantidade 100, preço 10.0, corretagem 5.0 e Taxa B3 0.03%.')
    # <ACTION> Alterar o campo Preço de 10.0 para 11.00, sem mexer nos outros campos </ACTION>
    # <RESULT> Campo Preço mostra 11.00 e os demais campos continuam como estavam </RESULT>
    formulario = crud.alterar_preco(window, "11.00")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ("100", "11.00", "5.0", "0.03%")
    logger.info('[OK] Campo Preço mostra 11.00 e os demais campos continuam como estavam.')
    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Volta para RegistrosBolsa sem aviso de erro.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 1 operação de compra de 100 a R$ 11,00 com Taxa B3 de R$ 0,33; Em estoque é 100, custo total é R$ 1.105,33 e custo médio é R$ 11,0533 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 1
    assert float(estado["estoque"]) == 100
    operacoes = crud.operacoes_bruto(window)
    assert operacoes[0]["Preco"] == 11.00
    assert operacoes[0]["TaxaB3"] == 0.33
    assert round(operacoes[0]["CustoTotal"], 4) == 1105.33
    assert round(operacoes[0]["CustoMedio"], 4) == 11.0533
    logger.info('[OK] Tabela tem 1 operação de compra de 100 a R$ 11,00 com Taxa B3 de R$ 0,33; Em estoque é 100, custo total é R$ 1.105,33 e custo médio é R$ 11,0533.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_deletar_compra(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '0', '0')
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 50, Preço com 12.00, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 50, preço 12.00, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "50", "12.00", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('50', '12.00', '0', '0')
    logger.info('[OK] Campos mostram quantidade 50, preço 12.00, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Selecionar a linha da compra de 50 a R$ 12,00 na tabela de operações </ACTION>
    # <RESULT> Linha da compra de 50 a R$ 12,00 fica selecionada e Alterar operação e Deletar operação estão clicáveis </RESULT>
    selecionadas = crud.selecionar_linha(window, qtbot, 0, harness.for_visual_check)
    assert selecionadas == [0]
    assert nav.is_clickable(window, "Button_AlterarOperacao"), "Button_AlterarOperacao"
    assert nav.is_clickable(window, "Button_DeletarOperacao"), "Button_DeletarOperacao"
    logger.info('[OK] Linha da compra de 50 a R$ 12,00 fica selecionada e Alterar operação e Deletar operação estão clicáveis.')
    # <ACTION> Clicar em Deletar operação </ACTION>
    # <RESULT> Página DeletarOperacoesBolsa abre mostrando somente a operação da compra de 50 a R$ 12,00 selecionada para ser deletada </RESULT>
    crud.clicar(window, qtbot, "Button_DeletarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "DeletarOperacoesBolsa"
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 1
    logger.info('[OK] Página DeletarOperacoesBolsa abre mostrando somente a operação da compra de 50 a R$ 12,00 selecionada para ser deletada.')
    # <ACTION> Clicar em Deletar operações </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>
    assert nav.is_clickable(window, "Button_DeletarOperacoes"), "Button_DeletarOperacoes"
    crud.clicar(window, qtbot, "Button_DeletarOperacoes", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Volta para RegistrosBolsa sem aviso de erro.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 1 operação, a compra de 100 a R$ 10,00; Em estoque é 100, custo total é R$ 1.000,00 e custo médio é R$ 10,00 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 1
    assert float(estado["estoque"]) == 100
    operacoes = crud.operacoes_bruto(window)
    assert len(operacoes) == 1
    assert operacoes[0]["Qqt"] == 100
    assert round(operacoes[0]["CustoTotal"], 4) == 1000.00
    assert round(operacoes[0]["CustoMedio"], 4) == 10.00
    logger.info('[OK] Tabela tem 1 operação, a compra de 100 a R$ 10,00; Em estoque é 100, custo total é R$ 1.000,00 e custo médio é R$ 10,00.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_deletar_compra_que_sustenta_venda(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '0', '0')
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo VENDA </ACTION>
    # <RESULT> Tipo Venda fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Venda"), "Button_Venda"
    crud.clicar(window, qtbot, "Button_Venda", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Venda"
    logger.info('[OK] Tipo Venda fica selecionado.')
    # <ACTION> Preencher Quantidade com 60, Preço com 12.00, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 60, preço 12.00, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "60", "12.00", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('60', '12.00', '0', '0')
    logger.info('[OK] Campos mostram quantidade 60, preço 12.00, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Selecionar a linha da compra de 100 a R$ 10,00 na tabela de operações </ACTION>
    # <RESULT> Linha da compra de 100 a R$ 10,00 fica selecionada e Alterar operação e Deletar operação estão clicáveis </RESULT>
    selecionadas = crud.selecionar_linha(window, qtbot, 1, harness.for_visual_check)
    assert selecionadas == [1]
    assert nav.is_clickable(window, "Button_AlterarOperacao"), "Button_AlterarOperacao"
    assert nav.is_clickable(window, "Button_DeletarOperacao"), "Button_DeletarOperacao"
    logger.info('[OK] Linha da compra de 100 a R$ 10,00 fica selecionada e Alterar operação e Deletar operação estão clicáveis.')
    # <ACTION> Clicar em Deletar operação </ACTION>
    # <RESULT> Página DeletarOperacoesBolsa abre mostrando somente a operação da compra de 100 a R$ 10,00 selecionada para ser deletada </RESULT>
    crud.clicar(window, qtbot, "Button_DeletarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "DeletarOperacoesBolsa"
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 1
    logger.info('[OK] Página DeletarOperacoesBolsa abre mostrando somente a operação da compra de 100 a R$ 10,00 selecionada para ser deletada.')
    # <ACTION> Clicar em Deletar operações </ACTION>
    # <RESULT> Aviso "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!" aparece e volta para RegistrosBolsa </RESULT>
    assert nav.is_clickable(window, "Button_DeletarOperacoes"), "Button_DeletarOperacoes"
    crud.clicar(window, qtbot, "Button_DeletarOperacoes", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert ("about", "Aviso", "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!") in popups
    logger.info('[OK] Aviso "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!" aparece e volta para RegistrosBolsa.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 1 operação, a venda de 60 a R$ 12,00; Em estoque é -60, custo total é R$ -720,00 e custo médio é R$ 12,00 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 1
    assert float(estado["estoque"]) == -60
    operacoes = crud.operacoes_bruto(window)
    assert len(operacoes) == 1
    assert operacoes[0]["Tipo"] == "Venda"
    assert operacoes[0]["Estoque"] == -60
    assert round(operacoes[0]["CustoTotal"], 4) == -720.00
    assert round(operacoes[0]["CustoMedio"], 4) == 12.00
    logger.info('[OK] Tabela tem 1 operação, a venda de 60 a R$ 12,00; Em estoque é -60, custo total é R$ -720,00 e custo médio é R$ 12,00.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_venda_maior_que_estoque(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '5.00', '0.03%')
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert popups == []
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00")
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo VENDA </ACTION>
    # <RESULT> Tipo Venda fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Venda"), "Button_Venda"
    crud.clicar(window, qtbot, "Button_Venda", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Venda"
    logger.info('[OK] Tipo Venda fica selecionado.')
    # <ACTION> Preencher Quantidade com 150, Preço com 12.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 150, preço 12.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "150", "12.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('150', '12.00', '5.00', '0.03%')
    logger.info('[OK] Campos mostram quantidade 150, preço 12.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Aviso "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!" aparece ao voltar para RegistrosBolsa </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    assert ("about", "Aviso", "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!") in popups
    logger.info('[OK] Aviso "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!" aparece ao voltar para RegistrosBolsa.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 2 operações; a venda de 150 a R$ 12,00 registra resultado de R$ 286,51, Em estoque é -50 e custo total é R$ -502,65 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 2
    assert float(estado["estoque"]) == -50
    operacoes = crud.operacoes_bruto(window)
    assert round(operacoes[-1]["Resultado"], 4) == 286.51
    assert operacoes[-1]["Estoque"] == -50
    assert round(operacoes[-1]["CustoTotal"], 4) == -502.65
    logger.info('[OK] Tabela tem 2 operações; a venda de 150 a R$ 12,00 registra resultado de R$ 286,51, Em estoque é -50 e custo total é R$ -502,65.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_compra_data_futura(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Definir a data futura 2099/1/1 e a hora 10:00:00, que o calendário não deixa selecionar </ACTION>
    # <RESULT> Botão de calendário mostra 2099/1/1 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.definir_data_futura(window, 2099, 1, 1, 10, 0)
    assert data_hora == ("2099/1/1", "10:00:00")
    logger.info('[OK] Botão de calendário mostra 2099/1/1 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Compra"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ("100", "10.00", "0", "0")
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Continua em InformarNovaOperacaoBolsa e o rótulo de erro mostra "Data inválida." </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    assert crud.texto_rotulo(window, "Label_Erro1") == "Data inválida."
    logger.info('[OK] Continua em InformarNovaOperacaoBolsa e o rótulo de erro mostra "Data inválida.".')
    # <ACTION> Clicar em voltar em InformarNovaOperacaoBolsa </ACTION>
    # <RESULT> Página RegistrosBolsa abre com a tabela vazia e Em estoque igual a 0 </RESULT>
    crud.voltar(window, qtbot, harness.for_visual_check)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com a tabela vazia e Em estoque igual a 0.')



@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_sequencia_especifica_2(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: registrar a sequência específica 2 pedida em
    revisão (corretagem de R$ 2,49 e Taxa B3 de 0,03% em todas
    as operações, Taxa B3 arredondada para cima no centavo) e
    O resultado trunca no centavo: na venda de 2020/9/28,
    4 x (27,95 - 257,09/18) - 2,53 = 52,1388..., registrado
    como R$ 52,13.
    conferir estoque, Taxa B3, custo da operação, custo total,
    custo médio e resultado de cada operação:
    - 2020/4/27 compra de 18 a R$ 14,14, corretagem de 2,49: estoque 18, Taxa B3 R$ 0,08, custo da operação R$ 2,57, custo total R$ 257,09, custo médio R$ 14,28, resultado não aplicável.
    - 2020/4/28 venda de 4 a R$ 14,70, corretagem de 2,49: estoque 14, Taxa B3 R$ 0,02, custo da operação R$ 2,51, custo total R$ 199,96, custo médio R$ 14,28, resultado R$ -0,84.
    - 2020/4/28 venda de 4 a R$ 14,71, corretagem de 2,49: estoque 10, Taxa B3 R$ 0,02, custo da operação R$ 2,51, custo total R$ 142,83, custo médio R$ 14,28, resultado R$ -0,80.
    - 2020/5/5 venda de 6 a R$ 15,66, corretagem de 2,49: estoque 4, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 57,13, custo médio R$ 14,28, resultado R$ 5,74.
    - 2020/9/28 venda de 4 a R$ 27,95, corretagem de 2,49: estoque 0, Taxa B3 R$ 0,04, custo da operação R$ 2,53, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 52,13.
    - 2021/2/8 compra de 2 a R$ 43,96, corretagem de 2,49: estoque 2, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 90,44, custo médio R$ 45,22, resultado não aplicável.
    - 2021/3/12 venda de 2 a R$ 40,45, corretagem de 2,49: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -12,06.
    - 2021/4/12 compra de 5 a R$ 100,00, corretagem de 2,49: estoque 5, Taxa B3 R$ 0,15, custo da operação R$ 2,64, custo total R$ 502,64, custo médio R$ 100,53, resultado não aplicável.
    - 2021/4/13 venda de 5 a R$ 200,00, corretagem de 2,49: estoque 0, Taxa B3 R$ 0,30, custo da operação R$ 2,79, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 494,57.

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
      - Operações são adicionadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.
    Main test steps:
    1. Adicionar compra de 18 a R$ 14,14 em 2020/4/27: estoque 18, custo total R$ 257,09.
    2. Adicionar venda de 4 a R$ 14,70 em 2020/4/28: estoque 14, custo total R$ 199,96.
    3. Adicionar venda de 4 a R$ 14,71 em 2020/4/28: estoque 10, custo total R$ 142,83.
    4. Adicionar venda de 6 a R$ 15,66 em 2020/5/5: estoque 4, custo total R$ 57,13.
    5. Adicionar venda de 4 a R$ 27,95 em 2020/9/28: estoque 0, custo total R$ 0,00.
    6. Adicionar compra de 2 a R$ 43,96 em 2021/2/8: estoque 2, custo total R$ 90,44.
    7. Adicionar venda de 2 a R$ 40,45 em 2021/3/12: estoque 0, custo total R$ 0,00.
    8. Adicionar compra de 5 a R$ 100,00 em 2021/4/12: estoque 5, custo total R$ 502,64.
    9. Adicionar venda de 5 a R$ 200,00 em 2021/4/13: estoque 0, custo total R$ 0,00.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Adicionar compra de 18 a R$ 14,14 em 2020/4/27, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 1 registrada sem aviso de erro: estoque 18, Taxa B3 R$ 0,08, custo da operação R$ 2,57, custo total R$ 257,09, custo médio R$ 14,28, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 4, 27, 10, "Compra", 18, "14.14")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 1
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Compra"
    assert operacao["Qqt"] == 18
    assert round(operacao["Preco"], 2) == 14.14
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 18
    assert round(operacao["TaxaB3"], 2) == 0.08
    assert round(operacao["CustoDaOperacao"], 2) == 2.57
    assert round(operacao["CustoTotal"], 2) == 257.09
    assert round(operacao["CustoMedio"], 2) == 14.28
    assert operacao["Resultado"] == "NULL"
    logger.info('[OK] Operação 1 registrada sem aviso de erro: estoque 18, Taxa B3 R$ 0,08, custo da operação R$ 2,57, custo total R$ 257,09, custo médio R$ 14,28, resultado não aplicável.')
    # <ACTION> Adicionar venda de 4 a R$ 14,70 em 2020/4/28, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 2 registrada sem aviso de erro: estoque 14, Taxa B3 R$ 0,02, custo da operação R$ 2,51, custo total R$ 199,96, custo médio R$ 14,28, resultado R$ -0,84 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 4, 28, 10, "Venda", 4, "14.70")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 2
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 4
    assert round(operacao["Preco"], 2) == 14.70
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 14
    assert round(operacao["TaxaB3"], 2) == 0.02
    assert round(operacao["CustoDaOperacao"], 2) == 2.51
    assert round(operacao["CustoTotal"], 2) == 199.96
    assert round(operacao["CustoMedio"], 2) == 14.28
    assert round(operacao["Resultado"], 2) == -0.84
    logger.info('[OK] Operação 2 registrada sem aviso de erro: estoque 14, Taxa B3 R$ 0,02, custo da operação R$ 2,51, custo total R$ 199,96, custo médio R$ 14,28, resultado R$ -0,84.')
    # <ACTION> Adicionar venda de 4 a R$ 14,71 em 2020/4/28, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 3 registrada sem aviso de erro: estoque 10, Taxa B3 R$ 0,02, custo da operação R$ 2,51, custo total R$ 142,83, custo médio R$ 14,28, resultado R$ -0,80 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 4, 28, 11, "Venda", 4, "14.71")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 3
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 4
    assert round(operacao["Preco"], 2) == 14.71
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 10
    assert round(operacao["TaxaB3"], 2) == 0.02
    assert round(operacao["CustoDaOperacao"], 2) == 2.51
    assert round(operacao["CustoTotal"], 2) == 142.83
    assert round(operacao["CustoMedio"], 2) == 14.28
    assert round(operacao["Resultado"], 2) == -0.80
    logger.info('[OK] Operação 3 registrada sem aviso de erro: estoque 10, Taxa B3 R$ 0,02, custo da operação R$ 2,51, custo total R$ 142,83, custo médio R$ 14,28, resultado R$ -0,80.')
    # <ACTION> Adicionar venda de 6 a R$ 15,66 em 2020/5/5, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 4 registrada sem aviso de erro: estoque 4, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 57,13, custo médio R$ 14,28, resultado R$ 5,74 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 5, 5, 10, "Venda", 6, "15.66")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 4
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 6
    assert round(operacao["Preco"], 2) == 15.66
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 4
    assert round(operacao["TaxaB3"], 2) == 0.03
    assert round(operacao["CustoDaOperacao"], 2) == 2.52
    assert round(operacao["CustoTotal"], 2) == 57.13
    assert round(operacao["CustoMedio"], 2) == 14.28
    assert round(operacao["Resultado"], 2) == 5.74
    logger.info('[OK] Operação 4 registrada sem aviso de erro: estoque 4, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 57,13, custo médio R$ 14,28, resultado R$ 5,74.')
    # <ACTION> Adicionar venda de 4 a R$ 27,95 em 2020/9/28, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 5 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,04, custo da operação R$ 2,53, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 52,13 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 9, 28, 10, "Venda", 4, "27.95")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 5
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 4
    assert round(operacao["Preco"], 2) == 27.95
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 0
    assert round(operacao["TaxaB3"], 2) == 0.04
    assert round(operacao["CustoDaOperacao"], 2) == 2.53
    assert round(operacao["CustoTotal"], 2) == 0.00
    assert round(operacao["CustoMedio"], 2) == 0.00
    assert round(operacao["Resultado"], 2) == 52.13
    logger.info('[OK] Operação 5 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,04, custo da operação R$ 2,53, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 52,13.')
    # <ACTION> Adicionar compra de 2 a R$ 43,96 em 2021/2/8, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 6 registrada sem aviso de erro: estoque 2, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 90,44, custo médio R$ 45,22, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 2, 8, 10, "Compra", 2, "43.96")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 6
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Compra"
    assert operacao["Qqt"] == 2
    assert round(operacao["Preco"], 2) == 43.96
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 2
    assert round(operacao["TaxaB3"], 2) == 0.03
    assert round(operacao["CustoDaOperacao"], 2) == 2.52
    assert round(operacao["CustoTotal"], 2) == 90.44
    assert round(operacao["CustoMedio"], 2) == 45.22
    assert operacao["Resultado"] == "NULL"
    logger.info('[OK] Operação 6 registrada sem aviso de erro: estoque 2, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 90,44, custo médio R$ 45,22, resultado não aplicável.')
    # <ACTION> Adicionar venda de 2 a R$ 40,45 em 2021/3/12, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 7 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -12,06 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 3, 12, 10, "Venda", 2, "40.45")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 7
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 2
    assert round(operacao["Preco"], 2) == 40.45
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 0
    assert round(operacao["TaxaB3"], 2) == 0.03
    assert round(operacao["CustoDaOperacao"], 2) == 2.52
    assert round(operacao["CustoTotal"], 2) == 0.00
    assert round(operacao["CustoMedio"], 2) == 0.00
    assert round(operacao["Resultado"], 2) == -12.06
    logger.info('[OK] Operação 7 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -12,06.')
    # <ACTION> Adicionar compra de 5 a R$ 100,00 em 2021/4/12, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 8 registrada sem aviso de erro: estoque 5, Taxa B3 R$ 0,15, custo da operação R$ 2,64, custo total R$ 502,64, custo médio R$ 100,53, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 4, 12, 10, "Compra", 5, "100.00")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 8
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Compra"
    assert operacao["Qqt"] == 5
    assert round(operacao["Preco"], 2) == 100.00
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 5
    assert round(operacao["TaxaB3"], 2) == 0.15
    assert round(operacao["CustoDaOperacao"], 2) == 2.64
    assert round(operacao["CustoTotal"], 2) == 502.64
    assert round(operacao["CustoMedio"], 2) == 100.53
    assert operacao["Resultado"] == "NULL"
    logger.info('[OK] Operação 8 registrada sem aviso de erro: estoque 5, Taxa B3 R$ 0,15, custo da operação R$ 2,64, custo total R$ 502,64, custo médio R$ 100,53, resultado não aplicável.')
    # <ACTION> Adicionar venda de 5 a R$ 200,00 em 2021/4/13, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 9 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,30, custo da operação R$ 2,79, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 494,57 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 4, 13, 10, "Venda", 5, "200.00")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 9
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 5
    assert round(operacao["Preco"], 2) == 200.00
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 0
    assert round(operacao["TaxaB3"], 2) == 0.30
    assert round(operacao["CustoDaOperacao"], 2) == 2.79
    assert round(operacao["CustoTotal"], 2) == 0.00
    assert round(operacao["CustoMedio"], 2) == 0.00
    assert round(operacao["Resultado"], 2) == 494.57
    logger.info('[OK] Operação 9 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,30, custo da operação R$ 2,79, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 494,57.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_sequencia_especifica_1(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: registrar a sequência específica 1 pedida em
    revisão (corretagem de R$ 2,49 e Taxa B3 de 0,03% em todas
    as operações, Taxa B3 arredondada para cima no centavo) e
    conferir estoque, Taxa B3, custo da operação, custo total,
    custo médio e resultado de cada operação:
    - 2020/4/27 compra de 20 a R$ 16,45, corretagem de 2,49: estoque 20, Taxa B3 R$ 0,10, custo da operação R$ 2,59, custo total R$ 331,59, custo médio R$ 16,58, resultado não aplicável.
    - 2020/4/28 compra de 5 a R$ 16,99, corretagem de 2,49: estoque 25, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 419,06, custo médio R$ 16,76, resultado não aplicável.
    - 2021/1/26 venda de 25 a R$ 27,25, corretagem de 2,49: estoque 0, Taxa B3 R$ 0,21, custo da operação R$ 2,70, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 259,49.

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
      - Operações são adicionadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.
    Main test steps:
    1. Adicionar compra de 20 a R$ 16,45 em 2020/4/27: estoque 20, custo total R$ 331,59.
    2. Adicionar compra de 5 a R$ 16,99 em 2020/4/28: estoque 25, custo total R$ 419,06.
    3. Adicionar venda de 25 a R$ 27,25 em 2021/1/26: estoque 0, custo total R$ 0,00.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Adicionar compra de 20 a R$ 16,45 em 2020/4/27, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 1 registrada sem aviso de erro: estoque 20, Taxa B3 R$ 0,10, custo da operação R$ 2,59, custo total R$ 331,59, custo médio R$ 16,58, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 4, 27, 10, "Compra", 20, "16.45")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 1
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Compra"
    assert operacao["Qqt"] == 20
    assert round(operacao["Preco"], 2) == 16.45
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 20
    assert round(operacao["TaxaB3"], 2) == 0.10
    assert round(operacao["CustoDaOperacao"], 2) == 2.59
    assert round(operacao["CustoTotal"], 2) == 331.59
    assert round(operacao["CustoMedio"], 2) == 16.58
    assert operacao["Resultado"] == "NULL"
    logger.info('[OK] Operação 1 registrada sem aviso de erro: estoque 20, Taxa B3 R$ 0,10, custo da operação R$ 2,59, custo total R$ 331,59, custo médio R$ 16,58, resultado não aplicável.')
    # <ACTION> Adicionar compra de 5 a R$ 16,99 em 2020/4/28, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 2 registrada sem aviso de erro: estoque 25, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 419,06, custo médio R$ 16,76, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 4, 28, 10, "Compra", 5, "16.99")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 2
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Compra"
    assert operacao["Qqt"] == 5
    assert round(operacao["Preco"], 2) == 16.99
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 25
    assert round(operacao["TaxaB3"], 2) == 0.03
    assert round(operacao["CustoDaOperacao"], 2) == 2.52
    assert round(operacao["CustoTotal"], 2) == 419.06
    assert round(operacao["CustoMedio"], 2) == 16.76
    assert operacao["Resultado"] == "NULL"
    logger.info('[OK] Operação 2 registrada sem aviso de erro: estoque 25, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 419,06, custo médio R$ 16,76, resultado não aplicável.')
    # <ACTION> Adicionar venda de 25 a R$ 27,25 em 2021/1/26, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 3 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,21, custo da operação R$ 2,70, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 259,49 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 1, 26, 10, "Venda", 25, "27.25")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 3
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 25
    assert round(operacao["Preco"], 2) == 27.25
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 0
    assert round(operacao["TaxaB3"], 2) == 0.21
    assert round(operacao["CustoDaOperacao"], 2) == 2.70
    assert round(operacao["CustoTotal"], 2) == 0.00
    assert round(operacao["CustoMedio"], 2) == 0.00
    assert round(operacao["Resultado"], 2) == 259.49
    logger.info('[OK] Operação 3 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,21, custo da operação R$ 2,70, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 259,49.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_sequencia_especifica_3(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: registrar a sequência específica 3 pedida em
    revisão (corretagem de R$ 2,49 e Taxa B3 de 0,03% em todas
    as operações, Taxa B3 arredondada para cima no centavo) e
    conferir estoque, Taxa B3, custo da operação, custo total,
    custo médio e resultado de cada operação:
    - 2021/2/8 compra de 4 a R$ 51,53, corretagem de 2,49: estoque 4, Taxa B3 R$ 0,07, custo da operação R$ 2,56, custo total R$ 208,68, custo médio R$ 52,17, resultado não aplicável.
    - 2021/2/23 venda de 2 a R$ 55,00, corretagem de 2,49: estoque 2, Taxa B3 R$ 0,04, custo da operação R$ 2,53, custo total R$ 104,34, custo médio R$ 52,17, resultado R$ 3,13.
    - 2021/3/15 venda de 2 a R$ 48,31, corretagem de 2,49: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -10,24.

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
      - Operações são adicionadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.
    Main test steps:
    1. Adicionar compra de 4 a R$ 51,53 em 2021/2/8: estoque 4, custo total R$ 208,68.
    2. Adicionar venda de 2 a R$ 55,00 em 2021/2/23: estoque 2, custo total R$ 104,34.
    3. Adicionar venda de 2 a R$ 48,31 em 2021/3/15: estoque 0, custo total R$ 0,00.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Adicionar compra de 4 a R$ 51,53 em 2021/2/8, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 1 registrada sem aviso de erro: estoque 4, Taxa B3 R$ 0,07, custo da operação R$ 2,56, custo total R$ 208,68, custo médio R$ 52,17, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 2, 8, 10, "Compra", 4, "51.53")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 1
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Compra"
    assert operacao["Qqt"] == 4
    assert round(operacao["Preco"], 2) == 51.53
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 4
    assert round(operacao["TaxaB3"], 2) == 0.07
    assert round(operacao["CustoDaOperacao"], 2) == 2.56
    assert round(operacao["CustoTotal"], 2) == 208.68
    assert round(operacao["CustoMedio"], 2) == 52.17
    assert operacao["Resultado"] == "NULL"
    logger.info('[OK] Operação 1 registrada sem aviso de erro: estoque 4, Taxa B3 R$ 0,07, custo da operação R$ 2,56, custo total R$ 208,68, custo médio R$ 52,17, resultado não aplicável.')
    # <ACTION> Adicionar venda de 2 a R$ 55,00 em 2021/2/23, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 2 registrada sem aviso de erro: estoque 2, Taxa B3 R$ 0,04, custo da operação R$ 2,53, custo total R$ 104,34, custo médio R$ 52,17, resultado R$ 3,13 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 2, 23, 10, "Venda", 2, "55.00")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 2
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 2
    assert round(operacao["Preco"], 2) == 55.00
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 2
    assert round(operacao["TaxaB3"], 2) == 0.04
    assert round(operacao["CustoDaOperacao"], 2) == 2.53
    assert round(operacao["CustoTotal"], 2) == 104.34
    assert round(operacao["CustoMedio"], 2) == 52.17
    assert round(operacao["Resultado"], 2) == 3.13
    logger.info('[OK] Operação 2 registrada sem aviso de erro: estoque 2, Taxa B3 R$ 0,04, custo da operação R$ 2,53, custo total R$ 104,34, custo médio R$ 52,17, resultado R$ 3,13.')
    # <ACTION> Adicionar venda de 2 a R$ 48,31 em 2021/3/15, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 3 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -10,24 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 3, 15, 10, "Venda", 2, "48.31")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 3
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 2
    assert round(operacao["Preco"], 2) == 48.31
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 0
    assert round(operacao["TaxaB3"], 2) == 0.03
    assert round(operacao["CustoDaOperacao"], 2) == 2.52
    assert round(operacao["CustoTotal"], 2) == 0.00
    assert round(operacao["CustoMedio"], 2) == 0.00
    assert round(operacao["Resultado"], 2) == -10.24
    logger.info('[OK] Operação 3 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -10,24.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_sequencia_especifica_4(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: registrar a sequência específica 4 pedida em
    revisão, compra e venda no mesmo dia (day trade), com
    corretagem de R$ 2,49 e Taxa B3 de 0,03% em todas as
    operações, Taxa B3 arredondada para cima no centavo, e
    conferir estoque, Taxa B3, custo da operação, custo total,
    custo médio e resultado de cada operação:
    - 2021/2/8 compra de 1 a R$ 28,34, corretagem de 2,49: estoque 1, Taxa B3 R$ 0,01, custo da operação R$ 2,50, custo total R$ 30,84, custo médio R$ 30,84, resultado não aplicável.
    - 2021/2/8 venda de 1 a R$ 28,07, corretagem de 2,49: estoque 0, Taxa B3 R$ 0,01, custo da operação R$ 2,50, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -5,27.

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
      - Operações são adicionadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.
    Main test steps:
    1. Adicionar compra de 1 a R$ 28,34 em 2021/2/8: estoque 1, custo total R$ 30,84.
    2. Adicionar venda de 1 a R$ 28,07 em 2021/2/8: estoque 0, custo total R$ 0,00.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Adicionar compra de 1 a R$ 28,34 em 2021/2/8, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 1 registrada sem aviso de erro: estoque 1, Taxa B3 R$ 0,01, custo da operação R$ 2,50, custo total R$ 30,84, custo médio R$ 30,84, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 2, 8, 10, "Compra", 1, "28.34")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 1
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Compra"
    assert operacao["Qqt"] == 1
    assert round(operacao["Preco"], 2) == 28.34
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 1
    assert round(operacao["TaxaB3"], 2) == 0.01
    assert round(operacao["CustoDaOperacao"], 2) == 2.50
    assert round(operacao["CustoTotal"], 2) == 30.84
    assert round(operacao["CustoMedio"], 2) == 30.84
    assert operacao["Resultado"] == "NULL"
    logger.info('[OK] Operação 1 registrada sem aviso de erro: estoque 1, Taxa B3 R$ 0,01, custo da operação R$ 2,50, custo total R$ 30,84, custo médio R$ 30,84, resultado não aplicável.')
    # <ACTION> Adicionar venda de 1 a R$ 28,07 em 2021/2/8, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 2 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,01, custo da operação R$ 2,50, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -5,27 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 2, 8, 11, "Venda", 1, "28.07")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 2
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 1
    assert round(operacao["Preco"], 2) == 28.07
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 0
    assert round(operacao["TaxaB3"], 2) == 0.01
    assert round(operacao["CustoDaOperacao"], 2) == 2.50
    assert round(operacao["CustoTotal"], 2) == 0.00
    assert round(operacao["CustoMedio"], 2) == 0.00
    assert round(operacao["Resultado"], 2) == -5.27
    logger.info('[OK] Operação 2 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,01, custo da operação R$ 2,50, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -5,27.')
