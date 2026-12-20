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
from tests.libs.navegacao_helpers import (
    preparar_banco_grafico_tabela)


def test_mercado_modelos_sem_destino(harness):
    """
    Objetivo: verificar separadamente os quatro botões dos
    modelos Firnas e Isa. Nenhum dos quatro tem handler
    conectado, portanto cada clique mantém a página Análise do
    Mercado exibida e não causa crash.

    Condições iniciais:
    - Sem login, na página Login.
    - Nenhuma conta usada.
    - Análise do Mercado acessível sem login.
    - Sem internet necessária.

    Aspectos técnicos:
    - Sem conta garantida por fixture; padrão sem `--use-official-db`, `Users.db` em `tests/test_output/`; cotações substituídas (0, `_sem_cotacao_ao_vivo`, sem `--visual-check`).

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: compatível.
      - O app aponta para o banco oficial, sem exigir conta; o corpo do
        teste não escreve nele.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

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
@pytest.mark.parametrize(
    "banco,corretoras_esperadas",
    [
        pytest.param("banco-vazio", 0, id="banco-vazio"),
        pytest.param("banco-com-dados", 2, id="banco-com-dados"),
    ],
)
def test_desempenho_combos(harness, assure_account_exists, login,
                           banco, corretoras_esperadas):
    """
    Objetivo: verificar separadamente os dois combos de período
    da página Desempenho, com o gráfico de desempenho sobre o
    banco vazio e sobre o banco com dados (parâmetro banco). O combo percentual tem exatamente
    quatro opções e o combo em moeda tem exatamente duas
    opções. Selecionar cada opção mantém a página Desempenho
    exibida e não causa crash.

    Condições iniciais:
    - Logado na conta de teste, na Home.
    - Banco vazio no caso banco-vazio; uma compra de Bolsa e uma
      compra de Cripto registradas no caso banco-com-dados.
    - Sem internet necessária.

    Aspectos técnicos:
    - Tester não-oficial (`assure_account_exists`/`login`, `tests/assets/login_tester.toml`, banco em `tests/test_output/` sem `--use-official-db`; preexistente reutilizado ou mínimo criado e apagado no teardown); cotações substituídas (0, `_sem_cotacao_ao_vivo`, sem `--visual-check`); seed do caso banco-com-dados por `preparar_banco_grafico_tabela`, sem limpeza.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: não compatível.
      - As seleções dos combos podem ficar gravadas como preferência e
        o caso banco-com-dados semeia compras sem limpeza.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Preparar o banco do caso indicado pelo
       parâmetro banco. O número de corretoras
       registradas é exatamente
       corretoras_esperadas.
    2. Abrir a página Desempenho a partir da página Home. A
       página Desempenho é exibida.
    3. Verificar ComboBox_PeriodoDesempenhoPercentual. O combo
       está clicável e tem exatamente quatro opções.
    4. Selecionar cada uma das quatro opções de
       ComboBox_PeriodoDesempenhoPercentual, uma de cada vez. O
       índice selecionado é o índice escolhido e a página
       Desempenho continua exibida.
    5. Verificar ComboBox_PeriodoDesempenhoCurrency. O combo
       está clicável e tem exatamente duas opções.
    6. Selecionar cada uma das duas opções de
       ComboBox_PeriodoDesempenhoCurrency, uma de cada vez. O
       índice selecionado é o índice escolhido e a página
       Desempenho continua exibida.
    7. Clicar no botão de retorno. A página Home é exibida.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Preparar o banco do caso indicado pelo
    # parâmetro banco </ACTION>
    # <RESULT> O número de corretoras registradas é
    # exatamente corretoras_esperadas </RESULT>
    preparar_banco_grafico_tabela(window, banco)
    corretoras, _ = window.DBManager.GetDataDB(
        "SELECT * FROM Corretoras")
    assert len(corretoras) == corretoras_esperadas, banco
    logger.info("[OK] O número de corretoras registradas é exatamente corretoras_esperadas.")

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


@pytest.mark.parametrize(
    "banco,corretoras_esperadas",
    [
        pytest.param("banco-vazio", 0, id="banco-vazio"),
        pytest.param(
            "banco-com-dados", 2, id="banco-com-dados",
            marks=pytest.mark.official_db_risks_to_be_modified),
    ],
)
def test_arca_hub_elementos(harness, assure_account_exists, login,
                            monkeypatch, banco,
                            corretoras_esperadas):
    """
    Objetivo: verificar elemento por elemento o hub ARCA, com
    os gráficos sobre o banco vazio e sobre o banco com dados
    (parâmetro banco). Cada
    botão de mensagem abre exatamente um popup de informação.
    Cada subtítulo de categoria abre exatamente um popup de
    informação. Cada botão invisível de gráfico de categoria
    mantém o hub exibido. O botão invisível do gráfico da
    carteira mantém o hub exibido.

    Condições iniciais:
    - Logado na conta de teste, na Home.
    - Banco vazio no caso banco-vazio; uma compra de Bolsa e uma
      compra de Cripto registradas no caso banco-com-dados.
    - Sem internet necessária.

    Aspectos técnicos:
    - Tester não-oficial (`assure_account_exists`/`login`, `tests/assets/login_tester.toml`, banco em `tests/test_output/` sem `--use-official-db`; preexistente reutilizado ou mínimo criado e apagado no teardown); cotações substituídas (0, `_sem_cotacao_ao_vivo`, sem `--visual-check`); popups capturados (`capture_message_boxes`, Cancel/Ok, sem modal nem destrutivo confirmado); seed do caso banco-com-dados por `preparar_banco_grafico_tabela`, sem limpeza.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: não compatível.
      - O caso banco-vazio não escreve nela; o caso
        banco-com-dados semeia compras sem limpeza e é pulado
        pelo marker `official_db_risks_to_be_modified` aplicado
        só a esse parâmetro.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Preparar o banco do caso indicado pelo
       parâmetro banco. O número de corretoras
       registradas é exatamente
       corretoras_esperadas.
    2. Abrir o hub ARCA a partir da página Home. A página ARCA
       é exibida.
    3. Clicar em Button_Msg1. Um popup de informação abre e a
       página ARCA continua exibida.
    4. Clicar em Button_Msg3. Um popup de informação abre e a
       página ARCA continua exibida.
    5. Clicar em Button_Msg4. Um popup de informação abre e a
       página ARCA continua exibida.
    6. Clicar em Button_Msg5. Um popup de informação abre e a
       página ARCA continua exibida.
    7. Clicar em Button_Msg6. Um popup de informação abre e a
       página ARCA continua exibida.
    8. Clicar em Button_Msg7. Um popup de informação abre e a
       página ARCA continua exibida.
    9. Clicar em Label_Subtitulo1_. Um popup de informação abre
       e a página ARCA continua exibida.
    10. Clicar em Label_Subtitulo2_. Um popup de informação abre
       e a página ARCA continua exibida.
    11. Clicar em Label_Subtitulo3_. Um popup de informação
        abre e a página ARCA continua exibida.
    12. Clicar em Label_Subtitulo4_. Um popup de informação
        abre e a página ARCA continua exibida.
    13. Clicar em Button_AcoesENegociosInvisivel. A página ARCA
        continua exibida.
    14. Clicar em Button_RealEstateInvisivel. A página ARCA
        continua exibida.
    15. Clicar em Button_CaixaInvisivel. A página ARCA continua
        exibida.
    16. Clicar em Button_AcoesInternacionaisInvisivel. A página
        ARCA continua exibida.
    17. Clicar em Button_CarteiraInvisivel. A página ARCA
        continua exibida.
    18. Clicar no botão de retorno. A página Home é exibida.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Preparar o banco do caso indicado pelo
    # parâmetro banco </ACTION>
    # <RESULT> O número de corretoras registradas é
    # exatamente corretoras_esperadas </RESULT>
    preparar_banco_grafico_tabela(window, banco)
    corretoras, _ = window.DBManager.GetDataDB(
        "SELECT * FROM Corretoras")
    assert len(corretoras) == corretoras_esperadas, banco
    logger.info("[OK] O número de corretoras registradas é exatamente corretoras_esperadas.")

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
    - Logado na conta de teste, na Home, sem ativos (combo exibe Vazio
      nas 4 categorias).
    - Sem internet necessária.

    Aspectos técnicos:
    - Tester não-oficial (`assure_account_exists`/`login`, `tests/assets/login_tester.toml`, banco em `tests/test_output/` sem `--use-official-db`; preexistente reutilizado ou mínimo criado e apagado no teardown); cotações substituídas (0, `_sem_cotacao_ao_vivo`, sem `--visual-check`).

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: não compatível.
      - Só com conta oficial sem ativos nas 4 categorias; incompatível
        com conta populada.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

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


@pytest.mark.official_db_risks_to_be_modified
def test_arca_detalhe_acoes_com_dados(harness, assure_account_exists,
                                      login):
    """
    Objetivo: abrir a página de detalhe de Ações e Negócios a
    partir do gráfico específico do hub ARCA sobre o banco com
    dados e verificar o estado exato dos botões de modo com
    ativo registrado. O combo de ativos exibe Todos, com PETR4 como opção. Os botões
    de visão geral, de ativo por corretora e de setor estão
    clicáveis e cada clique mantém a página de detalhe
    exibida. O botão de total por corretora não está no
    layout da página de detalhe. É o caso com dados do
    detalhe: o caso banco-vazio das quatro categorias é
    test_arca_paginas_detalhe, e o parametrize não serve aqui
    porque o estado esperado dos botões muda com os dados.

    Condições iniciais:
    - Logado na conta de teste, na Home.
    - Uma compra de Bolsa e uma compra de Cripto registradas.
    - Sem internet necessária.

    Aspectos técnicos:
    - Tester não-oficial (`assure_account_exists`/`login`, `tests/assets/login_tester.toml`, banco em `tests/test_output/` sem `--use-official-db`; preexistente reutilizado ou mínimo criado e apagado no teardown); cotações substituídas (0, `_sem_cotacao_ao_vivo`, sem `--visual-check`); seed por `preparar_banco_grafico_tabela` no caso banco-com-dados, sem limpeza.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: não compatível.
      - Semeia compras sem limpeza nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Preparar o banco com dados. O número de corretoras
       registradas é exatamente dois.
    2. Abrir o hub ARCA a partir da página Home. A página ARCA
       é exibida.
    3. Clicar em Button_AcoesENegociosInvisivel, o botão
       invisível do gráfico de Ações e Negócios. A página ARCA
       continua exibida com o gráfico específico da categoria.
    4. Clicar em Button_EspecificaInvisivel, o botão invisível
       do gráfico específico. A página de detalhe
       AcoesNegocios é exibida.
    5. Verificar ComboBox_Ativos. O combo tem exatamente duas
       opções, o texto atual é exatamente Todos e a segunda
       opção é exatamente PETR4.
    6. Clicar em Button_VisaoGeral. A página de detalhe
       AcoesNegocios continua exibida.
    7. Clicar em Button_AtivoPorCorretora. A página de
       detalhe AcoesNegocios continua exibida.
    8. Clicar em Button_Setor. A página de detalhe
       AcoesNegocios continua exibida.
    9. Verificar Button_TotalDeUserCoinPorCorretora. O botão
       existe, não está no layout da página de detalhe e não
       está clicável.
    10. Clicar no botão de retorno da página de detalhe. A
        página ARCA é exibida.
    11. Clicar no botão de retorno do hub ARCA. A página Home
        é exibida.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Preparar o banco com dados </ACTION>
    # <RESULT> O número de corretoras registradas é
    # exatamente dois </RESULT>
    preparar_banco_grafico_tabela(window, "banco-com-dados")
    corretoras, _ = window.DBManager.GetDataDB(
        "SELECT * FROM Corretoras")
    assert len(corretoras) == 2, "banco-com-dados"
    logger.info("[OK] O número de corretoras registradas é exatamente dois.")

    # <ACTION> Abrir o hub ARCA a partir da página Home </ACTION>
    # <RESULT> A página ARCA é exibida </RESULT>
    ui.go_ARCA_page(window, qtbot, harness.for_visual_check)
    qtbot.wait(500)
    assert nav.page_name(window) == "ARCA"
    logger.info("[OK] A página ARCA é exibida.")

    # <ACTION> Clicar em Button_AcoesENegociosInvisivel, o
    # botão invisível do gráfico de Ações e Negócios </ACTION>
    # <RESULT> O botão está clicável antes do clique e a
    # página ARCA continua exibida depois do clique </RESULT>
    assert nav.is_clickable(window, "Button_AcoesENegociosInvisivel"), \
        "Button_AcoesENegociosInvisivel"
    nav.click(window, qtbot, "Button_AcoesENegociosInvisivel",
              harness.for_visual_check)
    qtbot.wait(300)
    assert nav.page_name(window) == "ARCA", \
        "Button_AcoesENegociosInvisivel"
    logger.info("[OK] O botão está clicável antes do clique e a página ARCA continua exibida depois do clique.")

    # <ACTION> Clicar em Button_EspecificaInvisivel, o botão
    # invisível do gráfico específico </ACTION>
    # <RESULT> O botão está clicável antes do clique e a
    # página de detalhe AcoesNegocios é exibida depois do
    # clique </RESULT>
    assert nav.is_clickable(window, "Button_EspecificaInvisivel"), \
        "Button_EspecificaInvisivel"
    nav.click(window, qtbot, "Button_EspecificaInvisivel",
              harness.for_visual_check)
    qtbot.wait(300)
    assert nav.page_name(window) == "AcoesNegocios"
    logger.info("[OK] O botão está clicável antes do clique e a página de detalhe AcoesNegocios é exibida depois do clique.")

    # <ACTION> Verificar ComboBox_Ativos na página de
    # detalhe </ACTION>
    # <RESULT> O combo existe, tem exatamente duas opções, o
    # texto atual é exatamente Todos e a segunda opção é
    # exatamente PETR4, o ativo registrado com compra </RESULT>
    combo_ativos = nav.widget(window, "ComboBox_Ativos")
    assert combo_ativos is not None, "ComboBox_Ativos"
    assert combo_ativos.count() == 2, "ComboBox_Ativos"
    assert combo_ativos.currentText() == "Todos", "ComboBox_Ativos"
    assert combo_ativos.itemText(1) == "PETR4", "ComboBox_Ativos"
    logger.info("[OK] O combo existe, tem exatamente duas opções, o texto atual é exatamente Todos e a segunda opção é exatamente PETR4, o ativo registrado com compra.")

    for attr in ("Button_VisaoGeral", "Button_AtivoPorCorretora",
                 "Button_Setor"):
        # <ACTION> Clicar no botão de modo indicado por attr
        # com ComboBox_Ativos exibindo o texto Todos </ACTION>
        # <RESULT> O botão está clicável antes do clique e a
        # página de detalhe AcoesNegocios continua exibida
        # depois do clique </RESULT>
        assert nav.is_clickable(window, attr), attr
        nav.click(window, qtbot, attr, harness.for_visual_check)
        qtbot.wait(300)
        assert nav.page_name(window) == "AcoesNegocios", attr
        logger.info("[OK] O botão está clicável antes do clique e a página de detalhe AcoesNegocios continua exibida depois do clique.")

    # <ACTION> Verificar Button_TotalDeUserCoinPorCorretora na
    # página de detalhe </ACTION>
    # <RESULT> O botão existe, não está no layout da página de
    # detalhe, não está clicável e a página de detalhe
    # AcoesNegocios continua exibida </RESULT>
    botao_total = nav.widget(window,
                             "Button_TotalDeUserCoinPorCorretora")
    assert botao_total is not None, "Button_TotalDeUserCoinPorCorretora"
    assert botao_total.window() is not window, \
        "Button_TotalDeUserCoinPorCorretora"
    assert nav.is_clickable(
        window, "Button_TotalDeUserCoinPorCorretora") is False, \
        "Button_TotalDeUserCoinPorCorretora"
    assert nav.page_name(window) == "AcoesNegocios", \
        "Button_TotalDeUserCoinPorCorretora"
    logger.info("[OK] O botão existe, não está no layout da página de detalhe, não está clicável e a página de detalhe AcoesNegocios continua exibida.")

    # <ACTION> Clicar no botão de retorno da página de
    # detalhe </ACTION>
    # <RESULT> O botão de retorno está clicável antes do
    # clique e a página ARCA é exibida depois do clique </RESULT>
    assert nav.is_clickable(window, "Button_Return"), "Button_Return"
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "ARCA"
    logger.info("[OK] O botão de retorno está clicável antes do clique e a página ARCA é exibida depois do clique.")

    # <ACTION> Clicar no botão de retorno do hub ARCA </ACTION>
    # <RESULT> O botão de retorno está clicável antes do
    # clique e a página Home é exibida depois do clique </RESULT>
    assert nav.is_clickable(window, "Button_Return"), "Button_Return"
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Detalhe ARCA AcoesNegocios com dados sem crash.")
