# -*- coding: utf-8 -*-
"""Navegação das páginas Análise do Mercado, Desempenho e ARCA.

Objetivo: verificar, elemento por elemento, o estado exato
esperado de cada elemento listado, que o clique nos elementos
clicáveis não causa crash e que a página exibida depois de cada
clique é exatamente a página esperada.

Os botões Modelo Firnas e Modelo Isa não têm handler conectado:
clicar em cada um deles mantém a página Análise do Mercado
exibida. Na conta de teste sem ativos, as páginas de detalhe do
ARCA exibem o combo de ativos com o texto Vazio e mantêm
desabilitados os botões de ativo por corretora e de setor.
"""
import pytest

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.logger_setup import logger


def test_mercado_modelos_sem_destino(harness):
    """
    Objetivo: verificar separadamente os quatro botões dos
    modelos Firnas e Isa. Nenhum dos quatro tem handler
    conectado, portanto cada clique mantém a página Análise do
    Mercado exibida e não causa crash.

    Condições iniciais:
    - App aberto na página Login, sem login e sem conta garantida por
      fixture; na execução padrão (sem `--use-official-db`) o `Users.db`
      é o de `tests/test_output/`, não o oficial.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Nenhuma conta é usada: página Análise do Mercado acessível sem
      login.

    Main test steps:
    1. Abrir a página Análise do Mercado a partir da página
       Login. A página AnaliseMercado é exibida.
    2. Clicar em Button_Mercado1. A página AnaliseMercado
       continua exibida.
    3. Clicar em Button_Mercado2. A página AnaliseMercado
       continua exibida.
    4. Clicar em Button_MercadoInvisivel1. A página
       AnaliseMercado continua exibida.
    5. Clicar em Button_MercadoInvisivel2. A página
       AnaliseMercado continua exibida.
    6. Clicar no botão de retorno. A página Login é exibida.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir a página Análise do Mercado a partir da
    # página Login </ACTION>
    # <RESULT> A página AnaliseMercado é exibida </RESULT>
    ui.go_Analise_without_login_page(window, qtbot,
                                     harness.for_visual_check)
    assert nav.page_name(window) == "AnaliseMercado"
    logger.info("[OK] A página AnaliseMercado é exibida.")

    for attr in ("Button_Mercado1", "Button_Mercado2",
                 "Button_MercadoInvisivel1", "Button_MercadoInvisivel2"):
        # <ACTION> Clicar no botão indicado por attr </ACTION>
        # <RESULT> O botão está clicável antes do clique e a
        # página AnaliseMercado continua exibida depois do
        # clique </RESULT>
        assert nav.is_clickable(window, attr), attr
        nav.click(window, qtbot, attr, harness.for_visual_check)
        assert nav.page_name(window) == "AnaliseMercado", attr
        logger.info("[OK] O botão está clicável antes do clique e a página AnaliseMercado continua exibida depois do clique.")

    # <ACTION> Clicar no botão de retorno </ACTION>
    # <RESULT> O botão de retorno está clicável antes do clique
    # e a página Login é exibida depois do clique </RESULT>
    assert nav.is_clickable(window, "Button_Return"), "Button_Return"
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Modelo Firnas e Modelo Isa clicáveis sem crash.")


@pytest.mark.official_db_risks_to_be_modified
def test_desempenho_combos(harness, assure_account_exists, login):
    """
    Objetivo: verificar separadamente os dois combos de período
    da página Desempenho. O combo percentual tem exatamente
    quatro opções e o combo em moeda tem exatamente duas
    opções. Selecionar cada opção mantém a página Desempenho
    exibida e não causa crash.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists` e
      logada por `login`, na Home: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Nenhum seed: a página Desempenho abre com o banco tester como ele
      estiver.

    Main test steps:
    1. Abrir a página Desempenho a partir da página Home. A
       página Desempenho é exibida.
    2. Verificar ComboBox_PeriodoDesempenhoPercentual. O combo
       está clicável e tem exatamente quatro opções.
    3. Selecionar cada uma das quatro opções de
       ComboBox_PeriodoDesempenhoPercentual, uma de cada vez. O
       índice selecionado é o índice escolhido e a página
       Desempenho continua exibida.
    4. Verificar ComboBox_PeriodoDesempenhoCurrency. O combo
       está clicável e tem exatamente duas opções.
    5. Selecionar cada uma das duas opções de
       ComboBox_PeriodoDesempenhoCurrency, uma de cada vez. O
       índice selecionado é o índice escolhido e a página
       Desempenho continua exibida.
    6. Clicar no botão de retorno. A página Home é exibida.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir a página Desempenho a partir da página
    # Home </ACTION>
    # <RESULT> A página Desempenho é exibida </RESULT>
    ui.go_Desempenho_page(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "Desempenho"
    logger.info("[OK] A página Desempenho é exibida.")

    for attr, opcoes in (
            ("ComboBox_PeriodoDesempenhoPercentual", 4),
            ("ComboBox_PeriodoDesempenhoCurrency", 2)):
        # <ACTION> Verificar o combo indicado por attr </ACTION>
        # <RESULT> O combo está clicável e o número de opções é
        # exatamente o número indicado por opcoes </RESULT>
        assert nav.is_clickable(window, attr), attr
        combo = nav.widget(window, attr)
        assert combo.count() == opcoes, attr
        logger.info("[OK] O combo está clicável e o número de opções é exatamente o número indicado por opcoes.")

        for indice in range(opcoes):
            # <ACTION> Selecionar a opção de índice indice no
            # combo indicado por attr </ACTION>
            # <RESULT> O índice selecionado é indice e a página
            # Desempenho continua exibida </RESULT>
            combo.setCurrentIndex(indice)
            ui.visual_sleep(harness.for_visual_check)
            assert combo.currentIndex() == indice, attr
            assert nav.page_name(window) == "Desempenho", attr
            logger.info("[OK] O índice selecionado é indice e a página Desempenho continua exibida.")

    # <ACTION> Clicar no botão de retorno </ACTION>
    # <RESULT> O botão de retorno está clicável antes do clique
    # e a página Home é exibida depois do clique </RESULT>
    assert nav.is_clickable(window, "Button_Return"), "Button_Return"
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Desempenho: combos sem crash.")


def test_arca_hub_elementos(harness, assure_account_exists, login,
                            monkeypatch):
    """
    Objetivo: verificar elemento por elemento o hub ARCA. Cada
    botão de mensagem abre exatamente um popup de informação.
    Cada subtítulo de categoria abre exatamente um popup de
    informação. Cada botão invisível de gráfico de categoria
    mantém o hub exibido. O botão invisível do gráfico da
    carteira mantém o hub exibido.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists` e
      logada por `login`, na Home: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Popups de mensagem capturados via `capture_message_boxes` (retorno
      Cancel/Ok), sem diálogo modal real nem caminho destrutivo
      confirmado.
    - Nenhum seed: o hub ARCA abre com o banco tester como ele estiver.

    Main test steps:
    1. Abrir o hub ARCA a partir da página Home. A página ARCA
       é exibida.
    2. Clicar em Button_Msg1. Um popup de informação abre e a
       página ARCA continua exibida.
    3. Clicar em Button_Msg3. Um popup de informação abre e a
       página ARCA continua exibida.
    4. Clicar em Button_Msg4. Um popup de informação abre e a
       página ARCA continua exibida.
    5. Clicar em Button_Msg5. Um popup de informação abre e a
       página ARCA continua exibida.
    6. Clicar em Button_Msg6. Um popup de informação abre e a
       página ARCA continua exibida.
    7. Clicar em Button_Msg7. Um popup de informação abre e a
       página ARCA continua exibida.
    8. Clicar em Label_Subtitulo1_. Um popup de informação abre
       e a página ARCA continua exibida.
    9. Clicar em Label_Subtitulo2_. Um popup de informação abre
       e a página ARCA continua exibida.
    10. Clicar em Label_Subtitulo3_. Um popup de informação
        abre e a página ARCA continua exibida.
    11. Clicar em Label_Subtitulo4_. Um popup de informação
        abre e a página ARCA continua exibida.
    12. Clicar em Button_AcoesENegociosInvisivel. A página ARCA
        continua exibida.
    13. Clicar em Button_RealEstateInvisivel. A página ARCA
        continua exibida.
    14. Clicar em Button_CaixaInvisivel. A página ARCA continua
        exibida.
    15. Clicar em Button_AcoesInternacionaisInvisivel. A página
        ARCA continua exibida.
    16. Clicar em Button_CarteiraInvisivel. A página ARCA
        continua exibida.
    17. Clicar no botão de retorno. A página Home é exibida.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir o hub ARCA a partir da página Home </ACTION>
    # <RESULT> A página ARCA é exibida </RESULT>
    ui.go_ARCA_page(window, qtbot, harness.for_visual_check)
    qtbot.wait(500)
    assert nav.page_name(window) == "ARCA"
    logger.info("[OK] A página ARCA é exibida.")

    for attr in ("Button_Msg1", "Button_Msg3", "Button_Msg4",
                 "Button_Msg5", "Button_Msg6", "Button_Msg7"):
        # <ACTION> Clicar no botão de mensagem indicado por
        # attr </ACTION>
        # <RESULT> O botão está clicável antes do clique,
        # exatamente um popup de informação abre e a página ARCA
        # continua exibida </RESULT>
        assert nav.is_clickable(window, attr), attr
        antes = len(popups)
        nav.click(window, qtbot, attr, harness.for_visual_check)
        assert nav.page_name(window) == "ARCA", attr
        assert len(popups) == antes + 1, f"Popup de {attr} não abriu"
        logger.info("[OK] O botão está clicável antes do clique, exatamente um popup de informação abre e a página ARCA continua exibida.")

    for attr in ("Label_Subtitulo1_", "Label_Subtitulo2_",
                 "Label_Subtitulo3_", "Label_Subtitulo4_"):
        # <ACTION> Clicar no subtítulo de categoria indicado por
        # attr </ACTION>
        # <RESULT> O subtítulo está clicável antes do clique,
        # exatamente um popup de informação abre e a página ARCA
        # continua exibida </RESULT>
        assert nav.is_clickable(window, attr), attr
        antes = len(popups)
        nav.click(window, qtbot, attr, harness.for_visual_check)
        assert nav.page_name(window) == "ARCA", attr
        assert len(popups) == antes + 1, f"Popup de {attr} não abriu"
        logger.info("[OK] O subtítulo está clicável antes do clique, exatamente um popup de informação abre e a página ARCA continua exibida.")

    for attr in ("Button_AcoesENegociosInvisivel",
                 "Button_RealEstateInvisivel",
                 "Button_CaixaInvisivel",
                 "Button_AcoesInternacionaisInvisivel"):
        # <ACTION> Clicar no botão invisível do gráfico de
        # categoria indicado por attr </ACTION>
        # <RESULT> O botão está clicável antes do clique e a
        # página ARCA continua exibida depois do clique </RESULT>
        assert nav.is_clickable(window, attr), attr
        nav.click(window, qtbot, attr, harness.for_visual_check)
        qtbot.wait(300)
        assert nav.page_name(window) == "ARCA", attr
        logger.info("[OK] O botão está clicável antes do clique e a página ARCA continua exibida depois do clique.")

    # <ACTION> Clicar em Button_CarteiraInvisivel, o botão
    # invisível do gráfico da carteira </ACTION>
    # <RESULT> O botão está clicável antes do clique e a página
    # ARCA continua exibida depois do clique </RESULT>
    assert nav.is_clickable(window, "Button_CarteiraInvisivel"), \
        "Button_CarteiraInvisivel"
    nav.click(window, qtbot, "Button_CarteiraInvisivel",
              harness.for_visual_check)
    qtbot.wait(300)
    assert nav.page_name(window) == "ARCA", "Button_CarteiraInvisivel"
    logger.info("[OK] O botão está clicável antes do clique e a página ARCA continua exibida depois do clique.")

    # <ACTION> Clicar no botão de retorno </ACTION>
    # <RESULT> O botão de retorno está clicável antes do clique
    # e a página Home é exibida depois do clique </RESULT>
    assert nav.is_clickable(window, "Button_Return"), "Button_Return"
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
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
@pytest.mark.official_db_risks_to_be_modified
def test_arca_paginas_detalhe(harness, assure_account_exists, login,
                              grafico, detalhe):
    """
    Objetivo: abrir cada página de detalhe do ARCA a partir do
    gráfico específico do hub e verificar o estado exato dos
    quatro botões de modo na conta de teste sem ativos. O botão
    de visão geral está clicável. Os botões de ativo por
    corretora e de setor estão desabilitados porque o combo de
    ativos exibe o texto Vazio. O botão de total por corretora
    não está no layout da página de detalhe.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists` e
      logada por `login`, na Home: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Conta tester sem ativos: o combo de ativos da página de detalhe
      exibe Vazio (os quatro casos parametrizados são as quatro
      categorias).

    Main test steps:
    1. Abrir o hub ARCA a partir da página Home. A página ARCA
       é exibida.
    2. Clicar no botão invisível do gráfico da categoria
       indicado pelo parâmetro grafico. A página ARCA continua
       exibida com o gráfico específico da categoria.
    3. Clicar em Button_EspecificaInvisivel, o botão invisível
       do gráfico específico. A página de detalhe indicada pelo
       parâmetro detalhe é exibida.
    4. Verificar ComboBox_Ativos. O texto atual do combo é
       exatamente Vazio.
    5. Clicar em Button_VisaoGeral. A página de detalhe indicada
       pelo parâmetro detalhe continua exibida.
    6. Verificar Button_AtivoPorCorretora. O botão existe,
       está desabilitado e não está clicável.
    7. Verificar Button_Setor. O botão existe, está
       desabilitado e não está clicável.
    8. Verificar Button_TotalDeUserCoinPorCorretora. O botão
       existe, não está no layout da página de detalhe e não
       está clicável.
    9. Clicar no botão de retorno da página de detalhe. A
       página ARCA é exibida.
    10. Clicar no botão de retorno do hub ARCA. A página Home
        é exibida.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir o hub ARCA a partir da página Home </ACTION>
    # <RESULT> A página ARCA é exibida </RESULT>
    ui.go_ARCA_page(window, qtbot, harness.for_visual_check)
    qtbot.wait(500)
    assert nav.page_name(window) == "ARCA"
    logger.info("[OK] A página ARCA é exibida.")

    # <ACTION> Clicar no botão invisível do gráfico da categoria
    # indicado pelo parâmetro grafico </ACTION>
    # <RESULT> O botão está clicável antes do clique e a página
    # ARCA continua exibida depois do clique </RESULT>
    assert nav.is_clickable(window, grafico), grafico
    nav.click(window, qtbot, grafico, harness.for_visual_check)
    qtbot.wait(300)
    assert nav.page_name(window) == "ARCA", grafico
    logger.info("[OK] O botão está clicável antes do clique e a página ARCA continua exibida depois do clique.")

    # <ACTION> Clicar em Button_EspecificaInvisivel, o botão
    # invisível do gráfico específico </ACTION>
    # <RESULT> O botão está clicável antes do clique e a página
    # de detalhe indicada pelo parâmetro detalhe é exibida
    # depois do clique </RESULT>
    assert nav.is_clickable(window, "Button_EspecificaInvisivel"), \
        "Button_EspecificaInvisivel"
    nav.click(window, qtbot, "Button_EspecificaInvisivel",
              harness.for_visual_check)
    qtbot.wait(300)
    assert nav.page_name(window) == detalhe
    logger.info("[OK] O botão está clicável antes do clique e a página de detalhe indicada pelo parâmetro detalhe é exibida depois do clique.")

    # <ACTION> Verificar ComboBox_Ativos na página de
    # detalhe </ACTION>
    # <RESULT> O combo existe e o texto atual do combo é
    # exatamente Vazio, o estado da conta de teste sem
    # ativos </RESULT>
    combo_ativos = nav.widget(window, "ComboBox_Ativos")
    assert combo_ativos is not None, "ComboBox_Ativos"
    assert combo_ativos.currentText() == "Vazio", "ComboBox_Ativos"
    logger.info("[OK] O combo existe e o texto atual do combo é exatamente Vazio, o estado da conta de teste sem ativos.")

    # <ACTION> Clicar em Button_VisaoGeral </ACTION>
    # <RESULT> O botão está clicável antes do clique e a página
    # de detalhe indicada pelo parâmetro detalhe continua
    # exibida depois do clique </RESULT>
    assert nav.is_clickable(window, "Button_VisaoGeral"), \
        "Button_VisaoGeral"
    nav.click(window, qtbot, "Button_VisaoGeral", harness.for_visual_check)
    qtbot.wait(300)
    assert nav.page_name(window) == detalhe, "Button_VisaoGeral"
    logger.info("[OK] O botão está clicável antes do clique e a página de detalhe indicada pelo parâmetro detalhe continua exibida depois do clique.")

    for attr in ("Button_AtivoPorCorretora", "Button_Setor"):
        # <ACTION> Verificar o botão de modo indicado por attr
        # com ComboBox_Ativos exibindo o texto Vazio </ACTION>
        # <RESULT> O botão existe, está desabilitado, não está
        # clicável e a página de detalhe indicada pelo parâmetro
        # detalhe continua exibida </RESULT>
        botao = nav.widget(window, attr)
        assert botao is not None, attr
        assert botao.isEnabled() is False, attr
        assert nav.is_clickable(window, attr) is False, attr
        assert nav.page_name(window) == detalhe, attr
        logger.info("[OK] O botão existe, está desabilitado, não está clicável e a página de detalhe indicada pelo parâmetro detalhe continua exibida.")

    # <ACTION> Verificar Button_TotalDeUserCoinPorCorretora na
    # página de detalhe </ACTION>
    # <RESULT> O botão existe, não está no layout da página de
    # detalhe, não está clicável e a página de detalhe indicada
    # pelo parâmetro detalhe continua exibida </RESULT>
    botao_total = nav.widget(window,
                             "Button_TotalDeUserCoinPorCorretora")
    assert botao_total is not None, "Button_TotalDeUserCoinPorCorretora"
    assert botao_total.window() is not window, \
        "Button_TotalDeUserCoinPorCorretora"
    assert nav.is_clickable(
        window, "Button_TotalDeUserCoinPorCorretora") is False, \
        "Button_TotalDeUserCoinPorCorretora"
    assert nav.page_name(window) == detalhe, \
        "Button_TotalDeUserCoinPorCorretora"
    logger.info("[OK] O botão existe, não está no layout da página de detalhe, não está clicável e a página de detalhe indicada pelo parâmetro detalhe continua exibida.")

    # <ACTION> Clicar no botão de retorno da página de
    # detalhe </ACTION>
    # <RESULT> O botão de retorno está clicável antes do clique
    # e a página ARCA é exibida depois do clique </RESULT>
    assert nav.is_clickable(window, "Button_Return"), "Button_Return"
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "ARCA"
    logger.info("[OK] O botão de retorno está clicável antes do clique e a página ARCA é exibida depois do clique.")

    # <ACTION> Clicar no botão de retorno do hub ARCA </ACTION>
    # <RESULT> O botão de retorno está clicável antes do clique
    # e a página Home é exibida depois do clique </RESULT>
    assert nav.is_clickable(window, "Button_Return"), "Button_Return"
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "Home"
    logger.info(f"[OK] Detalhe ARCA {detalhe} sem crash.")
