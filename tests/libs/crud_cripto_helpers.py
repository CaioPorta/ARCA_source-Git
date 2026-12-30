# -*- coding: utf-8 -*-
"""Helpers dos testes CRUD das tabelas de trade de Cripto.

Interações reais com a HMI verdadeira (cliques via qtbot, popup
de calendário e popup de relógio de verdade) e leitura do
estado resultante, sem misturar as fontes: tabela de
operações e tabela de estoque visível vêm só da UI;
refinado_db traz só a última linha da tabela Refinado do
banco, onde ficam hold, stake, custo e preço médio por moeda
e o resultado, que a página não mostra. Estoque não se lê do
banco: vem da tabela de estoque da UI. Sem asserts aqui: quem
confere o resultado é o teste.
"""
from PyQt5.QtCore import QDate, Qt
from PyQt5.QtWidgets import QApplication

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav

__all__ = [
    "abrir_edicao_cripto",
    "alterar_preco",
    "clicar",
    "definir_data_futura",
    "estado_edicao",
    "estado_formulario",
    "estado_registros",
    "estado_selecionadas",
    "operacoes_bruto_db",
    "preencher_campos",
    "refinado_db",
    "selecionar_data_hora",
    "selecionar_linha",
    "texto_rotulo",
    "voltar",
]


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


def operacoes_bruto_db(window):
    """Linhas cruas da tabela Bruto da Binance (só DB), em ordem de registro."""
    linhas, _ = window.DBManager.GetDataDB(
        "SELECT * FROM OPs¨Binance¨Cripto¨Bruto")
    colunas = ("Obs", "Data", "Tipo", "ParEsquerdo", "ParDireito",
               "Preco", "Qqt", "Taxa", "MoedaDaTaxa", "Conversao")
    return [dict(zip(colunas, linha)) for linha in linhas]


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


def clicar(window, qtbot, attr, for_visual_check):
    nav.click(window, qtbot, attr, for_visual_check)


def voltar(window, qtbot, for_visual_check):
    nav.click_return(window, qtbot, for_visual_check)
    # Registros recria as tabelas ao abrir; esperar a página
    # assentar antes de o teste ler o estado.
    qtbot.wait(500)


def texto_rotulo(window, attr):
    rotulo = getattr(window, attr, None)
    return rotulo.text() if rotulo is not None else None


def selecionar_data_hora(harness, ano, mes, dia, hora, minuto):
    """Selecionar data e hora nos popups reais da página.

    O calendário não aceita data futura (máximo é hoje): o caso
    de data futura usa definir_data_futura, que injeta a seleção
    que o popup não deixa escolher, para exercitar a validação
    de registro.
    """
    window, qtbot = harness.window, harness.qtbot
    nav.click(window, qtbot, "Button_Calendario",
              harness.for_visual_check)
    qtbot.wait(300)
    popup = nav.open_popup(window)
    popup.calendar.setSelectedDate(QDate(ano, mes, dia))
    nav.close_popup_button(popup, qtbot, harness.for_visual_check,
                           attr="Button_SelecionarData")
    qtbot.wait(300)
    nav.click(window, qtbot, "Button_Relogio",
              harness.for_visual_check)
    qtbot.wait(300)
    popup = nav.open_popup(window)
    # Botões de subir/descer, não digitação: a hora inicial vem
    # sem zero à esquerda ("7") e digitar quebra o keyPressEvent
    # do relógio, que indexa o segundo caractere.
    qtbot.mouseClick(popup.Button_HoraUp, Qt.LeftButton)
    qtbot.mouseClick(popup.Button_HoraDown, Qt.LeftButton)
    QApplication.instance().processEvents()
    while int(popup.Selecao_Hora) != hora:
        botao = (popup.Button_HoraUp
                 if (hora - int(popup.Selecao_Hora)) % 24 <= 12
                 else popup.Button_HoraDown)
        qtbot.mouseClick(botao, Qt.LeftButton)
        QApplication.instance().processEvents()
    while int(popup.Selecao_Minuto) != minuto:
        botao = (popup.Button_MinutoUp
                 if (minuto - int(popup.Selecao_Minuto)) % 60 <= 30
                 else popup.Button_MinutoDown)
        qtbot.mouseClick(botao, Qt.LeftButton)
        QApplication.instance().processEvents()
    nav.close_popup_button(popup, qtbot, harness.for_visual_check,
                           attr="Button_SelecionarData")
    qtbot.wait(300)
    return (window.Button_Calendario.text(),
            window.Button_Relogio.text())


def definir_data_futura(window, ano, mes, dia, hora, minuto):
    """Injetar seleção futura que o calendário não deixa escolher."""
    window.Selecao_Ano = str(ano)
    window.Selecao_Mes = str(mes)
    window.Selecao_Dia = str(dia)
    window.Selecao_Hora = "%02d" % hora
    window.Selecao_Minuto = "%02d" % minuto
    window.Selecao_Segundo = "00"
    window.Button_Calendario.setText(
        "%d/%d/%d" % (ano, mes, dia))
    window.Button_Relogio.setText(
        "%02d:%02d:00" % (hora, minuto))
    return (window.Button_Calendario.text(),
            window.Button_Relogio.text())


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


def selecionar_data_hora_rapido(harness, data_hora):
    """Data/hora nos popups reais, digitando a hora."""
    window, qtbot = harness.window, harness.qtbot
    nav.click(window, qtbot, "Button_Calendario",
              harness.for_visual_check)
    popup = nav.open_popup(window)
    popup.calendar.setSelectedDate(QDate(
        data_hora.year, data_hora.month, data_hora.day))
    nav.close_popup_button(popup, qtbot, harness.for_visual_check,
                           attr="Button_SelecionarData")
    nav.click(window, qtbot, "Button_Relogio",
              harness.for_visual_check)
    popup = nav.open_popup(window)
    # Normalizar para dois dígitos: a hora inicial pode vir sem
    # zero à esquerda e digitar quebra o keyPressEvent.
    for sobe, desce in ((popup.Button_HoraUp, popup.Button_HoraDown),
                        (popup.Button_MinutoUp, popup.Button_MinutoDown),
                        (popup.Button_SegundoUp, popup.Button_SegundoDown)):
        qtbot.mouseClick(sobe, Qt.LeftButton)
        qtbot.mouseClick(desce, Qt.LeftButton)
    qtbot.mouseClick(popup.Button_Hora, Qt.LeftButton)
    qtbot.keyClicks(popup, data_hora.strftime("%H%M%S"))
    nav.close_popup_button(popup, qtbot, harness.for_visual_check,
                           attr="Button_SelecionarData")
    return (window.Button_Calendario.text(),
            window.Button_Relogio.text())


def silenciar_debug_app():
    """Elevar APP para WARNING durante sequência longa.

    Cada registro recalcula o Refinado inteiro e loga cada
    INSERT em DEBUG; com centenas de operações o log domina o
    tempo. ERROR continua passando (teardown confere).
    Retorna função que restaura o nível anterior.
    """
    import logging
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
    return silenciar_debug_app()


def registrar_operacao_especifica(harness, data_utc_3, par, tipo,
                                  preco, qtt, taxa, moeda_da_taxa,
                                  conversao, observacao):
    """Registrar uma operação da sequência específica pela UI.

    Usuário insere via UI: data (UTC-3, como está na planilha),
    par, tipo, preço, quantidade, taxa e moeda da taxa. O
    harness insere a conversão e a observação. Devolve, sem
    misturar as fontes, o Refinado do banco antes e depois do
    registro (refinado_db), o estoque lido na tabela de estoque
    da UI (estoque_ui, voltando a RegistrosCripto e reabrindo o
    formulário) e a linha esperada na tabela de
    RegistrosCripto; quem confere os valores é o
    teste, operação a operação, como nas sequências específicas
    de Bolsa — a primeira divergência para o teste, sem acumular
    divergências para conferir no fim.
    """
    import datetime
    window, qtbot = harness.window, harness.qtbot
    botoes = {"BUY": "Button_Compra", "SELL": "Button_Venda",
              "RECEIVE": "Button_Deposito", "SEND": "Button_Saque",
              "DROP": "Button_Drop"}
    tipos = {"BUY": "Compra", "SELL": "Venda",
             "RECEIVE": "Depósito", "SEND": "Saque",
             "DROP": "Drop"}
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
    bruto_anterior = len(operacoes_bruto_db(window))
    data_hora = datetime.datetime.strptime(
        data_utc_3, "%Y-%m-%d %H:%M:%S")
    selecionar_data_hora_rapido(harness, data_hora)
    clicar(window, qtbot, botoes[tipo], harness.for_visual_check)
    preencher_campos(window, esquerda, direita, qtt, preco, taxa,
                     moeda_da_taxa, conversao)
    window.TextBox_Obs.setText(observacao)
    clicar(window, qtbot, "Button_RegistrarOperacao",
           harness.for_visual_check)
    bruto_depois = len(operacoes_bruto_db(window))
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
    # Estoque vem da UI, não do banco: voltar a RegistrosCripto,
    # ler a tabela de estoque visível e reabrir o formulário
    # para a próxima operação da sequência.
    voltar(window, qtbot, harness.for_visual_check)
    estoque_ui = {moeda: float(valor) for moeda, valor
                  in estado_registros(window)["estoque"]}
    clicar(window, qtbot, "Button_AddOperacao",
           harness.for_visual_check)
    return {
        "refinado_db_anterior": refinado_db_anterior,
        "refinado_db": refinado_db_depois,
        "estoque_ui": estoque_ui,
        "linha_ui_esperada": (
            data_utc_3,
            esquerda + ("/" + direita if direita else ""),
            tipos[tipo],
            "%.8f" % float(preco),
            "%.8f" % float(qtt),
            "%.8f" % float(taxa),
            moeda_da_taxa,
            "%.8f" % float(conversao),
            observacao or " "),
    }


def finalizar_sequencia_especifica(harness, restaurar):
    """Voltar a RegistrosCripto e devolver o estado visível."""
    window, qtbot = harness.window, harness.qtbot
    restaurar()
    voltar(window, qtbot, harness.for_visual_check)
    return estado_registros(window)
