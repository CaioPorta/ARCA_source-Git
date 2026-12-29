# -*- coding: utf-8 -*-
"""Popup de sucesso esmaece e fecha sem thread tocando na GUI."""
import os
import sys
from types import SimpleNamespace

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'app'))

from PyQt5.QtGui import QFont

from ui.popup.OperacaoRegistradaComSucesso import OperacaoRegistradaComSucesso


def test_popup_sucesso_fecha_sozinho(qtbot):
    """
    Popup de operação registrada fecha sozinho após o fade.

    Condições iniciais:
    - Operação recém-registrada, popup de sucesso na tela.
    - Sem internet necessária.

    Aspectos técnicos:
    - HMI substituído por objeto mínimo só com a fonte do título.
    - Tempo de fade curto para o teste terminar rápido.

    Flags:
    - `--visual-check`: não compatível.
      - Janela do popup abre e fecha sozinha, sem pausa.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela principal).

    Main test steps:
    1 - Abrir o popup de sucesso com tempo curto.
    2 - Conferir que ele fecha sozinho, sem thread de fade.
    """
    hmi = SimpleNamespace(font22=QFont())
    # <ACTION> Abrir o popup de sucesso </ACTION>
    popup = OperacaoRegistradaComSucesso(hmi, 0.2)
    qtbot.addWidget(popup)
    # <RESULT> Popup visível, fade agendado em timer da GUI </RESULT>
    assert popup.isVisible()
    assert popup._timer.isActive()
    # <ACTION> Esperar o fade terminar </ACTION>
    qtbot.waitUntil(lambda: not popup.isVisible(), timeout=5000)
    # <RESULT> Popup fechado e timer parado </RESULT>
    assert not popup._timer.isActive()
