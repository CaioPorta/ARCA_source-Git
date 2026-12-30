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
    assert estado["pagina"] == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {estado['pagina']!r}"
    assert estado["ativo"] == "PETR4", f"Ativo selecionado: esperado 'PETR4', observado {estado['ativo']!r}"
    assert float(estado["estoque"]) == 0, f"Em estoque: esperado 0, observado {float(estado['estoque'])!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")], f"Linhas da tabela de Registros: esperado [('00-00-0000 00:00:00', 'VAZIO', '0', '0', '0', '0', '0', ' ')], observado {estado['linhas']!r}"
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {formulario['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '5.00', '0.03%'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('100', '10.00', '5.00', '0.03%'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 1 operação de compra de 100 a R$ 10,00 com Taxa B3 de R$ 0,30; Em estoque é 100, custo total R$ 1.005,30 e custo médio R$ 10,053 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 1, f"Quantidade de linhas da tabela de Registros: esperado 1, observado {len(estado['linhas'])!r}"
    assert estado["linhas"][0][1:7] == ("Compra", "100", "10.00", "5.00", "0.03", "0.30"), f"Linha da operação na tabela de Registros (tipo, quantidade, preço, corretagem, Taxa B3 %, Taxa B3 R$): esperado ('Compra', '100', '10.00', '5.00', '0.03', '0.30'), observado {estado['linhas'][0][1:7]!r}"
    assert float(estado["estoque"]) == 100, f"Em estoque: esperado 100, observado {float(estado['estoque'])!r}"
    operacoes = crud.operacoes_bruto(window)
    assert len(operacoes) == 1, f"Quantidade de operações registradas (tabela Bruto): esperado 1, observado {len(operacoes)!r}"
    assert operacoes[0]["TaxaB3"] == 0.30, f"Taxa B3 da operação (operação de índice 0): esperado 0.30, observado {operacoes[0]['TaxaB3']!r}"
    assert operacoes[0]["Estoque"] == 100, f"Estoque da operação (operação de índice 0): esperado 100, observado {operacoes[0]['Estoque']!r}"
    assert round(operacoes[0]["CustoTotal"], 4) == 1005.30, f"Custo total da operação (operação de índice 0): esperado 1005.30, observado {round(operacoes[0]['CustoTotal'], 4)!r}"
    assert round(operacoes[0]["CustoMedio"], 4) == 10.053, f"Custo médio da operação (operação de índice 0): esperado 10.053, observado {round(operacoes[0]['CustoMedio'], 4)!r}"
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
    assert estado["pagina"] == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {estado['pagina']!r}"
    assert estado["ativo"] == "PETR4", f"Ativo selecionado: esperado 'PETR4', observado {estado['ativo']!r}"
    assert float(estado["estoque"]) == 0, f"Em estoque: esperado 0, observado {float(estado['estoque'])!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")], f"Linhas da tabela de Registros: esperado [('00-00-0000 00:00:00', 'VAZIO', '0', '0', '0', '0', '0', ' ')], observado {estado['linhas']!r}"
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {formulario['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '5.00', '0.03%'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('100', '10.00', '5.00', '0.03%'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo VENDA </ACTION>
    # <RESULT> Tipo Venda fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Venda"), "Button_Venda"
    crud.clicar(window, qtbot, "Button_Venda", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Venda", f"Tipo da operação: esperado 'Venda', observado {formulario['tipo']!r}"
    logger.info('[OK] Tipo Venda fica selecionado.')
    # <ACTION> Preencher Quantidade com 40, Preço com 12.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 40, preço 12.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "40", "12.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('40', '12.00', '5.00', '0.03%'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('40', '12.00', '5.00', '0.03%'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 40, preço 12.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 2 operações; a venda de 40 a R$ 12,00 registra resultado de R$ 72,73, Em estoque é 60 e custo total é R$ 603,18 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 2, f"Quantidade de linhas da tabela de Registros: esperado 2, observado {len(estado['linhas'])!r}"
    assert float(estado["estoque"]) == 60, f"Em estoque: esperado 60, observado {float(estado['estoque'])!r}"
    operacoes = crud.operacoes_bruto(window)
    assert operacoes[-1]["Tipo"] == "Venda", f"Tipo da operação (última operação): esperado 'Venda', observado {operacoes[-1]['Tipo']!r}"
    assert round(operacoes[-1]["Resultado"], 4) == 72.73, f"Resultado da operação (última operação): esperado 72.73, observado {round(operacoes[-1]['Resultado'], 4)!r}"
    assert operacoes[-1]["Estoque"] == 60, f"Estoque da operação (última operação): esperado 60, observado {operacoes[-1]['Estoque']!r}"
    assert round(operacoes[-1]["CustoTotal"], 4) == 603.18, f"Custo total da operação (última operação): esperado 603.18, observado {round(operacoes[-1]['CustoTotal'], 4)!r}"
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
    assert estado["pagina"] == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {estado['pagina']!r}"
    assert estado["ativo"] == "PETR4", f"Ativo selecionado: esperado 'PETR4', observado {estado['ativo']!r}"
    assert float(estado["estoque"]) == 0, f"Em estoque: esperado 0, observado {float(estado['estoque'])!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")], f"Linhas da tabela de Registros: esperado [('00-00-0000 00:00:00', 'VAZIO', '0', '0', '0', '0', '0', ' ')], observado {estado['linhas']!r}"
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {formulario['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '5.00', '0.03%'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('100', '10.00', '5.00', '0.03%'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo VENDA e depois em Desdobramento </ACTION>
    # <RESULT> Tipo Venda fica selecionado e a observação começa com "Desdobramento;" </RESULT>
    assert nav.is_clickable(window, "Button_Venda"), "Button_Venda"
    crud.clicar(window, qtbot, "Button_Venda", harness.for_visual_check)
    assert nav.is_clickable(window, "Button_Desdobramento"), "Button_Desdobramento"
    crud.clicar(window, qtbot, "Button_Desdobramento", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Venda", f"Tipo da operação: esperado 'Venda', observado {formulario['tipo']!r}"
    assert formulario["obs"].startswith("Desdobramento;"), f"Observação do formulário: esperado começar com 'Desdobramento;', observado {formulario['obs']!r}"
    logger.info('[OK] Tipo Venda fica selecionado e a observação começa com "Desdobramento;".')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.053, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.053, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.053", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.053', '0', '0'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('100', '10.053', '0', '0'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 100, preço 10.053, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:01:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:01:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 1)
    assert data_hora == ("2026/1/6", "10:01:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:01:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:01:00.')
    # <ACTION> Clicar no tipo COMPRA e depois em Desdobramento </ACTION>
    # <RESULT> Tipo Compra fica selecionado e a observação começa com "Desdobramento;" </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    assert nav.is_clickable(window, "Button_Desdobramento"), "Button_Desdobramento"
    crud.clicar(window, qtbot, "Button_Desdobramento", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {formulario['tipo']!r}"
    assert formulario["obs"].startswith("Desdobramento;"), f"Observação do formulário: esperado começar com 'Desdobramento;', observado {formulario['obs']!r}"
    logger.info('[OK] Tipo Compra fica selecionado e a observação começa com "Desdobramento;".')
    # <ACTION> Preencher Quantidade com 200, Preço com 5.0265, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 200, preço 5.0265, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "200", "5.0265", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('200', '5.0265', '0', '0'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('200', '5.0265', '0', '0'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 200, preço 5.0265, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 3 operações; Em estoque é 200, custo total é R$ 1.005,30 e custo médio é R$ 5,0265 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 3, f"Quantidade de linhas da tabela de Registros: esperado 3, observado {len(estado['linhas'])!r}"
    assert float(estado["estoque"]) == 200, f"Em estoque: esperado 200, observado {float(estado['estoque'])!r}"
    operacoes = crud.operacoes_bruto(window)
    assert operacoes[-1]["Estoque"] == 200, f"Estoque da operação (última operação): esperado 200, observado {operacoes[-1]['Estoque']!r}"
    assert round(operacoes[-1]["CustoTotal"], 4) == 1005.30, f"Custo total da operação (última operação): esperado 1005.30, observado {round(operacoes[-1]['CustoTotal'], 4)!r}"
    assert round(operacoes[-1]["CustoMedio"], 4) == 5.0265, f"Custo médio da operação (última operação): esperado 5.0265, observado {round(operacoes[-1]['CustoMedio'], 4)!r}"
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
    assert estado["pagina"] == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {estado['pagina']!r}"
    assert estado["ativo"] == "PETR4", f"Ativo selecionado: esperado 'PETR4', observado {estado['ativo']!r}"
    assert float(estado["estoque"]) == 0, f"Em estoque: esperado 0, observado {float(estado['estoque'])!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")], f"Linhas da tabela de Registros: esperado [('00-00-0000 00:00:00', 'VAZIO', '0', '0', '0', '0', '0', ' ')], observado {estado['linhas']!r}"
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {formulario['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '5.00', '0.03%'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('100', '10.00', '5.00', '0.03%'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo VENDA e depois em Grupamento </ACTION>
    # <RESULT> Tipo Venda fica selecionado e a observação começa com "Grupamento;" </RESULT>
    assert nav.is_clickable(window, "Button_Venda"), "Button_Venda"
    crud.clicar(window, qtbot, "Button_Venda", harness.for_visual_check)
    assert nav.is_clickable(window, "Button_Grupamento"), "Button_Grupamento"
    crud.clicar(window, qtbot, "Button_Grupamento", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Venda", f"Tipo da operação: esperado 'Venda', observado {formulario['tipo']!r}"
    assert formulario["obs"].startswith("Grupamento;"), f"Observação do formulário: esperado começar com 'Grupamento;', observado {formulario['obs']!r}"
    logger.info('[OK] Tipo Venda fica selecionado e a observação começa com "Grupamento;".')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.053, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.053, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.053", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.053', '0', '0'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('100', '10.053', '0', '0'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 100, preço 10.053, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:01:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:01:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 1)
    assert data_hora == ("2026/1/6", "10:01:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:01:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:01:00.')
    # <ACTION> Clicar no tipo COMPRA e depois em Grupamento </ACTION>
    # <RESULT> Tipo Compra fica selecionado e a observação começa com "Grupamento;" </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    assert nav.is_clickable(window, "Button_Grupamento"), "Button_Grupamento"
    crud.clicar(window, qtbot, "Button_Grupamento", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {formulario['tipo']!r}"
    assert formulario["obs"].startswith("Grupamento;"), f"Observação do formulário: esperado começar com 'Grupamento;', observado {formulario['obs']!r}"
    logger.info('[OK] Tipo Compra fica selecionado e a observação começa com "Grupamento;".')
    # <ACTION> Preencher Quantidade com 20, Preço com 50.265, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 20, preço 50.265, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "20", "50.265", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('20', '50.265', '0', '0'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('20', '50.265', '0', '0'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 20, preço 50.265, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 3 operações; Em estoque é 20, custo total é R$ 1.005,30 e custo médio é R$ 50,265 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 3, f"Quantidade de linhas da tabela de Registros: esperado 3, observado {len(estado['linhas'])!r}"
    assert float(estado["estoque"]) == 20, f"Em estoque: esperado 20, observado {float(estado['estoque'])!r}"
    operacoes = crud.operacoes_bruto(window)
    assert operacoes[-1]["Estoque"] == 20, f"Estoque da operação (última operação): esperado 20, observado {operacoes[-1]['Estoque']!r}"
    assert round(operacoes[-1]["CustoTotal"], 4) == 1005.30, f"Custo total da operação (última operação): esperado 1005.30, observado {round(operacoes[-1]['CustoTotal'], 4)!r}"
    assert round(operacoes[-1]["CustoMedio"], 4) == 50.265, f"Custo médio da operação (última operação): esperado 50.265, observado {round(operacoes[-1]['CustoMedio'], 4)!r}"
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
    assert estado["pagina"] == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {estado['pagina']!r}"
    assert estado["ativo"] == "PETR4", f"Ativo selecionado: esperado 'PETR4', observado {estado['ativo']!r}"
    assert float(estado["estoque"]) == 0, f"Em estoque: esperado 0, observado {float(estado['estoque'])!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")], f"Linhas da tabela de Registros: esperado [('00-00-0000 00:00:00', 'VAZIO', '0', '0', '0', '0', '0', ' ')], observado {estado['linhas']!r}"
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {formulario['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '5.00', '0.03%'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('100', '10.00', '5.00', '0.03%'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA e depois em Bonificação </ACTION>
    # <RESULT> Tipo Compra fica selecionado e a observação começa com "Bonificação;" </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    assert nav.is_clickable(window, "Button_Bonificacao"), "Button_Bonificacao"
    crud.clicar(window, qtbot, "Button_Bonificacao", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {formulario['tipo']!r}"
    assert formulario["obs"].startswith("Bonificação;"), f"Observação do formulário: esperado começar com 'Bonificação;', observado {formulario['obs']!r}"
    logger.info('[OK] Tipo Compra fica selecionado e a observação começa com "Bonificação;".')
    # <ACTION> Preencher Quantidade com 10, Preço com 0, Corretagem com 0 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 10, preço 0, corretagem 0 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "10", "0", "0", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('10', '0', '0', '0.03%'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('10', '0', '0', '0.03%'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 10, preço 0, corretagem 0 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 2 operações; a bonificação de 10 a R$ 0,00 registra Em estoque igual a 110, custo total de R$ 1.005,30 e custo médio de aproximadamente R$ 9,1391 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 2, f"Quantidade de linhas da tabela de Registros: esperado 2, observado {len(estado['linhas'])!r}"
    assert float(estado["estoque"]) == 110, f"Em estoque: esperado 110, observado {float(estado['estoque'])!r}"
    operacoes = crud.operacoes_bruto(window)
    assert operacoes[-1]["Obs"].startswith("Bonificação;"), f"Observação da operação (última operação): esperado começar com 'Bonificação;', observado {operacoes[-1]['Obs']!r}"
    assert operacoes[-1]["Estoque"] == 110, f"Estoque da operação (última operação): esperado 110, observado {operacoes[-1]['Estoque']!r}"
    assert round(operacoes[-1]["CustoTotal"], 4) == 1005.30, f"Custo total da operação (última operação): esperado 1005.30, observado {round(operacoes[-1]['CustoTotal'], 4)!r}"
    assert round(operacoes[-1]["CustoMedio"], 4) == 9.1391, f"Custo médio da operação (última operação): esperado 9.1391, observado {round(operacoes[-1]['CustoMedio'], 4)!r}"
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
    assert estado["pagina"] == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {estado['pagina']!r}"
    assert estado["ativo"] == "PETR4", f"Ativo selecionado: esperado 'PETR4', observado {estado['ativo']!r}"
    assert float(estado["estoque"]) == 0, f"Em estoque: esperado 0, observado {float(estado['estoque'])!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")], f"Linhas da tabela de Registros: esperado [('00-00-0000 00:00:00', 'VAZIO', '0', '0', '0', '0', '0', ' ')], observado {estado['linhas']!r}"
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {formulario['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '5.00', '0.03%'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('100', '10.00', '5.00', '0.03%'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Selecionar a linha da compra de 100 na tabela de operações </ACTION>
    # <RESULT> Linha da compra fica selecionada e Alterar operação e Deletar operação estão clicáveis </RESULT>
    selecionadas = crud.selecionar_linha(window, qtbot, 0, harness.for_visual_check)
    assert selecionadas == [0], f"Linhas selecionadas na tabela de Registros: esperado [0], observado {selecionadas!r}"
    assert nav.is_clickable(window, "Button_AlterarOperacao"), "Button_AlterarOperacao"
    assert nav.is_clickable(window, "Button_DeletarOperacao"), "Button_DeletarOperacao"
    logger.info('[OK] Linha da compra fica selecionada e Alterar operação e Deletar operação estão clicáveis.')
    # <ACTION> Clicar em Alterar operação </ACTION>
    # <RESULT> Página AlterarOperacoesBolsa abre na operação 1 de 1, com quantidade 100, preço 10.0, corretagem 5.0 e Taxa B3 0.03% </RESULT>
    crud.clicar(window, qtbot, "Button_AlterarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "AlterarOperacoesBolsa", f"Página atual: esperado 'AlterarOperacoesBolsa', observado {nav.page_name(window)!r}"
    assert crud.texto_rotulo(window, "Label_Msg1") == "Alteração na operação 1 de 1", f"Rótulo Label_Msg1: esperado 'Alteração na operação 1 de 1', observado {crud.texto_rotulo(window, 'Label_Msg1')!r}"
    formulario = crud.estado_formulario(window)
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ("100", "10.0", "5.0", "0.03%"), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('100', '10.0', '5.0', '0.03%'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Página AlterarOperacoesBolsa abre na operação 1 de 1, com quantidade 100, preço 10.0, corretagem 5.0 e Taxa B3 0.03%.')
    # <ACTION> Alterar o campo Preço de 10.0 para 11.00, sem mexer nos outros campos </ACTION>
    # <RESULT> Campo Preço mostra 11.00 e os demais campos continuam como estavam </RESULT>
    formulario = crud.alterar_preco(window, "11.00")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ("100", "11.00", "5.0", "0.03%"), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('100', '11.00', '5.0', '0.03%'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campo Preço mostra 11.00 e os demais campos continuam como estavam.')
    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Volta para RegistrosBolsa sem aviso de erro.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 1 operação de compra de 100 a R$ 11,00 com Taxa B3 de R$ 0,33; Em estoque é 100, custo total é R$ 1.105,33 e custo médio é R$ 11,0533 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 1, f"Quantidade de linhas da tabela de Registros: esperado 1, observado {len(estado['linhas'])!r}"
    assert float(estado["estoque"]) == 100, f"Em estoque: esperado 100, observado {float(estado['estoque'])!r}"
    operacoes = crud.operacoes_bruto(window)
    assert operacoes[0]["Preco"] == 11.00, f"Preço da operação (operação de índice 0): esperado 11.00, observado {operacoes[0]['Preco']!r}"
    assert operacoes[0]["TaxaB3"] == 0.33, f"Taxa B3 da operação (operação de índice 0): esperado 0.33, observado {operacoes[0]['TaxaB3']!r}"
    assert round(operacoes[0]["CustoTotal"], 4) == 1105.33, f"Custo total da operação (operação de índice 0): esperado 1105.33, observado {round(operacoes[0]['CustoTotal'], 4)!r}"
    assert round(operacoes[0]["CustoMedio"], 4) == 11.0533, f"Custo médio da operação (operação de índice 0): esperado 11.0533, observado {round(operacoes[0]['CustoMedio'], 4)!r}"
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
    assert estado["pagina"] == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {estado['pagina']!r}"
    assert estado["ativo"] == "PETR4", f"Ativo selecionado: esperado 'PETR4', observado {estado['ativo']!r}"
    assert float(estado["estoque"]) == 0, f"Em estoque: esperado 0, observado {float(estado['estoque'])!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")], f"Linhas da tabela de Registros: esperado [('00-00-0000 00:00:00', 'VAZIO', '0', '0', '0', '0', '0', ' ')], observado {estado['linhas']!r}"
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {formulario['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '0', '0'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('100', '10.00', '0', '0'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {formulario['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 50, Preço com 12.00, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 50, preço 12.00, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "50", "12.00", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('50', '12.00', '0', '0'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('50', '12.00', '0', '0'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 50, preço 12.00, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Selecionar a linha da compra de 50 a R$ 12,00 na tabela de operações </ACTION>
    # <RESULT> Linha da compra de 50 a R$ 12,00 fica selecionada e Alterar operação e Deletar operação estão clicáveis </RESULT>
    selecionadas = crud.selecionar_linha(window, qtbot, 0, harness.for_visual_check)
    assert selecionadas == [0], f"Linhas selecionadas na tabela de Registros: esperado [0], observado {selecionadas!r}"
    assert nav.is_clickable(window, "Button_AlterarOperacao"), "Button_AlterarOperacao"
    assert nav.is_clickable(window, "Button_DeletarOperacao"), "Button_DeletarOperacao"
    logger.info('[OK] Linha da compra de 50 a R$ 12,00 fica selecionada e Alterar operação e Deletar operação estão clicáveis.')
    # <ACTION> Clicar em Deletar operação </ACTION>
    # <RESULT> Página DeletarOperacoesBolsa abre mostrando somente a operação da compra de 50 a R$ 12,00 selecionada para ser deletada </RESULT>
    crud.clicar(window, qtbot, "Button_DeletarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "DeletarOperacoesBolsa", f"Página atual: esperado 'DeletarOperacoesBolsa', observado {nav.page_name(window)!r}"
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 1, f"Quantidade de linhas da tabela de Registros: esperado 1, observado {len(estado['linhas'])!r}"
    logger.info('[OK] Página DeletarOperacoesBolsa abre mostrando somente a operação da compra de 50 a R$ 12,00 selecionada para ser deletada.')
    # <ACTION> Clicar em Deletar operações </ACTION>
    # <RESULT> Volta para RegistrosBolsa sem aviso de erro </RESULT>
    assert nav.is_clickable(window, "Button_DeletarOperacoes"), "Button_DeletarOperacoes"
    crud.clicar(window, qtbot, "Button_DeletarOperacoes", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Volta para RegistrosBolsa sem aviso de erro.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 1 operação, a compra de 100 a R$ 10,00; Em estoque é 100, custo total é R$ 1.000,00 e custo médio é R$ 10,00 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 1, f"Quantidade de linhas da tabela de Registros: esperado 1, observado {len(estado['linhas'])!r}"
    assert float(estado["estoque"]) == 100, f"Em estoque: esperado 100, observado {float(estado['estoque'])!r}"
    operacoes = crud.operacoes_bruto(window)
    assert len(operacoes) == 1, f"Quantidade de operações registradas (tabela Bruto): esperado 1, observado {len(operacoes)!r}"
    assert operacoes[0]["Qqt"] == 100, f"Quantidade da operação (operação de índice 0): esperado 100, observado {operacoes[0]['Qqt']!r}"
    assert round(operacoes[0]["CustoTotal"], 4) == 1000.00, f"Custo total da operação (operação de índice 0): esperado 1000.00, observado {round(operacoes[0]['CustoTotal'], 4)!r}"
    assert round(operacoes[0]["CustoMedio"], 4) == 10.00, f"Custo médio da operação (operação de índice 0): esperado 10.00, observado {round(operacoes[0]['CustoMedio'], 4)!r}"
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
    assert estado["pagina"] == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {estado['pagina']!r}"
    assert estado["ativo"] == "PETR4", f"Ativo selecionado: esperado 'PETR4', observado {estado['ativo']!r}"
    assert float(estado["estoque"]) == 0, f"Em estoque: esperado 0, observado {float(estado['estoque'])!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")], f"Linhas da tabela de Registros: esperado [('00-00-0000 00:00:00', 'VAZIO', '0', '0', '0', '0', '0', ' ')], observado {estado['linhas']!r}"
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {formulario['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '0', '0'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('100', '10.00', '0', '0'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo VENDA </ACTION>
    # <RESULT> Tipo Venda fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Venda"), "Button_Venda"
    crud.clicar(window, qtbot, "Button_Venda", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Venda", f"Tipo da operação: esperado 'Venda', observado {formulario['tipo']!r}"
    logger.info('[OK] Tipo Venda fica selecionado.')
    # <ACTION> Preencher Quantidade com 60, Preço com 12.00, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 60, preço 12.00, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "60", "12.00", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('60', '12.00', '0', '0'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('60', '12.00', '0', '0'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 60, preço 12.00, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Selecionar a linha da compra de 100 a R$ 10,00 na tabela de operações </ACTION>
    # <RESULT> Linha da compra de 100 a R$ 10,00 fica selecionada e Alterar operação e Deletar operação estão clicáveis </RESULT>
    selecionadas = crud.selecionar_linha(window, qtbot, 1, harness.for_visual_check)
    assert selecionadas == [1], f"Linhas selecionadas na tabela de Registros: esperado [1], observado {selecionadas!r}"
    assert nav.is_clickable(window, "Button_AlterarOperacao"), "Button_AlterarOperacao"
    assert nav.is_clickable(window, "Button_DeletarOperacao"), "Button_DeletarOperacao"
    logger.info('[OK] Linha da compra de 100 a R$ 10,00 fica selecionada e Alterar operação e Deletar operação estão clicáveis.')
    # <ACTION> Clicar em Deletar operação </ACTION>
    # <RESULT> Página DeletarOperacoesBolsa abre mostrando somente a operação da compra de 100 a R$ 10,00 selecionada para ser deletada </RESULT>
    crud.clicar(window, qtbot, "Button_DeletarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "DeletarOperacoesBolsa", f"Página atual: esperado 'DeletarOperacoesBolsa', observado {nav.page_name(window)!r}"
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 1, f"Quantidade de linhas da tabela de Registros: esperado 1, observado {len(estado['linhas'])!r}"
    logger.info('[OK] Página DeletarOperacoesBolsa abre mostrando somente a operação da compra de 100 a R$ 10,00 selecionada para ser deletada.')
    # <ACTION> Clicar em Deletar operações </ACTION>
    # <RESULT> Aviso "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!" aparece e volta para RegistrosBolsa </RESULT>
    assert nav.is_clickable(window, "Button_DeletarOperacoes"), "Button_DeletarOperacoes"
    crud.clicar(window, qtbot, "Button_DeletarOperacoes", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert ("about", "Aviso", "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!") in popups, f"Popups de aviso/erro: esperado conter ('about', 'Aviso', 'ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!'), observado {popups!r}"
    logger.info('[OK] Aviso "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!" aparece e volta para RegistrosBolsa.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 1 operação, a venda de 60 a R$ 12,00; Em estoque é -60, custo total é R$ -720,00 e custo médio é R$ 12,00 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 1, f"Quantidade de linhas da tabela de Registros: esperado 1, observado {len(estado['linhas'])!r}"
    assert float(estado["estoque"]) == -60, f"Em estoque: esperado -60, observado {float(estado['estoque'])!r}"
    operacoes = crud.operacoes_bruto(window)
    assert len(operacoes) == 1, f"Quantidade de operações registradas (tabela Bruto): esperado 1, observado {len(operacoes)!r}"
    assert operacoes[0]["Tipo"] == "Venda", f"Tipo da operação (operação de índice 0): esperado 'Venda', observado {operacoes[0]['Tipo']!r}"
    assert operacoes[0]["Estoque"] == -60, f"Estoque da operação (operação de índice 0): esperado -60, observado {operacoes[0]['Estoque']!r}"
    assert round(operacoes[0]["CustoTotal"], 4) == -720.00, f"Custo total da operação (operação de índice 0): esperado -720.00, observado {round(operacoes[0]['CustoTotal'], 4)!r}"
    assert round(operacoes[0]["CustoMedio"], 4) == 12.00, f"Custo médio da operação (operação de índice 0): esperado 12.00, observado {round(operacoes[0]['CustoMedio'], 4)!r}"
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
    assert estado["pagina"] == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {estado['pagina']!r}"
    assert estado["ativo"] == "PETR4", f"Ativo selecionado: esperado 'PETR4', observado {estado['ativo']!r}"
    assert float(estado["estoque"]) == 0, f"Em estoque: esperado 0, observado {float(estado['estoque'])!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")], f"Linhas da tabela de Registros: esperado [('00-00-0000 00:00:00', 'VAZIO', '0', '0', '0', '0', '0', ' ')], observado {estado['linhas']!r}"
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {formulario['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('100', '10.00', '5.00', '0.03%'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('100', '10.00', '5.00', '0.03%'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosBolsa </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosBolsa abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups de aviso/erro: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosBolsa abre.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo VENDA </ACTION>
    # <RESULT> Tipo Venda fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Venda"), "Button_Venda"
    crud.clicar(window, qtbot, "Button_Venda", harness.for_visual_check)
    formulario = crud.estado_formulario(window)
    assert formulario["tipo"] == "Venda", f"Tipo da operação: esperado 'Venda', observado {formulario['tipo']!r}"
    logger.info('[OK] Tipo Venda fica selecionado.')
    # <ACTION> Preencher Quantidade com 150, Preço com 12.00, Corretagem com 5.00 e Taxa B3 com 0.03% </ACTION>
    # <RESULT> Campos mostram quantidade 150, preço 12.00, corretagem 5.00 e Taxa B3 0.03% </RESULT>
    formulario = crud.preencher_campos(window, "150", "12.00", "5.00", "0.03%")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ('150', '12.00', '5.00', '0.03%'), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('150', '12.00', '5.00', '0.03%'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 150, preço 12.00, corretagem 5.00 e Taxa B3 0.03%.')
    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Aviso "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!" aparece ao voltar para RegistrosBolsa </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {nav.page_name(window)!r}"
    assert ("about", "Aviso", "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!") in popups, f"Popups de aviso/erro: esperado conter ('about', 'Aviso', 'ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!'), observado {popups!r}"
    logger.info('[OK] Aviso "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!" aparece ao voltar para RegistrosBolsa.')
    # <ACTION> Conferir a tabela, o campo Em estoque e os valores calculados </ACTION>
    # <RESULT> Tabela tem 2 operações; a venda de 150 a R$ 12,00 registra resultado de R$ 286,51, Em estoque é -50 e custo total é R$ -502,65 </RESULT>
    estado = crud.estado_registros(window)
    assert len(estado["linhas"]) == 2, f"Quantidade de linhas da tabela de Registros: esperado 2, observado {len(estado['linhas'])!r}"
    assert float(estado["estoque"]) == -50, f"Em estoque: esperado -50, observado {float(estado['estoque'])!r}"
    operacoes = crud.operacoes_bruto(window)
    assert round(operacoes[-1]["Resultado"], 4) == 286.51, f"Resultado da operação (última operação): esperado 286.51, observado {round(operacoes[-1]['Resultado'], 4)!r}"
    assert operacoes[-1]["Estoque"] == -50, f"Estoque da operação (última operação): esperado -50, observado {operacoes[-1]['Estoque']!r}"
    assert round(operacoes[-1]["CustoTotal"], 4) == -502.65, f"Custo total da operação (última operação): esperado -502.65, observado {round(operacoes[-1]['CustoTotal'], 4)!r}"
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
    assert estado["pagina"] == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {estado['pagina']!r}"
    assert estado["ativo"] == "PETR4", f"Ativo selecionado: esperado 'PETR4', observado {estado['ativo']!r}"
    assert float(estado["estoque"]) == 0, f"Em estoque: esperado 0, observado {float(estado['estoque'])!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")], f"Linhas da tabela de Registros: esperado [('00-00-0000 00:00:00', 'VAZIO', '0', '0', '0', '0', '0', ' ')], observado {estado['linhas']!r}"
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Clicar em Adicionar operação em RegistrosBolsa </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa abre para PETR4 </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoBolsa abre para PETR4.')
    # <ACTION> Definir a data futura 2099/1/1 e a hora 10:00:00, que o calendário não deixa selecionar </ACTION>
    # <RESULT> Botão de calendário mostra 2099/1/1 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.definir_data_futura(window, 2099, 1, 1, 10, 0)
    assert data_hora == ("2099/1/1", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2099/1/1', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2099/1/1 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Quantidade com 100, Preço com 10.00, Corretagem com 0 e Taxa B3 com 0 </ACTION>
    # <RESULT> Campos mostram quantidade 100, preço 10.00, corretagem 0 e Taxa B3 0 </RESULT>
    formulario = crud.preencher_campos(window, "100", "10.00", "0", "0")
    assert (formulario["qqt"], formulario["preco"], formulario["corretagem"], formulario["taxa_b3"]) == ("100", "10.00", "0", "0"), f"Campos do formulário (quantidade, preço, corretagem, Taxa B3): esperado ('100', '10.00', '0', '0'), observado {(formulario['qqt'], formulario['preco'], formulario['corretagem'], formulario['taxa_b3'])!r}"
    logger.info('[OK] Campos mostram quantidade 100, preço 10.00, corretagem 0 e Taxa B3 0.')
    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Continua em InformarNovaOperacaoBolsa e o rótulo de erro mostra "Data inválida." </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa", f"Página atual: esperado 'InformarNovaOperacaoBolsa', observado {nav.page_name(window)!r}"
    assert crud.texto_rotulo(window, "Label_Erro1") == "Data inválida.", f"Rótulo de erro (Label_Erro1): esperado 'Data inválida.', observado {crud.texto_rotulo(window, 'Label_Erro1')!r}"
    logger.info('[OK] Continua em InformarNovaOperacaoBolsa e o rótulo de erro mostra "Data inválida.".')
    # <ACTION> Clicar em voltar em InformarNovaOperacaoBolsa </ACTION>
    # <RESULT> Página RegistrosBolsa abre com a tabela vazia e Em estoque igual a 0 </RESULT>
    crud.voltar(window, qtbot, harness.for_visual_check)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa", f"Página atual: esperado 'RegistrosBolsa', observado {estado['pagina']!r}"
    assert float(estado["estoque"]) == 0, f"Em estoque: esperado 0, observado {float(estado['estoque'])!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")], f"Linhas da tabela de Registros: esperado [('00-00-0000 00:00:00', 'VAZIO', '0', '0', '0', '0', '0', ' ')], observado {estado['linhas']!r}"
    logger.info('[OK] Página RegistrosBolsa abre com a tabela vazia e Em estoque igual a 0.')
