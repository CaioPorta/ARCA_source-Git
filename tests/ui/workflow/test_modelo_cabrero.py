"""Teste funcional (GUI) da página Análise do Mercado — Modelo Cabrero.

Só interações: navegar até a página, conferir o que é mostrado
(título, SpinBox de defasagem, botão Recalcular, status), mudar a
defasagem, recalcular e voltar. O conteúdo do gráfico não é testado.

A coleta/análise é substituída por um resultado mínimo para o teste
não depender de rede (Ipeadata) — o que se exercita é a interface
respondendo, usando as fixtures existentes (harness/login).
"""
import pandas as pd
from PyQt5.QtCore import Qt

import core.AnaliseMercadoCaio as AnaliseMercadoCaio
import tests.libs.ui_helpers as ui
from tests.libs.logger_setup import logger
from ui.pages import PAGE_BY_ID


def _resultado_minimo(defasagem=-1, dados_brutos=None):
    indice = pd.date_range("2020-01-01", periods=24, freq="MS")
    dados = pd.DataFrame(
        {
            "z_derivada": [0.1 * (i % 5 - 2) for i in range(24)],
            "z_ibov": [0.1 * (2 - i % 5) for i in range(24)],
        },
        index=indice,
    )
    return {
        "dados": dados,
        "dados_brutos": dados_brutos if dados_brutos is not None else object(),
        "defasagem": defasagem,
        "mm_otima": 8,
        "r_otimo": -0.5,
    }


def test_modelo_cabrero_interacoes(harness, assure_account_exists, login,
                                   monkeypatch):
    monkeypatch.setattr(AnaliseMercadoCaio, "analisar", _resultado_minimo)
    window, qtbot = harness.window, harness.qtbot
    ui.visual_sleep(harness.for_visual_check)

    # <Action> Home -> Análise do Mercado <Action>
    ui.go_MercadoDup_page(window, qtbot, harness.for_visual_check)

    # <Action> Clicar "Modelo Cabrero" <Action>
    # <Result> Página AnaliseMercadoCaio com título/controles <Result>
    assert getattr(window, "Button_Mercado3", None) is not None
    window.Button_Mercado3.pressed.emit()
    assert PAGE_BY_ID[window.PageID].name == "AnaliseMercadoCaio"
    assert "Modelo Cabrero" in window.Label_Titulo.text()
    assert window.SpinBox_Defasagem_Mercado53.value() == -1
    assert window.Button_Recalcular_Mercado53.text().startswith("Recalcular")

    # <Result> Análise (mockada) termina: status sai de "carregando"
    # e o botão Recalcular volta a ficar habilitado <Result>
    qtbot.waitUntil(
        lambda: window.Button_Recalcular_Mercado53.isEnabled(), timeout=10000)
    assert "MM8" in window.Label_Status_Mercado53.text()

    # <Action> Mudar defasagem para 0 e clicar Recalcular <Action>
    # <Result> Status reflete a nova defasagem <Result>
    window.SpinBox_Defasagem_Mercado53.setValue(0)
    qtbot.mouseClick(window.Button_Recalcular_Mercado53, Qt.LeftButton)
    qtbot.waitUntil(
        lambda: window.Button_Recalcular_Mercado53.isEnabled()
        and "+0 meses" in window.Label_Status_Mercado53.text(),
        timeout=10000)
    logger.info("[OK] Modelo Cabrero: interações responderam.")

    # <Action> Voltar <Action>
    # <Result> Menu Análise do Mercado <Result>
    ui.go_previous_page(window, qtbot, harness.for_visual_check,
                        "AnaliseMercado")
