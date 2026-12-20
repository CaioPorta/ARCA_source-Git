# -*- coding: utf-8 -*-
"""Helpers de UI do painel de recomendações do Modelo Cabrero."""
import core.AnaliseMercadoCaio as AnaliseMercadoCaio
import core.RecomendacoesMercado as Rec
import tests.libs.ui_helpers as ui
from tests.libs.recomendacoes_helpers import _resultado_minimo


def _abrir_modelo_cabrero(harness, monkeypatch):
    monkeypatch.setattr(AnaliseMercadoCaio, "analisar", _resultado_minimo)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Home -> Análise do Mercado -> Modelo Cabrero </ACTION>
    ui.go_MercadoDup_page(window, qtbot, harness.for_visual_check)
    ui.go_ModeloCabrero_page(window, qtbot, harness.for_visual_check)
    return window, qtbot


def _esperar_coleta(window, qtbot):
    # Esperar o painel preenchido, nao so a thread terminar: o sinal
    # resultado_pronto e enfileirado pra thread da interface, e um
    # waitUntil ja verdadeiro retorna sem processar esse evento.
    qtbot.waitUntil(
        lambda: 'Carregando fontes' not in
        window.Label_Recomendacoes53.text(),
        timeout=10000)


def filtrar_popup_lista_completa(popup):
    """Filtrar o popup da lista completa e devolver as contagens:
    total, (filtrado por busca, primeiro ticker) e (venda, ticker)."""
    total = popup.Tabela.rowCount()
    popup.Busca_Ticker.setText('petr')
    filtrado = (popup.Tabela.rowCount(),
                popup.Tabela.item(0, 0).text())
    popup.Busca_Ticker.setText('')
    popup.Combo_Recomendacao.setCurrentText(Rec.VENDA)
    venda = (popup.Tabela.rowCount(),
             popup.Tabela.item(0, 0).text())
    return total, filtrado, venda
