# -*- coding: utf-8 -*-
"""Helpers comuns aos testes CRUD de Bolsa e Cripto.

Interações reais com a HMI verdadeira (popup de calendário e
popup de relógio de verdade), compartilhadas pelas páginas de
nova operação de Bolsa e de Cripto. Sem asserts aqui: quem
confere o resultado é o teste.
"""
from PyQt5.QtCore import QDate, Qt
from PyQt5.QtWidgets import QApplication

import tests.libs.ui_nav_helpers as nav


def clicar(window, qtbot, attr, for_visual_check):
    nav.click(window, qtbot, attr, for_visual_check)


def selecionar_data(harness, ano, mes, dia):
    """Selecionar a data no popup de calendário real da página.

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
    return window.Button_Calendario.text()


def selecionar_hora(harness, hora, minuto):
    """Selecionar a hora no popup de relógio real da página."""
    window, qtbot = harness.window, harness.qtbot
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
    return window.Button_Relogio.text()


def selecionar_hora_digitada(harness, hora, minuto, segundo):
    """Selecionar a hora digitando no popup de relógio real.

    Para sequências longas: digitar HHMMSS é muito mais rápido
    que subir/descer minuto a minuto (selecionar_hora).
    """
    window, qtbot = harness.window, harness.qtbot
    nav.click(window, qtbot, "Button_Relogio",
              harness.for_visual_check)
    qtbot.waitUntil(lambda: nav.open_popup(window) is not None,
                    timeout=5000)
    popup = nav.open_popup(window)
    # Normalizar para dois dígitos: a hora inicial pode vir sem
    # zero à esquerda e digitar quebra o keyPressEvent.
    for sobe, desce in ((popup.Button_HoraUp, popup.Button_HoraDown),
                        (popup.Button_MinutoUp, popup.Button_MinutoDown),
                        (popup.Button_SegundoUp, popup.Button_SegundoDown)):
        qtbot.mouseClick(sobe, Qt.LeftButton)
        qtbot.mouseClick(desce, Qt.LeftButton)
    qtbot.mouseClick(popup.Button_Hora, Qt.LeftButton)
    qtbot.keyClicks(popup, "%02d%02d%02d" % (hora, minuto, segundo))
    nav.close_popup_button(popup, qtbot, harness.for_visual_check,
                           attr="Button_SelecionarData")
    qtbot.waitUntil(lambda: nav.open_popup(window) is None,
                    timeout=5000)
    return window.Button_Relogio.text()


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


def texto_rotulo(window, attr):
    rotulo = getattr(window, attr, None)
    return rotulo.text() if rotulo is not None else None
