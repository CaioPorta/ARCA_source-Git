# -*- coding: utf-8 -*-
"""Helpers dos testes CRUD das tabelas de trade de Cripto.

Interações reais com a HMI verdadeira (cliques via qtbot, popup
de calendário e popup de relógio de verdade) e leitura do
estado resultante, sem misturar as fontes (split UI/DB):
Data, Par, Tipo, Preço, Qqt, Taxa, Moeda da taxa e Conversão
vêm só da UI (operacoes_bruto_ui, valores numéricos com até
8 casas depois da vírgula, '%.8f' de CreateTable_40_2), assim
como o estoque visível; o resto vem só do banco
(refinado_db: resultado, cotação, volume, custo e preço
médio por moeda, que a página não mostra). Nunca completar
um valor da UI a partir do banco. Sem asserts aqui: quem
confere o resultado é o teste.
"""
import datetime
import logging

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.constants import (BOTOES_TIPO_OPERACAO_CRIPTO,
                                  COLUNAS_BRUTO_CRIPTO_UI)
from tests.libs.crud_helpers import (clicar, definir_data_futura,
                                     selecionar_data, selecionar_hora,
                                     selecionar_hora_digitada,
                                     texto_rotulo)

def abrir_edicao_cripto(harness):
    """Seed Binance/BRL e Home -> Negociações -> Criptomoedas.

    BTC e BRL entram na tabela Cotações (cotação manual) para a
    primeira operação não disparar o aviso de nova moeda nem a
    busca online de cotação: o estado é o de uma conta que já
    conhece as duas moedas.
    """
    window, qtbot = harness.window, harness.qtbot
    window.DBManager.AddCorretora("Cripto", "Binance", "BRL")
    cotacoes, _ = window.DBManager.GetDataDB(
        "SELECT * FROM Cotações")
    conhecidas = {linha[2] for linha in cotacoes}
    for moeda in ("BTC", "BRL"):
        if moeda not in conhecidas:
            window.DBManager.AddRowInCurrentDB(
                "Cotações", [("Modo", "Manual"),
                             ("DataDeAtualização",
                              "2026-01-01 10:00:00"),
                             ("Ativo", moeda),
                             ("Cotação", 1.0)])
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Criptomoedas_page(window, qtbot,
                                   harness.for_visual_check)


def estado_edicao(window):
    """Página e corretora selecionada na edição de Cripto."""
    return {
        "pagina": nav.page_name(window),
        "corretora": window.ComboBox_Corretoras.currentText(),
    }


def _linhas(tabela):
    linhas = []
    for linha in range(tabela.rowCount()):
        linhas.append(tuple(
            tabela.item(linha, coluna).text()
            for coluna in range(tabela.columnCount())))
    return linhas


def estado_registros(window):
    """Página, corretora, operações e estoque visíveis."""
    return {
        "pagina": nav.page_name(window),
        "corretora": window.ComboBox_Corretoras.currentText(),
        "linhas": _linhas(window.Table_Operacoes_Realizadas),
        "estoque": _linhas(window.Table_Estoque),
    }


def estado_selecionadas(window):
    """Linhas da tabela de operações selecionadas (alterar/deletar)."""
    return _linhas(window.Table_Operacoes_Selecionadas)


def estado_formulario(window):
    """Tipo selecionado e campos do formulário de operação."""
    return {
        "tipo": window.TipoDeOperacao,
        "par_esquerda": window.TextBox_Par_Esquerda.text(),
        "par_direita": window.TextBox_Par_Direita.text(),
        "qqt": window.TextBox_Qqt.text(),
        "preco": window.TextBox_Preco.text(),
        "taxa": window.TextBox_Taxa.text(),
        "moeda_taxa": window.TextBox_MoedaDaTaxa.text(),
        "conversao": window.TextBox_Conversao.text(),
        "obs": window.TextBox_Obs.text(),
    }


def preencher_campos(window, par_esquerda, par_direita, qqt, preco,
                     taxa, moeda_taxa, conversao):
    window.TextBox_Par_Esquerda.setText(par_esquerda)
    window.TextBox_Par_Direita.setText(par_direita)
    window.TextBox_Qqt.setText(qqt)
    window.TextBox_Preco.setText(preco)
    window.TextBox_Taxa.setText(taxa)
    window.TextBox_MoedaDaTaxa.setText(moeda_taxa)
    window.TextBox_Conversao.setText(conversao)
    QApplication.instance().processEvents()
    return estado_formulario(window)


def alterar_preco(window, preco):
    window.TextBox_Preco.setText(preco)
    QApplication.instance().processEvents()
    return estado_formulario(window)


def selecionar_linha(window, qtbot, linha, for_visual_check):
    """Clicar de verdade na linha da tabela de operações."""
    tabela = window.Table_Operacoes_Realizadas
    item = tabela.item(linha, 0)
    qtbot.mouseClick(tabela.viewport(), Qt.LeftButton,
                     pos=tabela.visualItemRect(item).center())
    QApplication.instance().processEvents()
    ui.visual_sleep(for_visual_check)
    return sorted({indice.row()
                   for indice in tabela.selectedIndexes()})


def operacoes_bruto_ui(window):
    """Operações como apresentadas na UI, em ordem de registro.

    Só UI: Data, Par, Tipo, Preço, Qqt, Taxa, Moeda da taxa,
    Conversão e Obs são lidos das células da tabela de
    RegistrosCripto (a mais recente aparece primeiro na tela,
    por isso a inversão). Quem formata os valores numéricos
    com até 8 casas depois da vírgula é a UI ('%.8f' em
    CreateTable_40_2), não o teste: Preço, Qqt, Taxa e
    Conversão voltam como float dessa célula já arredondada.
    Nada aqui vem do banco: resultado, cotação, volume, custo
    e preço médio ficam só em refinado_db, e o estoque vem da
    tabela de estoque da UI.
    """
    tabela = window.Table_Operacoes_Realizadas
    linhas_ui = []
    for linha in range(tabela.rowCount()):
        celulas = [tabela.item(linha, coluna).text()
                   for coluna in range(len(COLUNAS_BRUTO_CRIPTO_UI))]
        if celulas[2] == "VAZIO":
            continue
        operacao = dict(zip(COLUNAS_BRUTO_CRIPTO_UI, celulas))
        for campo in ("Preço", "Qqt", "Taxa", "Conversão"):
            operacao[campo] = float(operacao[campo])
        linhas_ui.append(operacao)
    linhas_ui.reverse()
    return linhas_ui


def _numero_operacoes_bruto_db(window):
    """Quantidade de linhas no Bruto da Binance (só DB).

    Só a contagem, para confirmar que o registro entrou no
    banco: os valores de Data, Par, Tipo, Preço, Qqt, Taxa,
    Moeda da taxa e Conversão são conferidos a partir da UI
    (operacoes_bruto_ui), nunca daqui.
    """
    linhas, _ = window.DBManager.GetDataDB(
        "SELECT * FROM OPs¨Binance¨Cripto¨Bruto")
    return len(linhas)


def refinado_db(window):
    """Última linha da tabela Refinado da Binance (só DB).

    É onde ficam HoldDe/StakeDe/CustoDe/PreçoMédioDe por moeda
    e o Resultado da última operação, que a página de Registros
    não mostra. Estoque não se lê daqui: vem da tabela de
    estoque da UI. Sem operação registrada, a tabela só tem o
    cabeçalho inicial e o retorno é um dicionário vazio.
    """
    linhas, descricao = window.DBManager.GetDataDB(
        "SELECT * FROM OPs¨Binance¨Cripto¨Refinado")
    if not linhas or descricao is None:
        return {}
    colunas = [coluna[0] for coluna in descricao]
    return dict(zip(colunas, linhas[-1]))


def colunas_refinado_db(window):
    """Nomes das colunas atuais da tabela Refinado da Binance."""
    _, descricao = window.DBManager.GetDataDB(
        "SELECT * FROM OPs¨Binance¨Cripto¨Refinado")
    if descricao is None:
        return []
    return [coluna[0] for coluna in descricao]


def voltar(window, qtbot, for_visual_check):
    nav.click_return(window, qtbot, for_visual_check)
    # Registros recria as tabelas ao abrir; esperar a página
    # assentar antes de o teste ler o estado.
    qtbot.wait(500)


def preparar_moedas_conhecidas(window, moedas):
    """Registrar moedas como conhecidas (cotação manual)."""
    cotacoes, _ = window.DBManager.GetDataDB(
        "SELECT * FROM Cotações")
    conhecidas = {linha[2] for linha in cotacoes}
    for moeda in moedas:
        if moeda not in conhecidas:
            window.DBManager.AddRowInCurrentDB(
                "Cotações", [("Modo", "Manual"),
                             ("DataDeAtualização",
                              "2021-01-01 10:00:00"),
                             ("Ativo", moeda),
                             ("Cotação", 1.0)])


def silenciar_debug_app():
    """Elevar APP para WARNING durante sequência longa.

    Cada registro recalcula o Refinado inteiro e loga cada
    INSERT em DEBUG; com centenas de operações o log domina o
    tempo. ERROR continua passando (teardown confere).
    Retorna função que restaura o nível anterior.
    """
    logger_app = logging.getLogger("APP")
    anterior = logger_app.level
    logger_app.setLevel(logging.WARNING)
    return lambda: logger_app.setLevel(anterior)


def preparar_sequencia_especifica(harness, moedas):
    """Abrir a edição de Cripto para uma sequência específica.

    Registra as moedas da sequência como conhecidas e abre o
    formulário de nova operação, onde cada operação da sequência
    é registrada uma a uma pelo teste.
    """
    window, qtbot = harness.window, harness.qtbot
    abrir_edicao_cripto(harness)
    preparar_moedas_conhecidas(window, moedas)
    clicar(window, qtbot, "Button_AlterarOPCriptomoedas",
           harness.for_visual_check)
    clicar(window, qtbot, "Button_AddOperacao",
           harness.for_visual_check)
    # Sequência longa: cada registro loga cada INSERT do
    # recálculo em DEBUG e o log domina o tempo. ERROR continua
    # passando para o teardown conferir.
    restaurar = silenciar_debug_app()
    return restaurar


def registrar_operacao_especifica(harness, data_utc_3, par, tipo,
                                  preco, qtt, taxa, moeda_da_taxa,
                                  conversao, observacao):
    """Registrar uma operação da sequência específica pela UI.

    Usuário insere via UI: data (UTC-3, como está na planilha),
    par, tipo, preço, quantidade, taxa e moeda da taxa. O
    harness insere a conversão e a observação. Devolve, sem
    misturar as fontes (split UI/DB), as operações lidas na
    tabela da UI (operacoes_bruto_ui: Data, Par, Tipo, Preço,
    Qqt, Taxa, Moeda da taxa e Conversão, numéricos com até
    8 casas depois da vírgula), o estoque lido na tabela de
    estoque da UI (estoque_ui, voltando a RegistrosCripto e
    reabrindo o formulário) e o Refinado do banco antes e
    depois do registro (refinado_db: o resto — resultado,
    cotação, volume, custo e preço médio); quem confere os
    valores é o teste, operação a operação, como nas
    sequências específicas de Bolsa — a primeira divergência
    para o teste, sem acumular divergências para conferir
    no fim.
    """
    window, qtbot = harness.window, harness.qtbot
    if tipo not in BOTOES_TIPO_OPERACAO_CRIPTO:
        raise ValueError(
            "tipo de operação desconhecido: %r (esperado um de %s)"
            % (tipo, ", ".join(BOTOES_TIPO_OPERACAO_CRIPTO)))
    # Par de moeda única (DROP, depósito, saque) não tem lado
    # direito; nos pares, o lado direito é a moeda conhecida que
    # fecha o nome (a mais longa, para BTCUSDT não virar BTCUSD+T).
    esquerda, direita = par, ""
    cotacoes, _ = window.DBManager.GetDataDB(
        "SELECT * FROM Cotações")
    conhecidas = {linha[2] for linha in cotacoes}
    for moeda in sorted(conhecidas, key=len, reverse=True):
        if par.endswith(moeda) and par[:-len(moeda)] in conhecidas:
            esquerda, direita = par[:-len(moeda)], moeda
            break
    refinado_db_anterior = refinado_db(window)
    bruto_anterior = _numero_operacoes_bruto_db(window)
    data_hora = datetime.datetime.strptime(
        data_utc_3, "%Y-%m-%d %H:%M:%S")
    selecionar_data(harness, data_hora.year, data_hora.month,
                    data_hora.day)
    selecionar_hora_digitada(harness, data_hora.hour,
                             data_hora.minute, data_hora.second)
    clicar(window, qtbot, BOTOES_TIPO_OPERACAO_CRIPTO[tipo],
           harness.for_visual_check)
    preencher_campos(window, esquerda, direita, qtt, preco, taxa,
                     moeda_da_taxa, conversao)
    window.TextBox_Obs.setText(observacao)
    clicar(window, qtbot, "Button_RegistrarOperacao",
           harness.for_visual_check)
    bruto_depois = _numero_operacoes_bruto_db(window)
    refinado_db_depois = refinado_db(window)
    if bruto_depois != bruto_anterior + 1 or not refinado_db_depois:
        try:
            erro_pagina = texto_rotulo(window, "Label_Erro1")
        except RuntimeError:
            erro_pagina = None
        raise AssertionError(
            "Operacao nao registrada no banco: "
            f"{tipo} {par} em {data_utc_3}; linhas no Bruto "
            f"{bruto_anterior} -> {bruto_depois}; "
            f"erro na pagina: {erro_pagina!r}; "
            f"formulario: {estado_formulario(window)}; "
            f"colunas atuais do Refinado: "
            f"{colunas_refinado_db(window)}; "
            f"Refinado anterior: {refinado_db_anterior}")
    # UI vem da UI, não do banco: voltar a RegistrosCripto,
    # ler a tabela de operações e a tabela de estoque visíveis
    # e reabrir o formulário para a próxima operação.
    voltar(window, qtbot, harness.for_visual_check)
    operacoes_ui = operacoes_bruto_ui(window)
    estoque_ui = {moeda: float(valor) for moeda, valor
                  in estado_registros(window)["estoque"]}
    clicar(window, qtbot, "Button_AddOperacao",
           harness.for_visual_check)
    return {
        "operacoes_bruto_ui": operacoes_ui,
        "estoque_ui": estoque_ui,
        "refinado_db_anterior": refinado_db_anterior,
        "refinado_db": refinado_db_depois,
    }


def finalizar_sequencia_especifica(harness, restaurar):
    """Voltar a RegistrosCripto e devolver o estado visível."""
    window, qtbot = harness.window, harness.qtbot
    restaurar()
    voltar(window, qtbot, harness.for_visual_check)
    return estado_registros(window)
