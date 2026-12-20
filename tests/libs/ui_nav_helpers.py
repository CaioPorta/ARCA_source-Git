# -*- coding: utf-8 -*-
"""Helpers de navegação para os testes de cobertura de UI.

Sem asserts aqui (regra do .github/AGENTS.md): quem confere o
resultado é o teste. Cliques reais via qtbot.mouseClick, nunca
pressed.emit(), para exercitar enabled/visibilidade de verdade.
"""
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QMovie
from PyQt5.QtWidgets import QApplication, QLabel, QMessageBox

from tests.libs.ui_helpers import visual_sleep
from ui.pages import PAGE_BY_ID


def page_name(window):
    return PAGE_BY_ID[window.PageID].name


def aux_page_name(window):
    if not window.PageIDAux:
        return None
    return PAGE_BY_ID[window.PageIDAux].name


def widget(window, attr):
    return getattr(window, attr, None)


def movies_rodando(window):
    """QMovie em execução nos labels da janela, visíveis ou não.

    Movie de página anterior que continua rodando em label
    escondido é o vazamento que deixa os GIFs cada vez mais
    lentos conforme as páginas são recriadas.
    """
    rodando = []
    for label in window.findChildren(QLabel):
        movie = label.movie()
        if movie is not None and \
                movie.state() == QMovie.MovieState.Running:
            rodando.append(movie)
    return rodando


def is_clickable(window, attr):
    """Visível na página atual e habilitado (existir não basta:
    atributos de páginas anteriores sobrevivem fechados)."""
    w = widget(window, attr)
    # isVisible() é False para widgets fora da área visível/scroll
    # em offscreen mesmo estando na página; o que importa é estar
    # na janela atual, com geometria e habilitado. Widgets de
    # páginas anteriores ficam órfãos (window() != janela).
    return (w is not None and w.isEnabled() and w.window() is window
            and w.width() > 0 and w.height() > 0)


def click(window, qtbot, attr, for_visual_check):
    """Clicar de verdade no elemento e processar a fila de eventos.

    Depois do clique, visual_sleep segura a página resultante na
    tela com --visual-check (sem a flag, é no-op): toda transição
    feita por esta helper fica visível para conferir, como nos
    go_*_page de ui_helpers. O parâmetro é obrigatório para nenhum
    clique novo esquecer a pausa.
    """
    w = widget(window, attr)
    qtbot.mouseClick(w, Qt.LeftButton)
    QApplication.instance().processEvents()
    visual_sleep(for_visual_check)
    return w


def click_return(window, qtbot, for_visual_check):
    return click(window, qtbot, "Button_Return", for_visual_check)


def capture_message_boxes(monkeypatch):
    """Registrar QMessageBox estáticos em vez de mostrá-los.

    Devolve a lista de (tipo, título, texto) capturados, para o
    teste conferir que o popup certo abriu. Retorna Cancel/Ok de
    forma que nenhum caminho destrutivo seja confirmado.
    """
    captured = []

    def _capture_exec(self_dialog):
        captured.append(("exec", self_dialog.windowTitle(),
                         self_dialog.text()))
        return QMessageBox.Cancel
    monkeypatch.setattr(QMessageBox, "exec", _capture_exec)
    for nome in ("about", "information", "warning", "critical", "question"):
        def _capture(parent, title, text, *args, _nome=nome, **kwargs):
            captured.append((_nome, title, text))
            return QMessageBox.Cancel
        monkeypatch.setattr(QMessageBox, nome, staticmethod(_capture))
    return captured


def open_popup(window):
    """Janela popup visível (calendário/relógio), se houver.

    Calendário e relógio são janelas próprias (FramelessWindowHint,
    sem windowTitle): procurar por título nunca encontrava o popup.
    O que identifica o popup é ser uma janela de topo visível,
    diferente da principal, com o botão de cancelar.
    """
    for w in QApplication.topLevelWidgets():
        if (w is not window and w.isVisible()
                and getattr(w, "Button_Cancelar", None) is not None):
            return w
    return None


def close_popup_button(popup, qtbot, for_visual_check,
                       attr="Button_Cancelar"):
    botao = getattr(popup, attr, None)
    if botao is not None:
        qtbot.mouseClick(botao, Qt.LeftButton)
        QApplication.instance().processEvents()
        visual_sleep(for_visual_check)
    return botao
