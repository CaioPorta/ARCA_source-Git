# -*- coding: utf-8 -*-
"""Helpers dos testes CRUD das tabelas de trade da Bolsa.

Interações reais com a HMI verdadeira (cliques via qtbot, popup
de calendário e popup de relógio de verdade) e leitura do estado
resultante (tabela de Registros, campo Em estoque e linhas da
tabela Bruto, onde ficam custo total, custo médio e resultado,
que a tabela da página não mostra). Sem asserts aqui: quem
confere o resultado é o teste.
"""
from PyQt5.QtCore import QDate, Qt
from PyQt5.QtWidgets import QApplication

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.navegacao_helpers import _seed_bolsa


def limpar_operacoes_petr4_xp(window):
    """Apagar operações XP/PETR4 de execuções anteriores.

    A conta tester é reaproveitada entre execuções locais: sem
    esta limpeza, uma execução que parou no meio deixa operações
    no Bruto e o assert inicial de estoque zero falha na
    seguinte. Só as tabelas da sequência (Bruto e os derivados
    ST/DT) são limpas; corretora e ativo do seed ficam.
    """
    for sufixo in ("Bruto", "ST", "DT"):
        window.DBManager.ModifyDB(
            "DELETE FROM OPs¨PETR4¨XP¨Bolsa¨" + sufixo)


def abrir_registros_bolsa(harness):
    """Seed XP/PETR4 limpo e Home -> Negociações -> Bolsa -> Registros."""
    window, qtbot = harness.window, harness.qtbot
    _seed_bolsa(window)
    limpar_operacoes_petr4_xp(window)
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Bolsa_page(window, qtbot, harness.for_visual_check)
    nav.click(window, qtbot, "Button_AlterarOPBolsa",
              harness.for_visual_check)


def clicar(window, qtbot, attr, for_visual_check):
    nav.click(window, qtbot, attr, for_visual_check)


def voltar(window, qtbot, for_visual_check):
    nav.click_return(window, qtbot, for_visual_check)


def estado_registros(window):
    """Página, ativo, Em estoque e linhas visíveis da tabela."""
    tabela = window.Table_Operacoes_Realizadas_com_Ativo
    linhas = []
    for linha in range(tabela.rowCount()):
        linhas.append(tuple(
            tabela.item(linha, coluna).text()
            for coluna in range(tabela.columnCount())))
    return {
        "pagina": nav.page_name(window),
        "ativo": window.ComboBox_Ativos.currentText(),
        "estoque": window.TextBox_Msg2.text(),
        "linhas": linhas,
    }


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
    # Esperar o popup aparecer (sem espera fixa: no runner da CI
    # 300 ms pode nao bastar, e sobra na maioria das vezes).
    qtbot.waitUntil(lambda: nav.open_popup(window) is not None,
                    timeout=5000)
    popup = nav.open_popup(window)
    popup.calendar.setSelectedDate(QDate(ano, mes, dia))
    nav.close_popup_button(popup, qtbot, harness.for_visual_check,
                           attr="Button_SelecionarData")
    qtbot.waitUntil(lambda: nav.open_popup(window) is None,
                    timeout=5000)
    nav.click(window, qtbot, "Button_Relogio",
              harness.for_visual_check)
    qtbot.waitUntil(lambda: nav.open_popup(window) is not None,
                    timeout=5000)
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
    qtbot.waitUntil(lambda: nav.open_popup(window) is None,
                    timeout=5000)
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


def estado_formulario(window):
    """Tipo selecionado, observação e campos do formulário."""
    return {
        "tipo": window.TipoDeOperacao,
        "obs": window.TextBox_Obs.text(),
        "qqt": window.TextBox_Qqt.text(),
        "preco": window.TextBox_Preco.text(),
        "corretagem": window.TextBox_Corretagem.text(),
        "taxa_b3": window.TextBox_TaxaB3.text(),
    }


def preencher_campos(window, qqt, preco, corretagem, taxa_b3):
    window.TextBox_Qqt.setText(qqt)
    window.TextBox_Preco.setText(preco)
    window.TextBox_Corretagem.setText(corretagem)
    window.TextBox_TaxaB3.setText(taxa_b3)
    QApplication.instance().processEvents()
    return estado_formulario(window)


def alterar_preco(window, preco):
    window.TextBox_Preco.setText(preco)
    QApplication.instance().processEvents()
    return estado_formulario(window)


def selecionar_linha(window, qtbot, linha, for_visual_check):
    """Clicar de verdade na linha da tabela de operações."""
    tabela = window.Table_Operacoes_Realizadas_com_Ativo
    item = tabela.item(linha, 0)
    qtbot.mouseClick(tabela.viewport(), Qt.LeftButton,
                     pos=tabela.visualItemRect(item).center())
    QApplication.instance().processEvents()
    ui.visual_sleep(for_visual_check)
    return sorted({indice.row()
                   for indice in tabela.selectedIndexes()})


def operacoes_bruto(window):
    """Linhas da tabela Bruto de PETR4/XP, em ordem de registro.

    É onde ficam Estoque, CustoTotal, CustoMédio e Resultado,
    que a tabela de Registros não mostra.
    """
    linhas, _ = window.DBManager.GetDataDB(
        "SELECT * FROM OPs¨PETR4¨XP¨Bolsa¨Bruto")
    colunas = ("Data", "Tipo", "Qqt", "Preco", "Corretagem",
               "TaxaB3Per", "TaxaB3", "Obs", "Estoque",
               "CustoDaOperacao", "CustoTotal", "CustoMedio",
               "Resultado")
    return [dict(zip(colunas, linha)) for linha in linhas]


def texto_rotulo(window, attr):
    rotulo = getattr(window, attr, None)
    return rotulo.text() if rotulo is not None else None


def adicionar_operacao(harness, ano, mes, dia, hora, tipo, qqt, preco):
    """Adicionar uma operação pela HMI, de RegistrosBolsa a RegistrosBolsa.

    Corretagem fixa de R$ 2,49 e Taxa B3 de 0,03% (valores das
    sequências específicas pedidas em revisão). Sem asserts:
    quem confere é o teste.
    """
    window, qtbot = harness.window, harness.qtbot
    clicar(window, qtbot, "Button_AddOperacao",
           harness.for_visual_check)
    selecionar_data_hora(harness, ano, mes, dia, hora, 0)
    clicar(window, qtbot,
           "Button_Compra" if tipo == "Compra" else "Button_Venda",
           harness.for_visual_check)
    preencher_campos(window, str(qqt), preco, "2.49", "0.03%")
    clicar(window, qtbot, "Button_RegistrarOperacao",
           harness.for_visual_check)
    voltar(window, qtbot, harness.for_visual_check)
    return {"estado": estado_registros(window),
            "operacoes": operacoes_bruto(window)}
