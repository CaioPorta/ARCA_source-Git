# -*- coding: utf-8 -*-
"""Navegação: Análise do Mercado, Desempenho e hub ARCA (+ detalhes).

Objetivo: todo elemento habilitado é clicável sem crashar e leva
à página/popup esperado. Modelos Firnas/Isa e combos do
Desempenho são no-op conhecidos: o teste documenta que clicar
não sai da página nem crasha.
"""
import pytest

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.logger_setup import logger


def test_mercado_modelos_sem_destino(harness):
    """
    Objetivo: botões Modelo Firnas/Isa (sem handler conectado)
    são clicáveis sem crashar e sem sair do menu.

    Main test steps:
    1. Login -> Análise do Mercado.
    2. Clicar Firnas e Isa (visíveis e overlays): continua no menu.
    3. Voltar ao Login.
    """
    window, qtbot = harness.window, harness.qtbot

    # <Action> Login -> Análise do Mercado </Action>
    # <Result> Menu AnaliseMercado </Result>
    ui.go_Analise_without_login_page(window, qtbot,
                                     harness.for_visual_check)

    # <Action> Clicar Modelo Firnas e Modelo Isa </Action>
    # <Result> Continua no menu, sem crash (no-op conhecido) </Result>
    for attr in ("Button_Mercado1", "Button_Mercado2",
                 "Button_MercadoInvisivel1", "Button_MercadoInvisivel2"):
        if nav.is_clickable(window, attr):
            nav.click(window, qtbot, attr)
            assert nav.page_name(window) == "AnaliseMercado", attr

    # <Action> Voltar </Action>
    # <Result> Página Login </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Firnas/Isa clicáveis sem crash.")


def test_desempenho_combos(harness, assure_account_exists, login):
    """
    Objetivo: combos de período do Desempenho são clicáveis e
    trocar a seleção não crasha nem sai da página.

    Main test steps:
    1. Home -> Desempenho.
    2. Trocar os dois combos de período: continua em Desempenho.
    3. Voltar à Home.
    """
    window, qtbot = harness.window, harness.qtbot

    # <Action> Home -> Desempenho </Action>
    # <Result> Página Desempenho </Result>
    ui.go_Desempenho_page(window, qtbot, harness.for_visual_check)

    # <Action> Trocar seleção dos combos de período </Action>
    # <Result> Continua em Desempenho, sem crash </Result>
    for attr in ("ComboBox_PeriodoDesempenhoPercentual",
                 "ComboBox_PeriodoDesempenhoCurrency"):
        combo = nav.widget(window, attr)
        assert combo is not None and combo.isEnabled(), attr
        for i in range(combo.count()):
            combo.setCurrentIndex(i)
            assert nav.page_name(window) == "Desempenho"

    # <Action> Voltar </Action>
    # <Result> Página Home </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Desempenho: combos sem crash.")


def test_arca_hub_elementos(harness, assure_account_exists, login,
                            monkeypatch):
    """
    Objetivo: elementos do hub ARCA (infos, gráficos clicáveis,
    alternar carteira) respondem sem crashar.

    Main test steps:
    1. Home -> ARCA.
    2. Clicar botões de info: popups abrem, continua no hub.
    3. Clicar gráficos de categoria e carteira: continua no hub.
    4. Voltar à Home.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <Action> Home -> ARCA </Action>
    # <Result> Hub ARCA </Result>
    ui.go_ARCA_page(window, qtbot, harness.for_visual_check)
    qtbot.wait(500)

    # <Action> Clicar botões de mensagem/info do hub </Action>
    # <Result> Popup Info abre em cada um, continua no hub </Result>
    for attr in ("Button_Msg1", "Button_Msg3", "Button_Msg4",
                 "Button_Msg5", "Button_Msg6", "Button_Msg7"):
        if nav.is_clickable(window, attr):
            antes = len(popups)
            nav.click(window, qtbot, attr)
            assert nav.page_name(window) == "ARCA", attr
            assert len(popups) > antes, f"Popup de {attr} não abriu"

    # <Action> Clicar subtítulos das categorias </Action>
    # <Result> Popup Info abre, continua no hub </Result>
    for attr in ("Label_Subtitulo1_", "Label_Subtitulo2_",
                 "Label_Subtitulo3_", "Label_Subtitulo4_"):
        if nav.is_clickable(window, attr):
            antes = len(popups)
            nav.click(window, qtbot, attr)
            assert nav.page_name(window) == "ARCA", attr
            assert len(popups) > antes, f"Popup de {attr} não abriu"

    # <Action> Clicar gráficos de categoria e da carteira </Action>
    # <Result> Gráfico específico cicla/alterna, continua no hub </Result>
    for attr in ("Button_AcoesENegociosInvisivel",
                 "Button_RealEstateInvisivel",
                 "Button_CaixaInvisivel",
                 "Button_AcoesInternacionaisInvisivel",
                 "Button_CarteiraInvisivel"):
        if nav.is_clickable(window, attr):
            nav.click(window, qtbot, attr)
            qtbot.wait(300)
            assert nav.page_name(window) == "ARCA", attr

    # <Action> Voltar </Action>
    # <Result> Página Home </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Hub ARCA sem crash.")


@pytest.mark.parametrize(
    "grafico,detalhe",
    [
        ("Button_AcoesENegociosInvisivel", "AcoesNegocios"),
        ("Button_RealEstateInvisivel", "RealEstate"),
        ("Button_CaixaInvisivel", "Caixa"),
        ("Button_AcoesInternacionaisInvisivel", "AtivosInternacionais"),
    ],
)
def test_arca_paginas_detalhe(harness, assure_account_exists, login,
                              grafico, detalhe):
    """
    Objetivo: pelo gráfico específico do hub, cada página de
    detalhe ARCA abre; seus botões de modo respondem sem crashar.

    Main test steps:
    1. Home -> ARCA, selecionar categoria no gráfico.
    2. Clicar gráfico específico: página de detalhe abre.
    3. Clicar modos de gráfico habilitados: continua no detalhe.
    4. Voltar ao hub e à Home.
    """
    window, qtbot = harness.window, harness.qtbot

    # <Action> Home -> ARCA e selecionar a categoria </Action>
    # <Result> Hub ARCA com gráfico específico da categoria </Result>
    ui.go_ARCA_page(window, qtbot, harness.for_visual_check)
    qtbot.wait(500)
    assert nav.is_clickable(window, grafico), grafico
    nav.click(window, qtbot, grafico)
    qtbot.wait(300)
    assert nav.page_name(window) == "ARCA"

    # <Action> Clicar no gráfico específico </Action>
    # <Result> Página de detalhe da categoria abre </Result>
    assert nav.is_clickable(window, "Button_EspecificaInvisivel")
    nav.click(window, qtbot, "Button_EspecificaInvisivel")
    qtbot.wait(300)
    assert nav.page_name(window) == detalhe

    # <Action> Clicar modos de gráfico habilitados </Action>
    # <Result> Continua na página de detalhe, sem crash </Result>
    for attr in ("Button_VisaoGeral", "Button_AtivoPorCorretora",
                 "Button_Setor", "Button_TotalDeUserCoinPorCorretora"):
        if nav.is_clickable(window, attr):
            nav.click(window, qtbot, attr)
            qtbot.wait(300)
            assert nav.page_name(window) == detalhe, attr

    # <Action> Voltar ao hub e à Home </Action>
    # <Result> Hub ARCA, depois Home </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "ARCA"
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "Home"
    logger.info(f"[OK] Detalhe ARCA {detalhe} sem crash.")
