# -*- coding: utf-8 -*-
"""CRUD funcional das tabelas de trade de Cripto — Python Test.

Objetivo: adicionar, alterar e deletar operações de criptomoedas
pela HMI verdadeira, conferindo estoque, custo e preço médio de
cada moeda do par com números precisos, incluindo lógica errada
(estoque negativo e data futura). Cripto não tem desdobramento,
grupamento nem bonificação: os tipos próprios são compra, venda,
depósito, saque, drop, burn, stake, unstake, hold e unhold.
"""
import pytest

import tests.libs.crud_cripto_helpers as crud
import tests.libs.ui_nav_helpers as nav
from tests.libs.logger_setup import logger


@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_compra(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: adicionar um depósito de 10.000 BRL (preço 1,
    conversão 1, taxa 0) e depois uma compra de 0,5 BTC/BRL a R$
    10.000,00 com taxa de 5 BRL registra estoque de 0,5 BTC e 4.995
    BRL, custo de R$ 5.005,00 em BTC e R$ 4.995,00 em BRL, preço
    médio de R$ 10.010,00 por BTC e de R$ 1,00 por BRL.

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
       R$ 5.005,00 em BTC e R$ 4.995,00 em BRL, preço médio de
       R$ 10.010,00 por BTC e de R$ 1,00 por BRL.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>
    crud.abrir_edicao_cripto(harness)
    estado = crud.estado_edicao(window)
    assert estado["pagina"] == "EdicaoNegociacoesCripto", f"Página: esperado 'EdicaoNegociacoesCripto', observado {estado['pagina']!r}"
    assert estado["corretora"] == "Binance", f"Corretora selecionada: esperado 'Binance', observado {estado['corretora']!r}"
    logger.info('[OK] Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada.')
    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPCriptomoedas"), "Button_AlterarOPCriptomoedas"
    crud.clicar(window, qtbot, "Button_AlterarOPCriptomoedas", harness.for_visual_check)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosCripto", f"Página: esperado 'RegistrosCripto', observado {estado['pagina']!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "VAZIO", "0", "0", "0", "VAZIO", "0", " ")], f"Linhas da tabela de operações: esperado [('00-00-0000 00:00:00', 'VAZIO', 'VAZIO', '0', '0', '0', 'VAZIO', '0', ' ')], observado {estado['linhas']!r}"
    assert estado["estoque"] == [], f"Tabela de estoque visível: esperado [], observado {estado['estoque']!r}"
    logger.info('[OK] Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo Depósito fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Deposito"), "Button_Deposito"
    crud.clicar(window, qtbot, "Button_Deposito", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Depósito", f"Tipo da operação selecionado: esperado 'Depósito', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Depósito fica selecionado.')
    # <ACTION> Preencher Moeda com BRL, Quantidade com 10000, Preço com 1, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BRL", "", "10000", "1", "0", "BRL", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BRL", "", "10000", "1", "0", "BRL", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BRL', '', '10000', '1', '0', 'BRL', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 10.000 BRL, custo de R$ 10.000,00 e preço médio de R$ 1,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BRL"], 8) == 10000, f"Estoque de BRL (Refinado): esperado 10000, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 10000, f"Custo de BRL (Refinado): esperado 10000, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BRL"], 8) == 1, f"Preço médio de BRL (Refinado): esperado 1, observado {round(refinado['PreçoMédioDe¨BRL'], 8)!r}"
    assert estado["estoque"] == [('BRL', '10000.00000000')], f"Tabela de estoque visível: esperado [('BRL', '10000.00000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 10.000 BRL, custo de R$ 10.000,00 e preço médio de R$ 1,00.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Compra", f"Tipo da operação selecionado: esperado 'Compra', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0.5, Preço com 10000.00, Taxa com 5, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0.5, preço 10000.00, taxa 5, moeda da taxa BRL e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "BRL", "0.5", "10000.00", "5", "BRL", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "BRL", "0.5", "10000.00", "5", "BRL", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', 'BRL', '0.5', '10000.00', '5', 'BRL', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram par BTC/BRL, quantidade 0.5, preço 10000.00, taxa 5, moeda da taxa BRL e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e 4.995 BRL, custo de R$ 5.005,00 em BTC e R$ 4.995,00 em BRL, preço médio de R$ 10.010,00 por BTC e de R$ 1,00 por BRL </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 0.5, f"Estoque de BTC (Refinado): esperado 0.5, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 5005, f"Custo de BTC (Refinado): esperado 5005, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 10010, f"Preço médio de BTC (Refinado): esperado 10010, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert round(refinado["EstoqueDe¨BRL"], 8) == 4995, f"Estoque de BRL (Refinado): esperado 4995, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 4995, f"Custo de BRL (Refinado): esperado 4995, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BRL"], 8) == 1, f"Preço médio de BRL (Refinado): esperado 1, observado {round(refinado['PreçoMédioDe¨BRL'], 8)!r}"
    assert estado["estoque"] == [('BRL', '4995.00000000'), ('BTC', '0.50000000')], f"Tabela de estoque visível: esperado [('BRL', '4995.00000000'), ('BTC', '0.50000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 0,5 BTC e 4.995 BRL, custo de R$ 5.005,00 em BTC e R$ 4.995,00 em BRL, preço médio de R$ 10.010,00 por BTC e de R$ 1,00 por BRL.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_venda_parcial(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>
    crud.abrir_edicao_cripto(harness)
    estado = crud.estado_edicao(window)
    assert estado["pagina"] == "EdicaoNegociacoesCripto", f"Página: esperado 'EdicaoNegociacoesCripto', observado {estado['pagina']!r}"
    assert estado["corretora"] == "Binance", f"Corretora selecionada: esperado 'Binance', observado {estado['corretora']!r}"
    logger.info('[OK] Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada.')
    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPCriptomoedas"), "Button_AlterarOPCriptomoedas"
    crud.clicar(window, qtbot, "Button_AlterarOPCriptomoedas", harness.for_visual_check)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosCripto", f"Página: esperado 'RegistrosCripto', observado {estado['pagina']!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "VAZIO", "0", "0", "0", "VAZIO", "0", " ")], f"Linhas da tabela de operações: esperado [('00-00-0000 00:00:00', 'VAZIO', 'VAZIO', '0', '0', '0', 'VAZIO', '0', ' ')], observado {estado['linhas']!r}"
    assert estado["estoque"] == [], f"Tabela de estoque visível: esperado [], observado {estado['estoque']!r}"
    logger.info('[OK] Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo Depósito fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Deposito"), "Button_Deposito"
    crud.clicar(window, qtbot, "Button_Deposito", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Depósito", f"Tipo da operação selecionado: esperado 'Depósito', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Depósito fica selecionado.')
    # <ACTION> Preencher Moeda com BRL, Quantidade com 10000, Preço com 1, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BRL", "", "10000", "1", "0", "BRL", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BRL", "", "10000", "1", "0", "BRL", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BRL', '', '10000', '1', '0', 'BRL', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 10.000 BRL e custo de R$ 10.000,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BRL"], 8) == 10000, f"Estoque de BRL (Refinado): esperado 10000, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 10000, f"Custo de BRL (Refinado): esperado 10000, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BRL"], 8) == 1, f"Preço médio de BRL (Refinado): esperado 1, observado {round(refinado['PreçoMédioDe¨BRL'], 8)!r}"
    assert estado["estoque"] == [('BRL', '10000.00000000')], f"Tabela de estoque visível: esperado [('BRL', '10000.00000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 10.000 BRL e custo de R$ 10.000,00.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Compra", f"Tipo da operação selecionado: esperado 'Compra', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0.5, Preço com 10000.00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0.5, preço 10000.00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "BRL", "0.5", "10000.00", "0", "BRL", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "BRL", "0.5", "10000.00", "0", "BRL", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', 'BRL', '0.5', '10000.00', '0', 'BRL', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram par BTC/BRL, quantidade 0.5, preço 10000.00, taxa 0, moeda da taxa BRL e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 0.5, f"Estoque de BTC (Refinado): esperado 0.5, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 5000, f"Custo de BTC (Refinado): esperado 5000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 10000, f"Preço médio de BTC (Refinado): esperado 10000, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert round(refinado["EstoqueDe¨BRL"], 8) == 5000, f"Estoque de BRL (Refinado): esperado 5000, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 5000, f"Custo de BRL (Refinado): esperado 5000, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BRL"], 8) == 1, f"Preço médio de BRL (Refinado): esperado 1, observado {round(refinado['PreçoMédioDe¨BRL'], 8)!r}"
    assert estado["estoque"] == [('BRL', '5000.00000000'), ('BTC', '0.50000000')], f"Tabela de estoque visível: esperado [('BRL', '5000.00000000'), ('BTC', '0.50000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/7, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/7 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 7, 10, 0)
    assert data_hora == ("2026/1/7", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/7', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/7 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo venda </ACTION>
    # <RESULT> Tipo Venda fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Venda"), "Button_Venda"
    crud.clicar(window, qtbot, "Button_Venda", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Venda", f"Tipo da operação selecionado: esperado 'Venda', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Venda fica selecionado.')
    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0.2, Preço com 12000.00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0.2, preço 12000.00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "BRL", "0.2", "12000.00", "0", "BRL", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "BRL", "0.2", "12000.00", "0", "BRL", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', 'BRL', '0.2', '12000.00', '0', 'BRL', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram par BTC/BRL, quantidade 0.2, preço 12000.00, taxa 0, moeda da taxa BRL e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,3 BTC e 7.400 BRL, custo de R$ 3.000,00 em BTC e R$ 7.000,00 em BRL, preço médio de R$ 10.000,00 por BTC e de aproximadamente R$ 0,94594595 por BRL, resultado 0 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 0.3, f"Estoque de BTC (Refinado): esperado 0.3, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 3000, f"Custo de BTC (Refinado): esperado 3000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 10000, f"Preço médio de BTC (Refinado): esperado 10000, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert round(refinado["EstoqueDe¨BRL"], 8) == 7400, f"Estoque de BRL (Refinado): esperado 7400, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 7000, f"Custo de BRL (Refinado): esperado 7000, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BRL"], 8) == 0.94594595, f"Preço médio de BRL (Refinado): esperado 0.94594595, observado {round(refinado['PreçoMédioDe¨BRL'], 8)!r}"
    assert round(refinado["Resultado"], 8) == 0, f"Resultado (Refinado): esperado 0, observado {round(refinado['Resultado'], 8)!r}"
    assert estado["estoque"] == [('BRL', '7400.00000000'), ('BTC', '0.30000000')], f"Tabela de estoque visível: esperado [('BRL', '7400.00000000'), ('BTC', '0.30000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 0,3 BTC e 7.400 BRL, custo de R$ 3.000,00 em BTC e R$ 7.000,00 em BRL, preço médio de R$ 10.000,00 por BTC e de aproximadamente R$ 0,94594595 por BRL, resultado 0.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_deposito(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>
    crud.abrir_edicao_cripto(harness)
    estado = crud.estado_edicao(window)
    assert estado["pagina"] == "EdicaoNegociacoesCripto", f"Página: esperado 'EdicaoNegociacoesCripto', observado {estado['pagina']!r}"
    assert estado["corretora"] == "Binance", f"Corretora selecionada: esperado 'Binance', observado {estado['corretora']!r}"
    logger.info('[OK] Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada.')
    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPCriptomoedas"), "Button_AlterarOPCriptomoedas"
    crud.clicar(window, qtbot, "Button_AlterarOPCriptomoedas", harness.for_visual_check)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosCripto", f"Página: esperado 'RegistrosCripto', observado {estado['pagina']!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "VAZIO", "0", "0", "0", "VAZIO", "0", " ")], f"Linhas da tabela de operações: esperado [('00-00-0000 00:00:00', 'VAZIO', 'VAZIO', '0', '0', '0', 'VAZIO', '0', ' ')], observado {estado['linhas']!r}"
    assert estado["estoque"] == [], f"Tabela de estoque visível: esperado [], observado {estado['estoque']!r}"
    logger.info('[OK] Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo Depósito fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Deposito"), "Button_Deposito"
    crud.clicar(window, qtbot, "Button_Deposito", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Depósito", f"Tipo da operação selecionado: esperado 'Depósito', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Depósito fica selecionado.')
    # <ACTION> Preencher Moeda com BTC, Quantidade com 2, Preço com 300000.00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BTC, quantidade 2, preço 300000.00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "", "2", "300000.00", "0", "BTC", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "", "2", "300000.00", "0", "BTC", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', '', '2', '300000.00', '0', 'BTC', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BTC, quantidade 2, preço 300000.00, taxa 0, moeda da taxa BTC e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 2 BTC, custo de R$ 600.000,00 e preço médio de R$ 300.000,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 2, f"Estoque de BTC (Refinado): esperado 2, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 600000, f"Custo de BTC (Refinado): esperado 600000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 300000, f"Preço médio de BTC (Refinado): esperado 300000, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert estado["estoque"] == [('BTC', '2.00000000')], f"Tabela de estoque visível: esperado [('BTC', '2.00000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 2 BTC, custo de R$ 600.000,00 e preço médio de R$ 300.000,00.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_saque_parcial(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>
    crud.abrir_edicao_cripto(harness)
    estado = crud.estado_edicao(window)
    assert estado["pagina"] == "EdicaoNegociacoesCripto", f"Página: esperado 'EdicaoNegociacoesCripto', observado {estado['pagina']!r}"
    assert estado["corretora"] == "Binance", f"Corretora selecionada: esperado 'Binance', observado {estado['corretora']!r}"
    logger.info('[OK] Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada.')
    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPCriptomoedas"), "Button_AlterarOPCriptomoedas"
    crud.clicar(window, qtbot, "Button_AlterarOPCriptomoedas", harness.for_visual_check)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosCripto", f"Página: esperado 'RegistrosCripto', observado {estado['pagina']!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "VAZIO", "0", "0", "0", "VAZIO", "0", " ")], f"Linhas da tabela de operações: esperado [('00-00-0000 00:00:00', 'VAZIO', 'VAZIO', '0', '0', '0', 'VAZIO', '0', ' ')], observado {estado['linhas']!r}"
    assert estado["estoque"] == [], f"Tabela de estoque visível: esperado [], observado {estado['estoque']!r}"
    logger.info('[OK] Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo Depósito fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Deposito"), "Button_Deposito"
    crud.clicar(window, qtbot, "Button_Deposito", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Depósito", f"Tipo da operação selecionado: esperado 'Depósito', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Depósito fica selecionado.')
    # <ACTION> Preencher Moeda com BTC, Quantidade com 2, Preço com 300000.00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BTC, quantidade 2, preço 300000.00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "", "2", "300000.00", "0", "BTC", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "", "2", "300000.00", "0", "BTC", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', '', '2', '300000.00', '0', 'BTC', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BTC, quantidade 2, preço 300000.00, taxa 0, moeda da taxa BTC e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 2 BTC e custo de R$ 600.000,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 2, f"Estoque de BTC (Refinado): esperado 2, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 600000, f"Custo de BTC (Refinado): esperado 600000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 300000, f"Preço médio de BTC (Refinado): esperado 300000, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert estado["estoque"] == [('BTC', '2.00000000')], f"Tabela de estoque visível: esperado [('BTC', '2.00000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 2 BTC e custo de R$ 600.000,00.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo saque </ACTION>
    # <RESULT> Tipo Saque fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Saque"), "Button_Saque"
    crud.clicar(window, qtbot, "Button_Saque", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Saque", f"Tipo da operação selecionado: esperado 'Saque', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Saque fica selecionado.')
    # <ACTION> Preencher Moeda com BTC, Quantidade com 0.5, Preço com 300000.00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BTC, quantidade 0.5, preço 300000.00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "", "0.5", "300000.00", "0", "BTC", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "", "0.5", "300000.00", "0", "BTC", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', '', '0.5', '300000.00', '0', 'BTC', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BTC, quantidade 0.5, preço 300000.00, taxa 0, moeda da taxa BTC e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 1,5 BTC, custo de R$ 450.000,00, preço médio de R$ 300.000,00 e resultado 0 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 1.5, f"Estoque de BTC (Refinado): esperado 1.5, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 450000, f"Custo de BTC (Refinado): esperado 450000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 300000, f"Preço médio de BTC (Refinado): esperado 300000, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert round(refinado["Resultado"], 8) == 0, f"Resultado (Refinado): esperado 0, observado {round(refinado['Resultado'], 8)!r}"
    assert estado["estoque"] == [('BTC', '1.50000000')], f"Tabela de estoque visível: esperado [('BTC', '1.50000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 1,5 BTC, custo de R$ 450.000,00, preço médio de R$ 300.000,00 e resultado 0.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_drop(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>
    crud.abrir_edicao_cripto(harness)
    estado = crud.estado_edicao(window)
    assert estado["pagina"] == "EdicaoNegociacoesCripto", f"Página: esperado 'EdicaoNegociacoesCripto', observado {estado['pagina']!r}"
    assert estado["corretora"] == "Binance", f"Corretora selecionada: esperado 'Binance', observado {estado['corretora']!r}"
    logger.info('[OK] Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada.')
    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPCriptomoedas"), "Button_AlterarOPCriptomoedas"
    crud.clicar(window, qtbot, "Button_AlterarOPCriptomoedas", harness.for_visual_check)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosCripto", f"Página: esperado 'RegistrosCripto', observado {estado['pagina']!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "VAZIO", "0", "0", "0", "VAZIO", "0", " ")], f"Linhas da tabela de operações: esperado [('00-00-0000 00:00:00', 'VAZIO', 'VAZIO', '0', '0', '0', 'VAZIO', '0', ' ')], observado {estado['linhas']!r}"
    assert estado["estoque"] == [], f"Tabela de estoque visível: esperado [], observado {estado['estoque']!r}"
    logger.info('[OK] Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo Depósito fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Deposito"), "Button_Deposito"
    crud.clicar(window, qtbot, "Button_Deposito", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Depósito", f"Tipo da operação selecionado: esperado 'Depósito', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Depósito fica selecionado.')
    # <ACTION> Preencher Moeda com BTC, Quantidade com 1, Preço com 200000.00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BTC, quantidade 1, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "", "1", "200000.00", "0", "BTC", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "", "1", "200000.00", "0", "BTC", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', '', '1', '200000.00', '0', 'BTC', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BTC, quantidade 1, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 1 BTC, custo de R$ 200.000,00 e preço médio de R$ 200.000,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 1, f"Estoque de BTC (Refinado): esperado 1, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 200000, f"Custo de BTC (Refinado): esperado 200000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 200000, f"Preço médio de BTC (Refinado): esperado 200000, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert estado["estoque"] == [('BTC', '1.00000000')], f"Tabela de estoque visível: esperado [('BTC', '1.00000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 1 BTC, custo de R$ 200.000,00 e preço médio de R$ 200.000,00.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo drop </ACTION>
    # <RESULT> Tipo Drop fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Drop"), "Button_Drop"
    crud.clicar(window, qtbot, "Button_Drop", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Drop", f"Tipo da operação selecionado: esperado 'Drop', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Drop fica selecionado.')
    # <ACTION> Preencher Moeda com BTC, Quantidade com 0.25, Preço com 0, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BTC, quantidade 0.25, preço 0, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "", "0.25", "0", "0", "BTC", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "", "0.25", "0", "0", "BTC", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', '', '0.25', '0', '0', 'BTC', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BTC, quantidade 0.25, preço 0, taxa 0, moeda da taxa BTC e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 1,25 BTC, custo de R$ 200.000,00 e preço médio de R$ 160.000,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 1.25, f"Estoque de BTC (Refinado): esperado 1.25, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 200000, f"Custo de BTC (Refinado): esperado 200000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 160000, f"Preço médio de BTC (Refinado): esperado 160000, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert estado["estoque"] == [('BTC', '1.25000000')], f"Tabela de estoque visível: esperado [('BTC', '1.25000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 1,25 BTC, custo de R$ 200.000,00 e preço médio de R$ 160.000,00.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_burn(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>
    crud.abrir_edicao_cripto(harness)
    estado = crud.estado_edicao(window)
    assert estado["pagina"] == "EdicaoNegociacoesCripto", f"Página: esperado 'EdicaoNegociacoesCripto', observado {estado['pagina']!r}"
    assert estado["corretora"] == "Binance", f"Corretora selecionada: esperado 'Binance', observado {estado['corretora']!r}"
    logger.info('[OK] Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada.')
    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPCriptomoedas"), "Button_AlterarOPCriptomoedas"
    crud.clicar(window, qtbot, "Button_AlterarOPCriptomoedas", harness.for_visual_check)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosCripto", f"Página: esperado 'RegistrosCripto', observado {estado['pagina']!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "VAZIO", "0", "0", "0", "VAZIO", "0", " ")], f"Linhas da tabela de operações: esperado [('00-00-0000 00:00:00', 'VAZIO', 'VAZIO', '0', '0', '0', 'VAZIO', '0', ' ')], observado {estado['linhas']!r}"
    assert estado["estoque"] == [], f"Tabela de estoque visível: esperado [], observado {estado['estoque']!r}"
    logger.info('[OK] Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo Depósito fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Deposito"), "Button_Deposito"
    crud.clicar(window, qtbot, "Button_Deposito", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Depósito", f"Tipo da operação selecionado: esperado 'Depósito', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Depósito fica selecionado.')
    # <ACTION> Preencher Moeda com BTC, Quantidade com 1, Preço com 200000.00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BTC, quantidade 1, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "", "1", "200000.00", "0", "BTC", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "", "1", "200000.00", "0", "BTC", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', '', '1', '200000.00', '0', 'BTC', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BTC, quantidade 1, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 1 BTC e custo de R$ 200.000,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 1, f"Estoque de BTC (Refinado): esperado 1, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 200000, f"Custo de BTC (Refinado): esperado 200000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 200000, f"Preço médio de BTC (Refinado): esperado 200000, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert estado["estoque"] == [('BTC', '1.00000000')], f"Tabela de estoque visível: esperado [('BTC', '1.00000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 1 BTC e custo de R$ 200.000,00.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo burn </ACTION>
    # <RESULT> Tipo Burn fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Burn"), "Button_Burn"
    crud.clicar(window, qtbot, "Button_Burn", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Burn", f"Tipo da operação selecionado: esperado 'Burn', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Burn fica selecionado.')
    # <ACTION> Preencher Moeda com BTC, Quantidade com 0.25, Preço com 200000.00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BTC, quantidade 0.25, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "", "0.25", "200000.00", "0", "BTC", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "", "0.25", "200000.00", "0", "BTC", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', '', '0.25', '200000.00', '0', 'BTC', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BTC, quantidade 0.25, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,75 BTC, custo de R$ 150.000,00, preço médio de R$ 200.000,00 e resultado de -R$ 50.000,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 0.75, f"Estoque de BTC (Refinado): esperado 0.75, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 150000, f"Custo de BTC (Refinado): esperado 150000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 200000, f"Preço médio de BTC (Refinado): esperado 200000, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert round(refinado["Resultado"], 8) == -50000, f"Resultado (Refinado): esperado -50000, observado {round(refinado['Resultado'], 8)!r}"
    assert estado["estoque"] == [('BTC', '0.75000000')], f"Tabela de estoque visível: esperado [('BTC', '0.75000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 0,75 BTC, custo de R$ 150.000,00, preço médio de R$ 200.000,00 e resultado de -R$ 50.000,00.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_stake_unstake(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>
    crud.abrir_edicao_cripto(harness)
    estado = crud.estado_edicao(window)
    assert estado["pagina"] == "EdicaoNegociacoesCripto", f"Página: esperado 'EdicaoNegociacoesCripto', observado {estado['pagina']!r}"
    assert estado["corretora"] == "Binance", f"Corretora selecionada: esperado 'Binance', observado {estado['corretora']!r}"
    logger.info('[OK] Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada.')
    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPCriptomoedas"), "Button_AlterarOPCriptomoedas"
    crud.clicar(window, qtbot, "Button_AlterarOPCriptomoedas", harness.for_visual_check)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosCripto", f"Página: esperado 'RegistrosCripto', observado {estado['pagina']!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "VAZIO", "0", "0", "0", "VAZIO", "0", " ")], f"Linhas da tabela de operações: esperado [('00-00-0000 00:00:00', 'VAZIO', 'VAZIO', '0', '0', '0', 'VAZIO', '0', ' ')], observado {estado['linhas']!r}"
    assert estado["estoque"] == [], f"Tabela de estoque visível: esperado [], observado {estado['estoque']!r}"
    logger.info('[OK] Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo Depósito fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Deposito"), "Button_Deposito"
    crud.clicar(window, qtbot, "Button_Deposito", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Depósito", f"Tipo da operação selecionado: esperado 'Depósito', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Depósito fica selecionado.')
    # <ACTION> Preencher Moeda com BTC, Quantidade com 1, Preço com 200000.00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BTC, quantidade 1, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "", "1", "200000.00", "0", "BTC", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "", "1", "200000.00", "0", "BTC", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', '', '1', '200000.00', '0', 'BTC', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BTC, quantidade 1, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 1 BTC e custo de R$ 200.000,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 1, f"Estoque de BTC (Refinado): esperado 1, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 200000, f"Custo de BTC (Refinado): esperado 200000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 200000, f"Preço médio de BTC (Refinado): esperado 200000, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert estado["estoque"] == [('BTC', '1.00000000')], f"Tabela de estoque visível: esperado [('BTC', '1.00000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 1 BTC e custo de R$ 200.000,00.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo stake </ACTION>
    # <RESULT> Tipo Stake fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Stake"), "Button_Stake"
    crud.clicar(window, qtbot, "Button_Stake", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Stake", f"Tipo da operação selecionado: esperado 'Stake', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Stake fica selecionado.')
    # <ACTION> Preencher Moeda com BTC, Quantidade com 0.4, Preço com 200000.00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BTC, quantidade 0.4, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "", "0.4", "200000.00", "0", "BTC", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "", "0.4", "200000.00", "0", "BTC", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', '', '0.4', '200000.00', '0', 'BTC', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BTC, quantidade 0.4, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,6 BTC, stake de 0,4 BTC e custo de R$ 200.000,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 0.6, f"Estoque de BTC (Refinado): esperado 0.6, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["StakeDe¨BTC"], 8) == 0.4, f"Stake de BTC (Refinado): esperado 0.4, observado {round(refinado['StakeDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 200000, f"Custo de BTC (Refinado): esperado 200000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert estado["estoque"] == [('BTC', '1.00000000')], f"Tabela de estoque visível: esperado [('BTC', '1.00000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 0,6 BTC, stake de 0,4 BTC e custo de R$ 200.000,00.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/7, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/7 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 7, 10, 0)
    assert data_hora == ("2026/1/7", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/7', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/7 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo unstake </ACTION>
    # <RESULT> Tipo Unstake fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Unstake"), "Button_Unstake"
    crud.clicar(window, qtbot, "Button_Unstake", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Unstake", f"Tipo da operação selecionado: esperado 'Unstake', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Unstake fica selecionado.')
    # <ACTION> Preencher Moeda com BTC, Quantidade com 0.4, Preço com 200000.00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BTC, quantidade 0.4, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "", "0.4", "200000.00", "0", "BTC", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "", "0.4", "200000.00", "0", "BTC", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', '', '0.4', '200000.00', '0', 'BTC', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BTC, quantidade 0.4, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 1 BTC, stake de 0 BTC e custo de R$ 200.000,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 1, f"Estoque de BTC (Refinado): esperado 1, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["StakeDe¨BTC"], 8) == 0, f"Stake de BTC (Refinado): esperado 0, observado {round(refinado['StakeDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 200000, f"Custo de BTC (Refinado): esperado 200000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert estado["estoque"] == [('BTC', '1.00000000')], f"Tabela de estoque visível: esperado [('BTC', '1.00000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 1 BTC, stake de 0 BTC e custo de R$ 200.000,00.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_hold_unhold(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>
    crud.abrir_edicao_cripto(harness)
    estado = crud.estado_edicao(window)
    assert estado["pagina"] == "EdicaoNegociacoesCripto", f"Página: esperado 'EdicaoNegociacoesCripto', observado {estado['pagina']!r}"
    assert estado["corretora"] == "Binance", f"Corretora selecionada: esperado 'Binance', observado {estado['corretora']!r}"
    logger.info('[OK] Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada.')
    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPCriptomoedas"), "Button_AlterarOPCriptomoedas"
    crud.clicar(window, qtbot, "Button_AlterarOPCriptomoedas", harness.for_visual_check)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosCripto", f"Página: esperado 'RegistrosCripto', observado {estado['pagina']!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "VAZIO", "0", "0", "0", "VAZIO", "0", " ")], f"Linhas da tabela de operações: esperado [('00-00-0000 00:00:00', 'VAZIO', 'VAZIO', '0', '0', '0', 'VAZIO', '0', ' ')], observado {estado['linhas']!r}"
    assert estado["estoque"] == [], f"Tabela de estoque visível: esperado [], observado {estado['estoque']!r}"
    logger.info('[OK] Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo Depósito fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Deposito"), "Button_Deposito"
    crud.clicar(window, qtbot, "Button_Deposito", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Depósito", f"Tipo da operação selecionado: esperado 'Depósito', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Depósito fica selecionado.')
    # <ACTION> Preencher Moeda com BTC, Quantidade com 1, Preço com 200000.00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BTC, quantidade 1, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "", "1", "200000.00", "0", "BTC", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "", "1", "200000.00", "0", "BTC", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', '', '1', '200000.00', '0', 'BTC', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BTC, quantidade 1, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 1 BTC e custo de R$ 200.000,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 1, f"Estoque de BTC (Refinado): esperado 1, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 200000, f"Custo de BTC (Refinado): esperado 200000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 200000, f"Preço médio de BTC (Refinado): esperado 200000, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert estado["estoque"] == [('BTC', '1.00000000')], f"Tabela de estoque visível: esperado [('BTC', '1.00000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 1 BTC e custo de R$ 200.000,00.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo hold </ACTION>
    # <RESULT> Tipo Hold fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Hold"), "Button_Hold"
    crud.clicar(window, qtbot, "Button_Hold", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Hold", f"Tipo da operação selecionado: esperado 'Hold', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Hold fica selecionado.')
    # <ACTION> Preencher Moeda com BTC, Quantidade com 0.3, Preço com 200000.00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BTC, quantidade 0.3, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "", "0.3", "200000.00", "0", "BTC", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "", "0.3", "200000.00", "0", "BTC", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', '', '0.3', '200000.00', '0', 'BTC', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BTC, quantidade 0.3, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,7 BTC, hold de 0,3 BTC e custo de R$ 200.000,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 0.7, f"Estoque de BTC (Refinado): esperado 0.7, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["HoldDe¨BTC"], 8) == 0.3, f"Hold de BTC (Refinado): esperado 0.3, observado {round(refinado['HoldDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 200000, f"Custo de BTC (Refinado): esperado 200000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert estado["estoque"] == [('BTC', '1.00000000')], f"Tabela de estoque visível: esperado [('BTC', '1.00000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 0,7 BTC, hold de 0,3 BTC e custo de R$ 200.000,00.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/7, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/7 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 7, 10, 0)
    assert data_hora == ("2026/1/7", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/7', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/7 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo unhold </ACTION>
    # <RESULT> Tipo Unhold fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Unhold"), "Button_Unhold"
    crud.clicar(window, qtbot, "Button_Unhold", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Unhold", f"Tipo da operação selecionado: esperado 'Unhold', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Unhold fica selecionado.')
    # <ACTION> Preencher Moeda com BTC, Quantidade com 0.3, Preço com 200000.00, Taxa com 0, Moeda da taxa com BTC e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BTC, quantidade 0.3, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "", "0.3", "200000.00", "0", "BTC", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "", "0.3", "200000.00", "0", "BTC", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', '', '0.3', '200000.00', '0', 'BTC', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BTC, quantidade 0.3, preço 200000.00, taxa 0, moeda da taxa BTC e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 1 BTC, hold de 0 BTC e custo de R$ 200.000,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 1, f"Estoque de BTC (Refinado): esperado 1, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["HoldDe¨BTC"], 8) == 0, f"Hold de BTC (Refinado): esperado 0, observado {round(refinado['HoldDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 200000, f"Custo de BTC (Refinado): esperado 200000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert estado["estoque"] == [('BTC', '1.00000000')], f"Tabela de estoque visível: esperado [('BTC', '1.00000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 1 BTC, hold de 0 BTC e custo de R$ 200.000,00.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_alterar_preco_compra(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>
    crud.abrir_edicao_cripto(harness)
    estado = crud.estado_edicao(window)
    assert estado["pagina"] == "EdicaoNegociacoesCripto", f"Página: esperado 'EdicaoNegociacoesCripto', observado {estado['pagina']!r}"
    assert estado["corretora"] == "Binance", f"Corretora selecionada: esperado 'Binance', observado {estado['corretora']!r}"
    logger.info('[OK] Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada.')
    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPCriptomoedas"), "Button_AlterarOPCriptomoedas"
    crud.clicar(window, qtbot, "Button_AlterarOPCriptomoedas", harness.for_visual_check)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosCripto", f"Página: esperado 'RegistrosCripto', observado {estado['pagina']!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "VAZIO", "0", "0", "0", "VAZIO", "0", " ")], f"Linhas da tabela de operações: esperado [('00-00-0000 00:00:00', 'VAZIO', 'VAZIO', '0', '0', '0', 'VAZIO', '0', ' ')], observado {estado['linhas']!r}"
    assert estado["estoque"] == [], f"Tabela de estoque visível: esperado [], observado {estado['estoque']!r}"
    logger.info('[OK] Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo Depósito fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Deposito"), "Button_Deposito"
    crud.clicar(window, qtbot, "Button_Deposito", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Depósito", f"Tipo da operação selecionado: esperado 'Depósito', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Depósito fica selecionado.')
    # <ACTION> Preencher Moeda com BRL, Quantidade com 10000, Preço com 1, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BRL", "", "10000", "1", "0", "BRL", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BRL", "", "10000", "1", "0", "BRL", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BRL', '', '10000', '1', '0', 'BRL', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 10.000 BRL e custo de R$ 10.000,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BRL"], 8) == 10000, f"Estoque de BRL (Refinado): esperado 10000, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 10000, f"Custo de BRL (Refinado): esperado 10000, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BRL"], 8) == 1, f"Preço médio de BRL (Refinado): esperado 1, observado {round(refinado['PreçoMédioDe¨BRL'], 8)!r}"
    assert estado["estoque"] == [('BRL', '10000.00000000')], f"Tabela de estoque visível: esperado [('BRL', '10000.00000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 10.000 BRL e custo de R$ 10.000,00.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Compra", f"Tipo da operação selecionado: esperado 'Compra', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0.5, Preço com 10000.00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0.5, preço 10000.00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "BRL", "0.5", "10000.00", "0", "BRL", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "BRL", "0.5", "10000.00", "0", "BRL", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', 'BRL', '0.5', '10000.00', '0', 'BRL', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram par BTC/BRL, quantidade 0.5, preço 10000.00, taxa 0, moeda da taxa BRL e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 0.5, f"Estoque de BTC (Refinado): esperado 0.5, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 5000, f"Custo de BTC (Refinado): esperado 5000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 10000, f"Preço médio de BTC (Refinado): esperado 10000, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert round(refinado["EstoqueDe¨BRL"], 8) == 5000, f"Estoque de BRL (Refinado): esperado 5000, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 5000, f"Custo de BRL (Refinado): esperado 5000, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BRL"], 8) == 1, f"Preço médio de BRL (Refinado): esperado 1, observado {round(refinado['PreçoMédioDe¨BRL'], 8)!r}"
    assert estado["estoque"] == [('BRL', '5000.00000000'), ('BTC', '0.50000000')], f"Tabela de estoque visível: esperado [('BRL', '5000.00000000'), ('BTC', '0.50000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda.')
    # <ACTION> Selecionar a linha da compra de 0,5 BTC/BRL a R$ 10.000,00 na tabela de operações </ACTION>
    # <RESULT> Linha da compra fica selecionada e os botões Alterar operação e Deletar operação estão clicáveis </RESULT>
    selecionadas = crud.selecionar_linha(window, qtbot, 0, harness.for_visual_check)
    assert selecionadas == [0], f"Linhas selecionadas para deletar: esperado [0], observado {selecionadas!r}"
    assert nav.is_clickable(window, "Button_AlterarOperacao"), "Button_AlterarOperacao"
    assert nav.is_clickable(window, "Button_DeletarOperacao"), "Button_DeletarOperacao"
    logger.info('[OK] Linha da compra fica selecionada e os botões Alterar operação e Deletar operação estão clicáveis.')
    # <ACTION> Clicar em Alterar operação em RegistrosCripto </ACTION>
    # <RESULT> Página AlterarOperacaoCripto abre mostrando Alteração na operação 1 de 1, com par BTC/BRL, quantidade 0.50000000 e preço 10000.00000000 </RESULT>
    crud.clicar(window, qtbot, "Button_AlterarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "AlterarOperacaoCripto", f"Página atual: esperado 'AlterarOperacaoCripto', observado {nav.page_name(window)!r}"
    assert crud.texto_rotulo(window, "Label_Msg1") == "Alteração na operação 1 de 1", f"Rótulo Label_Msg1: esperado 'Alteração na operação 1 de 1', observado {crud.texto_rotulo(window, 'Label_Msg1')!r}"
    formulario = crud.estado_formulario(window)
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"]) == ("BTC", "BRL", "0.50000000", "10000.00000000"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço): esperado ('BTC', 'BRL', '0.50000000', '10000.00000000'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'])!r}"
    logger.info('[OK] Página AlterarOperacaoCripto abre mostrando Alteração na operação 1 de 1, com par BTC/BRL, quantidade 0.50000000 e preço 10000.00000000.')
    # <ACTION> Alterar o campo Preço de 10000.00000000 para 12000.00 </ACTION>
    # <RESULT> Campo Preço mostra 12000.00 e os demais campos ficam inalterados </RESULT>
    formulario = crud.alterar_preco(window, "12000.00")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"]) == ("BTC", "BRL", "0.50000000", "12000.00"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço): esperado ('BTC', 'BRL', '0.50000000', '12000.00'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'])!r}"
    logger.info('[OK] Campo Preço mostra 12000.00 e os demais campos ficam inalterados.')
    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Volta para RegistrosCripto sem aviso de erro.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e 4.000 BRL, custo de R$ 6.000,00 em BTC e R$ 4.000,00 em BRL, preço médio de R$ 12.000,00 por BTC e de R$ 1,00 por BRL </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 0.5, f"Estoque de BTC (Refinado): esperado 0.5, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 6000, f"Custo de BTC (Refinado): esperado 6000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 12000, f"Preço médio de BTC (Refinado): esperado 12000, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert round(refinado["EstoqueDe¨BRL"], 8) == 4000, f"Estoque de BRL (Refinado): esperado 4000, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 4000, f"Custo de BRL (Refinado): esperado 4000, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BRL"], 8) == 1, f"Preço médio de BRL (Refinado): esperado 1, observado {round(refinado['PreçoMédioDe¨BRL'], 8)!r}"
    assert estado["estoque"] == [('BRL', '4000.00000000'), ('BTC', '0.50000000')], f"Tabela de estoque visível: esperado [('BRL', '4000.00000000'), ('BTC', '0.50000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 0,5 BTC e 4.000 BRL, custo de R$ 6.000,00 em BTC e R$ 4.000,00 em BRL, preço médio de R$ 12.000,00 por BTC e de R$ 1,00 por BRL.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_deletar_compra(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>
    crud.abrir_edicao_cripto(harness)
    estado = crud.estado_edicao(window)
    assert estado["pagina"] == "EdicaoNegociacoesCripto", f"Página: esperado 'EdicaoNegociacoesCripto', observado {estado['pagina']!r}"
    assert estado["corretora"] == "Binance", f"Corretora selecionada: esperado 'Binance', observado {estado['corretora']!r}"
    logger.info('[OK] Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada.')
    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPCriptomoedas"), "Button_AlterarOPCriptomoedas"
    crud.clicar(window, qtbot, "Button_AlterarOPCriptomoedas", harness.for_visual_check)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosCripto", f"Página: esperado 'RegistrosCripto', observado {estado['pagina']!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "VAZIO", "0", "0", "0", "VAZIO", "0", " ")], f"Linhas da tabela de operações: esperado [('00-00-0000 00:00:00', 'VAZIO', 'VAZIO', '0', '0', '0', 'VAZIO', '0', ' ')], observado {estado['linhas']!r}"
    assert estado["estoque"] == [], f"Tabela de estoque visível: esperado [], observado {estado['estoque']!r}"
    logger.info('[OK] Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo Depósito fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Deposito"), "Button_Deposito"
    crud.clicar(window, qtbot, "Button_Deposito", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Depósito", f"Tipo da operação selecionado: esperado 'Depósito', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Depósito fica selecionado.')
    # <ACTION> Preencher Moeda com BRL, Quantidade com 10000, Preço com 1, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BRL", "", "10000", "1", "0", "BRL", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BRL", "", "10000", "1", "0", "BRL", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BRL', '', '10000', '1', '0', 'BRL', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 10.000 BRL e custo de R$ 10.000,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BRL"], 8) == 10000, f"Estoque de BRL (Refinado): esperado 10000, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 10000, f"Custo de BRL (Refinado): esperado 10000, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BRL"], 8) == 1, f"Preço médio de BRL (Refinado): esperado 1, observado {round(refinado['PreçoMédioDe¨BRL'], 8)!r}"
    assert estado["estoque"] == [('BRL', '10000.00000000')], f"Tabela de estoque visível: esperado [('BRL', '10000.00000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 10.000 BRL e custo de R$ 10.000,00.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Compra", f"Tipo da operação selecionado: esperado 'Compra', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0.5, Preço com 10000.00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0.5, preço 10000.00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "BRL", "0.5", "10000.00", "0", "BRL", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "BRL", "0.5", "10000.00", "0", "BRL", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', 'BRL', '0.5', '10000.00', '0', 'BRL', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram par BTC/BRL, quantidade 0.5, preço 10000.00, taxa 0, moeda da taxa BRL e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 0.5, f"Estoque de BTC (Refinado): esperado 0.5, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 5000, f"Custo de BTC (Refinado): esperado 5000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 10000, f"Preço médio de BTC (Refinado): esperado 10000, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert round(refinado["EstoqueDe¨BRL"], 8) == 5000, f"Estoque de BRL (Refinado): esperado 5000, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 5000, f"Custo de BRL (Refinado): esperado 5000, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BRL"], 8) == 1, f"Preço médio de BRL (Refinado): esperado 1, observado {round(refinado['PreçoMédioDe¨BRL'], 8)!r}"
    assert estado["estoque"] == [('BRL', '5000.00000000'), ('BTC', '0.50000000')], f"Tabela de estoque visível: esperado [('BRL', '5000.00000000'), ('BTC', '0.50000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/7, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/7 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 7, 10, 0)
    assert data_hora == ("2026/1/7", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/7', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/7 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Compra", f"Tipo da operação selecionado: esperado 'Compra', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0.25, Preço com 12000.00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0.25, preço 12000.00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "BRL", "0.25", "12000.00", "0", "BRL", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "BRL", "0.25", "12000.00", "0", "BRL", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', 'BRL', '0.25', '12000.00', '0', 'BRL', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram par BTC/BRL, quantidade 0.25, preço 12000.00, taxa 0, moeda da taxa BRL e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,75 BTC e 2.000 BRL, custo de R$ 8.000,00 em BTC e R$ 2.000,00 em BRL, preço médio de aproximadamente R$ 10.666,66666667 por BTC </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 0.75, f"Estoque de BTC (Refinado): esperado 0.75, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 8000, f"Custo de BTC (Refinado): esperado 8000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 10666.66666667, f"Preço médio de BTC (Refinado): esperado 10666.66666667, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert round(refinado["EstoqueDe¨BRL"], 8) == 2000, f"Estoque de BRL (Refinado): esperado 2000, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 2000, f"Custo de BRL (Refinado): esperado 2000, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert estado["estoque"] == [('BRL', '2000.00000000'), ('BTC', '0.75000000')], f"Tabela de estoque visível: esperado [('BRL', '2000.00000000'), ('BTC', '0.75000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 0,75 BTC e 2.000 BRL, custo de R$ 8.000,00 em BTC e R$ 2.000,00 em BRL, preço médio de aproximadamente R$ 10.666,66666667 por BTC.')
    # <ACTION> Selecionar a linha da segunda compra de 0,25 BTC/BRL a R$ 12.000,00 na tabela de operações </ACTION>
    # <RESULT> Linha da segunda compra de 0,25 BTC/BRL a R$ 12.000,00 fica selecionada e os botões Alterar operação e Deletar operação estão clicáveis </RESULT>
    selecionadas = crud.selecionar_linha(window, qtbot, 0, harness.for_visual_check)
    assert selecionadas == [0], f"Linhas selecionadas para deletar: esperado [0], observado {selecionadas!r}"
    assert nav.is_clickable(window, "Button_AlterarOperacao"), "Button_AlterarOperacao"
    assert nav.is_clickable(window, "Button_DeletarOperacao"), "Button_DeletarOperacao"
    logger.info('[OK] Linha da segunda compra de 0,25 BTC/BRL a R$ 12.000,00 fica selecionada e os botões Alterar operação e Deletar operação estão clicáveis.')
    # <ACTION> Clicar em Deletar operação em RegistrosCripto </ACTION>
    # <RESULT> Página DeletarOperacaoCripto abre mostrando somente a segunda compra de 0,25 BTC/BRL a R$ 12.000,00 selecionada para ser deletada </RESULT>
    crud.clicar(window, qtbot, "Button_DeletarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "DeletarOperacaoCripto", f"Página atual: esperado 'DeletarOperacaoCripto', observado {nav.page_name(window)!r}"
    assert len(crud.estado_selecionadas(window)) == 1, f"Quantidade de linhas selecionadas: esperado 1, observado {len(crud.estado_selecionadas(window))!r}"
    logger.info('[OK] Página DeletarOperacaoCripto abre mostrando somente a segunda compra de 0,25 BTC/BRL a R$ 12.000,00 selecionada para ser deletada.')
    # <ACTION> Clicar em Deletar operações </ACTION>
    # <RESULT> Volta para RegistrosCripto sem aviso de erro </RESULT>
    assert nav.is_clickable(window, "Button_DeletarOperacoes"), "Button_DeletarOperacoes"
    crud.clicar(window, qtbot, "Button_DeletarOperacoes", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Volta para RegistrosCripto sem aviso de erro.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda e preço médio de R$ 10.000,00 por BTC </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 0.5, f"Estoque de BTC (Refinado): esperado 0.5, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 5000, f"Custo de BTC (Refinado): esperado 5000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 10000, f"Preço médio de BTC (Refinado): esperado 10000, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert round(refinado["EstoqueDe¨BRL"], 8) == 5000, f"Estoque de BRL (Refinado): esperado 5000, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 5000, f"Custo de BRL (Refinado): esperado 5000, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BRL"], 8) == 1, f"Preço médio de BRL (Refinado): esperado 1, observado {round(refinado['PreçoMédioDe¨BRL'], 8)!r}"
    assert estado["estoque"] == [('BRL', '5000.00000000'), ('BTC', '0.50000000')], f"Tabela de estoque visível: esperado [('BRL', '5000.00000000'), ('BTC', '0.50000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda e preço médio de R$ 10.000,00 por BTC.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_deletar_deposito_que_sustenta_compra(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>
    crud.abrir_edicao_cripto(harness)
    estado = crud.estado_edicao(window)
    assert estado["pagina"] == "EdicaoNegociacoesCripto", f"Página: esperado 'EdicaoNegociacoesCripto', observado {estado['pagina']!r}"
    assert estado["corretora"] == "Binance", f"Corretora selecionada: esperado 'Binance', observado {estado['corretora']!r}"
    logger.info('[OK] Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada.')
    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPCriptomoedas"), "Button_AlterarOPCriptomoedas"
    crud.clicar(window, qtbot, "Button_AlterarOPCriptomoedas", harness.for_visual_check)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosCripto", f"Página: esperado 'RegistrosCripto', observado {estado['pagina']!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "VAZIO", "0", "0", "0", "VAZIO", "0", " ")], f"Linhas da tabela de operações: esperado [('00-00-0000 00:00:00', 'VAZIO', 'VAZIO', '0', '0', '0', 'VAZIO', '0', ' ')], observado {estado['linhas']!r}"
    assert estado["estoque"] == [], f"Tabela de estoque visível: esperado [], observado {estado['estoque']!r}"
    logger.info('[OK] Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo Depósito fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Deposito"), "Button_Deposito"
    crud.clicar(window, qtbot, "Button_Deposito", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Depósito", f"Tipo da operação selecionado: esperado 'Depósito', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Depósito fica selecionado.')
    # <ACTION> Preencher Moeda com BRL, Quantidade com 10000, Preço com 1, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BRL", "", "10000", "1", "0", "BRL", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BRL", "", "10000", "1", "0", "BRL", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BRL', '', '10000', '1', '0', 'BRL', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 10.000 BRL e custo de R$ 10.000,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BRL"], 8) == 10000, f"Estoque de BRL (Refinado): esperado 10000, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 10000, f"Custo de BRL (Refinado): esperado 10000, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BRL"], 8) == 1, f"Preço médio de BRL (Refinado): esperado 1, observado {round(refinado['PreçoMédioDe¨BRL'], 8)!r}"
    assert estado["estoque"] == [('BRL', '10000.00000000')], f"Tabela de estoque visível: esperado [('BRL', '10000.00000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 10.000 BRL e custo de R$ 10.000,00.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Compra", f"Tipo da operação selecionado: esperado 'Compra', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0.5, Preço com 10000.00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0.5, preço 10000.00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "BRL", "0.5", "10000.00", "0", "BRL", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "BRL", "0.5", "10000.00", "0", "BRL", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', 'BRL', '0.5', '10000.00', '0', 'BRL', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram par BTC/BRL, quantidade 0.5, preço 10000.00, taxa 0, moeda da taxa BRL e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 0.5, f"Estoque de BTC (Refinado): esperado 0.5, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 5000, f"Custo de BTC (Refinado): esperado 5000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 10000, f"Preço médio de BTC (Refinado): esperado 10000, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert round(refinado["EstoqueDe¨BRL"], 8) == 5000, f"Estoque de BRL (Refinado): esperado 5000, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 5000, f"Custo de BRL (Refinado): esperado 5000, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BRL"], 8) == 1, f"Preço médio de BRL (Refinado): esperado 1, observado {round(refinado['PreçoMédioDe¨BRL'], 8)!r}"
    assert estado["estoque"] == [('BRL', '5000.00000000'), ('BTC', '0.50000000')], f"Tabela de estoque visível: esperado [('BRL', '5000.00000000'), ('BTC', '0.50000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda.')
    # <ACTION> Selecionar a linha do depósito de 10.000 BRL na tabela de operações </ACTION>
    # <RESULT> Linha do depósito de 10.000 BRL fica selecionada e os botões Alterar operação e Deletar operação estão clicáveis </RESULT>
    selecionadas = crud.selecionar_linha(window, qtbot, 1, harness.for_visual_check)
    assert selecionadas == [1], f"Linhas selecionadas para deletar: esperado [1], observado {selecionadas!r}"
    assert nav.is_clickable(window, "Button_AlterarOperacao"), "Button_AlterarOperacao"
    assert nav.is_clickable(window, "Button_DeletarOperacao"), "Button_DeletarOperacao"
    logger.info('[OK] Linha do depósito de 10.000 BRL fica selecionada e os botões Alterar operação e Deletar operação estão clicáveis.')
    # <ACTION> Clicar em Deletar operação em RegistrosCripto </ACTION>
    # <RESULT> Página DeletarOperacaoCripto abre mostrando somente o depósito de 10.000 BRL selecionada para ser deletada </RESULT>
    crud.clicar(window, qtbot, "Button_DeletarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "DeletarOperacaoCripto", f"Página atual: esperado 'DeletarOperacaoCripto', observado {nav.page_name(window)!r}"
    assert len(crud.estado_selecionadas(window)) == 1, f"Quantidade de linhas selecionadas: esperado 1, observado {len(crud.estado_selecionadas(window))!r}"
    logger.info('[OK] Página DeletarOperacaoCripto abre mostrando somente o depósito de 10.000 BRL selecionada para ser deletada.')
    # <ACTION> Clicar em Deletar operações </ACTION>
    # <RESULT> Aviso "A primeira operação deve ser do tipo DEPÓSITO ou DROP." aparece e volta para RegistrosCripto </RESULT>
    assert nav.is_clickable(window, "Button_DeletarOperacoes"), "Button_DeletarOperacoes"
    crud.clicar(window, qtbot, "Button_DeletarOperacoes", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [("about", "Aviso", "A primeira operação deve ser do tipo DEPÓSITO ou DROP.")], f"Popups exibidos: esperado [('about', 'Aviso', 'A primeira operação deve ser do tipo DEPÓSITO ou DROP.')], observado {popups!r}"
    logger.info('[OK] Aviso "A primeira operação deve ser do tipo DEPÓSITO ou DROP." aparece e volta para RegistrosCripto.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e -5.000 BRL, custo de R$ 0,00 nas duas moedas e preço médio de R$ 0,00 por BTC </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 0.5, f"Estoque de BTC (Refinado): esperado 0.5, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 0, f"Custo de BTC (Refinado): esperado 0, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 0, f"Preço médio de BTC (Refinado): esperado 0, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert round(refinado["EstoqueDe¨BRL"], 8) == 0, f"Estoque de BRL (Refinado): esperado 0, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["HoldDe¨BRL"], 8) == -5000, f"Hold de BRL (Refinado): esperado -5000, observado {round(refinado['HoldDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 0, f"Custo de BRL (Refinado): esperado 0, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BRL"], 8) == 0, f"Preço médio de BRL (Refinado): esperado 0, observado {round(refinado['PreçoMédioDe¨BRL'], 8)!r}"
    assert estado["estoque"] == [('BRL', '-5000.00000000'), ('BTC', '0.50000000')], f"Tabela de estoque visível: esperado [('BRL', '-5000.00000000'), ('BTC', '0.50000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 0,5 BTC e -5.000 BRL, custo de R$ 0,00 nas duas moedas e preço médio de R$ 0,00 por BTC.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_venda_maior_que_estoque(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>
    crud.abrir_edicao_cripto(harness)
    estado = crud.estado_edicao(window)
    assert estado["pagina"] == "EdicaoNegociacoesCripto", f"Página: esperado 'EdicaoNegociacoesCripto', observado {estado['pagina']!r}"
    assert estado["corretora"] == "Binance", f"Corretora selecionada: esperado 'Binance', observado {estado['corretora']!r}"
    logger.info('[OK] Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada.')
    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPCriptomoedas"), "Button_AlterarOPCriptomoedas"
    crud.clicar(window, qtbot, "Button_AlterarOPCriptomoedas", harness.for_visual_check)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosCripto", f"Página: esperado 'RegistrosCripto', observado {estado['pagina']!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "VAZIO", "0", "0", "0", "VAZIO", "0", " ")], f"Linhas da tabela de operações: esperado [('00-00-0000 00:00:00', 'VAZIO', 'VAZIO', '0', '0', '0', 'VAZIO', '0', ' ')], observado {estado['linhas']!r}"
    assert estado["estoque"] == [], f"Tabela de estoque visível: esperado [], observado {estado['estoque']!r}"
    logger.info('[OK] Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/5, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 5, 10, 0)
    assert data_hora == ("2026/1/5", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/5', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/5 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo depósito </ACTION>
    # <RESULT> Tipo Depósito fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Deposito"), "Button_Deposito"
    crud.clicar(window, qtbot, "Button_Deposito", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Depósito", f"Tipo da operação selecionado: esperado 'Depósito', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Depósito fica selecionado.')
    # <ACTION> Preencher Moeda com BRL, Quantidade com 10000, Preço com 1, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram moeda BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BRL", "", "10000", "1", "0", "BRL", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BRL", "", "10000", "1", "0", "BRL", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BRL', '', '10000', '1', '0', 'BRL', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram moeda BRL, quantidade 10000, preço 1, taxa 0, moeda da taxa BRL e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 10.000 BRL e custo de R$ 10.000,00 </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BRL"], 8) == 10000, f"Estoque de BRL (Refinado): esperado 10000, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 10000, f"Custo de BRL (Refinado): esperado 10000, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BRL"], 8) == 1, f"Preço médio de BRL (Refinado): esperado 1, observado {round(refinado['PreçoMédioDe¨BRL'], 8)!r}"
    assert estado["estoque"] == [('BRL', '10000.00000000')], f"Tabela de estoque visível: esperado [('BRL', '10000.00000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 10.000 BRL e custo de R$ 10.000,00.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/6, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 6, 10, 0)
    assert data_hora == ("2026/1/6", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/6', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/6 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Compra", f"Tipo da operação selecionado: esperado 'Compra', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0.5, Preço com 10000.00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0.5, preço 10000.00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "BRL", "0.5", "10000.00", "0", "BRL", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "BRL", "0.5", "10000.00", "0", "BRL", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', 'BRL', '0.5', '10000.00', '0', 'BRL', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram par BTC/BRL, quantidade 0.5, preço 10000.00, taxa 0, moeda da taxa BRL e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada sem aviso de erro e página RegistrosCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Operação registrada sem aviso de erro e página RegistrosCripto abre.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == 0.5, f"Estoque de BTC (Refinado): esperado 0.5, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == 5000, f"Custo de BTC (Refinado): esperado 5000, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 10000, f"Preço médio de BTC (Refinado): esperado 10000, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert round(refinado["EstoqueDe¨BRL"], 8) == 5000, f"Estoque de BRL (Refinado): esperado 5000, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 5000, f"Custo de BRL (Refinado): esperado 5000, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BRL"], 8) == 1, f"Preço médio de BRL (Refinado): esperado 1, observado {round(refinado['PreçoMédioDe¨BRL'], 8)!r}"
    assert estado["estoque"] == [('BRL', '5000.00000000'), ('BTC', '0.50000000')], f"Tabela de estoque visível: esperado [('BRL', '5000.00000000'), ('BTC', '0.50000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é 0,5 BTC e 5.000 BRL, custo de R$ 5.000,00 em cada moeda.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Abrir o calendário e selecionar a data 2026/1/7, e abrir o relógio e selecionar a hora 10:00:00 </ACTION>
    # <RESULT> Botão de calendário mostra 2026/1/7 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.selecionar_data_hora(harness, 2026, 1, 7, 10, 0)
    assert data_hora == ("2026/1/7", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2026/1/7', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2026/1/7 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo venda </ACTION>
    # <RESULT> Tipo Venda fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Venda"), "Button_Venda"
    crud.clicar(window, qtbot, "Button_Venda", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Venda", f"Tipo da operação selecionado: esperado 'Venda', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Venda fica selecionado.')
    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0.75, Preço com 12000.00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0.75, preço 12000.00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "BRL", "0.75", "12000.00", "0", "BRL", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "BRL", "0.75", "12000.00", "0", "BRL", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', 'BRL', '0.75', '12000.00', '0', 'BRL', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram par BTC/BRL, quantidade 0.75, preço 12000.00, taxa 0, moeda da taxa BRL e conversão 1.')
    # <ACTION> Clicar em Registrar operação e voltar para RegistrosCripto </ACTION>
    # <RESULT> Operação registrada e aviso "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!" aparece ao abrir RegistrosCripto </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    crud.voltar(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto", f"Página atual: esperado 'RegistrosCripto', observado {nav.page_name(window)!r}"
    assert popups == [("about", "Aviso", "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!")], f"Popups exibidos: esperado [('about', 'Aviso', 'ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!')], observado {popups!r}"
    logger.info('[OK] Operação registrada e aviso "ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!" aparece ao abrir RegistrosCripto.')
    # <ACTION> Conferir a tabela de estoque em RegistrosCripto </ACTION>
    # <RESULT> Estoque é -0,25 BTC e 14.000 BRL, custo de -R$ 2.500,00 em BTC e R$ 12.500,00 em BRL, preço médio de R$ 0,00 por BTC e de aproximadamente R$ 0,89285714 por BRL </RESULT>
    estado = crud.estado_registros(window)
    refinado = crud.refinado(window)
    assert round(refinado["EstoqueDe¨BTC"], 8) == -0.25, f"Estoque de BTC (Refinado): esperado -0.25, observado {round(refinado['EstoqueDe¨BTC'], 8)!r}"
    assert round(refinado["CustoDe¨BTC"], 8) == -2500, f"Custo de BTC (Refinado): esperado -2500, observado {round(refinado['CustoDe¨BTC'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BTC"], 8) == 0, f"Preço médio de BTC (Refinado): esperado 0, observado {round(refinado['PreçoMédioDe¨BTC'], 8)!r}"
    assert round(refinado["EstoqueDe¨BRL"], 8) == 14000, f"Estoque de BRL (Refinado): esperado 14000, observado {round(refinado['EstoqueDe¨BRL'], 8)!r}"
    assert round(refinado["CustoDe¨BRL"], 8) == 12500, f"Custo de BRL (Refinado): esperado 12500, observado {round(refinado['CustoDe¨BRL'], 8)!r}"
    assert round(refinado["PreçoMédioDe¨BRL"], 8) == 0.89285714, f"Preço médio de BRL (Refinado): esperado 0.89285714, observado {round(refinado['PreçoMédioDe¨BRL'], 8)!r}"
    assert estado["estoque"] == [('BRL', '14000.00000000'), ('BTC', '-0.25000000')], f"Tabela de estoque visível: esperado [('BRL', '14000.00000000'), ('BTC', '-0.25000000')], observado {estado['estoque']!r}"
    logger.info('[OK] Estoque é -0,25 BTC e 14.000 BRL, custo de -R$ 2.500,00 em BTC e R$ 12.500,00 em BRL, preço médio de R$ 0,00 por BTC e de aproximadamente R$ 0,89285714 por BRL.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_compra_data_futura(harness, assure_account_exists, login, monkeypatch):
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
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home e depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada </RESULT>
    crud.abrir_edicao_cripto(harness)
    estado = crud.estado_edicao(window)
    assert estado["pagina"] == "EdicaoNegociacoesCripto", f"Página: esperado 'EdicaoNegociacoesCripto', observado {estado['pagina']!r}"
    assert estado["corretora"] == "Binance", f"Corretora selecionada: esperado 'Binance', observado {estado['corretora']!r}"
    logger.info('[OK] Página EdicaoNegociacoesCripto abre, com a corretora de criptomoedas selecionada.')
    # <ACTION> Clicar em Registros em EdicaoNegociacoesCripto </ACTION>
    # <RESULT> Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPCriptomoedas"), "Button_AlterarOPCriptomoedas"
    crud.clicar(window, qtbot, "Button_AlterarOPCriptomoedas", harness.for_visual_check)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosCripto", f"Página: esperado 'RegistrosCripto', observado {estado['pagina']!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "VAZIO", "0", "0", "0", "VAZIO", "0", " ")], f"Linhas da tabela de operações: esperado [('00-00-0000 00:00:00', 'VAZIO', 'VAZIO', '0', '0', '0', 'VAZIO', '0', ' ')], observado {estado['linhas']!r}"
    assert estado["estoque"] == [], f"Tabela de estoque visível: esperado [], observado {estado['estoque']!r}"
    logger.info('[OK] Página RegistrosCripto abre, tabela de operações vazia e tabela de estoque vazia.')
    # <ACTION> Clicar em Adicionar operação em RegistrosCripto </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto abre </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    crud.clicar(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    logger.info('[OK] Página InformarNovaOperacaoCripto abre.')
    # <ACTION> Definir a data futura 2099/1/1 e a hora 10:00:00, que o calendário não deixa selecionar </ACTION>
    # <RESULT> Botão de calendário mostra 2099/1/1 e botão de relógio mostra 10:00:00 </RESULT>
    data_hora = crud.definir_data_futura(window, 2099, 1, 1, 10, 0)
    assert data_hora == ("2099/1/1", "10:00:00"), f"Data e hora selecionadas (calendário, relógio): esperado ('2099/1/1', '10:00:00'), observado {data_hora!r}"
    logger.info('[OK] Botão de calendário mostra 2099/1/1 e botão de relógio mostra 10:00:00.')
    # <ACTION> Clicar no tipo COMPRA </ACTION>
    # <RESULT> Tipo Compra fica selecionado </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    crud.clicar(window, qtbot, "Button_Compra", harness.for_visual_check)
    assert crud.estado_formulario(window)["tipo"] == "Compra", f"Tipo da operação selecionado: esperado 'Compra', observado {crud.estado_formulario(window)['tipo']!r}"
    logger.info('[OK] Tipo Compra fica selecionado.')
    # <ACTION> Preencher Par com BTC/BRL, Quantidade com 0.5, Preço com 10000.00, Taxa com 0, Moeda da taxa com BRL e Conversão com 1 </ACTION>
    # <RESULT> Campos mostram par BTC/BRL, quantidade 0.5, preço 10000.00, taxa 0, moeda da taxa BRL e conversão 1 </RESULT>
    formulario = crud.preencher_campos(window, "BTC", "BRL", "0.5", "10000.00", "0", "BRL", "1")
    assert (formulario["par_esquerda"], formulario["par_direita"], formulario["qqt"], formulario["preco"], formulario["taxa"], formulario["moeda_taxa"], formulario["conversao"]) == ("BTC", "BRL", "0.5", "10000.00", "0", "BRL", "1"), f"Campos do formulário (par esquerdo, par direito, quantidade, preço, taxa, moeda da taxa, conversão): esperado ('BTC', 'BRL', '0.5', '10000.00', '0', 'BRL', '1'), observado {(formulario['par_esquerda'], formulario['par_direita'], formulario['qqt'], formulario['preco'], formulario['taxa'], formulario['moeda_taxa'], formulario['conversao'])!r}"
    logger.info('[OK] Campos mostram par BTC/BRL, quantidade 0.5, preço 10000.00, taxa 0, moeda da taxa BRL e conversão 1.')
    # <ACTION> Clicar em Registrar operação </ACTION>
    # <RESULT> Continua em InformarNovaOperacaoCripto e o rótulo de erro mostra "Data inválida." </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarOperacao"), "Button_RegistrarOperacao"
    crud.clicar(window, qtbot, "Button_RegistrarOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto", f"Página atual: esperado 'InformarNovaOperacaoCripto', observado {nav.page_name(window)!r}"
    assert crud.texto_rotulo(window, "Label_Erro1") == "Data inválida.\nTalvez já tenha uma operação nesse momento.", f"Rótulo Label_Erro1: esperado 'Data inválida.\nTalvez já tenha uma operação nesse momento.', observado {crud.texto_rotulo(window, 'Label_Erro1')!r}"
    logger.info('[OK] Continua em InformarNovaOperacaoCripto e o rótulo de erro mostra "Data inválida.".')
    # <ACTION> Clicar em voltar em InformarNovaOperacaoCripto </ACTION>
    # <RESULT> Volta para RegistrosCripto, tabela de operações continua vazia e 0 operações registradas </RESULT>
    crud.voltar(window, qtbot, harness.for_visual_check)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosCripto", f"Página: esperado 'RegistrosCripto', observado {estado['pagina']!r}"
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "VAZIO", "0", "0", "0", "VAZIO", "0", " ")], f"Linhas da tabela de operações: esperado [('00-00-0000 00:00:00', 'VAZIO', 'VAZIO', '0', '0', '0', 'VAZIO', '0', ' ')], observado {estado['linhas']!r}"
    assert estado["estoque"] == [], f"Tabela de estoque visível: esperado [], observado {estado['estoque']!r}"
    assert crud.operacoes_bruto(window) == [], f"Operações registradas no Bruto: esperado [], observado {crud.operacoes_bruto(window)!r}"
    assert popups == [], f"Popups exibidos: esperado [], observado {popups!r}"
    logger.info('[OK] Volta para RegistrosCripto, tabela de operações continua vazia e 0 operações registradas.')
