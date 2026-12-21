"""Teste funcional (GUI) da página Análise do Mercado — Modelo Cabrero.

Só interações: navegar até a página, conferir o que é mostrado
(título, SpinBox de defasagem, botões, status), mudar a defasagem,
recalcular, atualizar os dados e voltar. O conteúdo do gráfico não
é testado.

A coleta/análise é substituída por dados mínimos/sintéticos para o
teste não depender de rede (Ipeadata) — o que se exercita é a
interface respondendo, usando as fixtures existentes (harness/login)
e as helpers de tests/libs/ui_helpers.py.
"""
import threading

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QMovie

import pytest

import core.AnaliseMercadoCaio as AnaliseMercadoCaio
from tests.libs.recomendacoes_helpers import (
    _dados_brutos_sinteticos, _resultado_minimo, coletar_sem_rede,
    criar_analisar_bloqueado)
import tests.libs.ui_helpers as ui
from tests.libs.logger_setup import logger

# Coletores offline em todos os testes deste arquivo (fixture em
# tests/functional/ui/workflow/conftest.py; antes era autouse aqui).
pytestmark = pytest.mark.usefixtures("_coletores_offline")


def test_modelo_cabrero_interacoes(harness, assure_account_exists, login,
                                   monkeypatch):
    """
    Objetivo: a página Modelo Cabrero abre, mostra título/controles,
    termina a análise sem travar, recalcula com outra defasagem e
    volta ao menu Análise do Mercado.

    Condições iniciais:
    - Usuário de teste logado, na Home.
    - Internet não é necessária.

    Aspectos técnicos:
    - Fixtures: conta e login em banco de teste não oficial (reutilizado
      ou mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Análise substituída pelo resultado mínimo; coletores offline, sem
      fonte real.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: compatível.
      - O corpo do teste não escreve nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Home -> Análise do Mercado.
    2. Clicar "Modelo Cabrero": página com título, SpinBox (-1),
       botões Recalcular/Atualizar e status da análise concluída.
    3. Mudar a defasagem para 0 e recalcular: status reflete.
    4. Voltar ao menu Análise do Mercado.
    """
    monkeypatch.setattr(AnaliseMercadoCaio, "analisar", _resultado_minimo)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Home -> Análise do Mercado </ACTION>
    # <RESULT> Menu Análise do Mercado </RESULT>
    ui.go_MercadoDup_page(window, qtbot, harness.for_visual_check)
    logger.info("[OK] Menu Análise do Mercado.")

    # <ACTION> Clicar "Modelo Cabrero" </ACTION>
    # <RESULT> Página AnaliseMercadoCaio com título/controles e, ao
    # fim da análise (mockada), status fora de "carregando" com o
    # botão Recalcular habilitado de novo </RESULT>
    ui.go_ModeloCabrero_page(window, qtbot, harness.for_visual_check)
    assert "Modelo Cabrero" in window.Label_Titulo.text()
    assert window.SpinBox_Defasagem_Mercado53.value() == -1
    assert window.Button_Recalcular_Mercado53.text().startswith("Recalcular")
    assert window.Button_Atualizar_Mercado53.text() == "Atualizar dados"
    qtbot.waitUntil(
        lambda: window.Button_Recalcular_Mercado53.isEnabled(), timeout=10000)
    assert "MM8" in window.Label_Status_Mercado53.text()
    # A explicação do gráfico fica dentro da coluna do gráfico
    # (painel esquerdo), não centralizada na página inteira.
    painel = window.Painel_Grafico53
    explicacao = window.Label_Status_Mercado53
    assert explicacao.parentWidget() is painel
    assert explicacao.geometry().right() <= painel.width()
    assert explicacao.geometry().center().x() < painel.width()
    # Logado, a barra de navegação é a completa (não só o Return).
    assert window.Button_Home in ui.header_widgets(window)
    assert window.Button_Perfil in ui.header_widgets(window)
    logger.info("[OK] Página AnaliseMercadoCaio com título/controles e, ao fim da análise (mockada), status fora de \"carregando\" com o botão Recalcular habilitado de novo.")

    # <ACTION> Mudar defasagem para 0 e clicar Recalcular </ACTION>
    # <RESULT> Status reflete a nova defasagem </RESULT>
    ui.recalcular_modelo_cabrero(window, qtbot, 0,
                                 harness.for_visual_check)
    qtbot.waitUntil(
        lambda: window.Button_Recalcular_Mercado53.isEnabled()
        and "+0 meses" in window.Label_Status_Mercado53.text(),
        timeout=10000)
    logger.info("[OK] Modelo Cabrero: interações responderam.")

    # <ACTION> Voltar </ACTION>
    # <RESULT> Menu Análise do Mercado </RESULT>
    ui.go_previous_page(window, qtbot, harness.for_visual_check,
                        "AnaliseMercado")
    logger.info("[OK] Menu Análise do Mercado.")


def test_modelo_cabrero_offline_com_cache(harness, assure_account_exists,
                                           login, monkeypatch, tmp_path):
    """
    Objetivo: com o PC offline mas com cache da última coleta, o app
    não trava, desenha o gráfico com os dados salvos e avisa que
    podem estar desatualizados; ao clicar Atualizar com a rede de
    volta, o aviso some.

    Condições iniciais:
    - Usuário de teste logado, na Home.
    - Internet não é necessária.
    - Dados da análise já salvos disponíveis, mesmo sem internet.

    Aspectos técnicos:
    - Fixtures: conta e login em banco de teste não oficial (reutilizado
      ou mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Cache sintético em `tmp_path` (`ARCA_ANALISE_MERCADO_CACHE`);
      coleta simulada offline.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: compatível.
      - O corpo do teste não escreve nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Salvar cache sintético e simular PC sem rede.
    2. Abrir o Modelo Cabrero: status avisa "Sem conexão" e dados
       desatualizados, botões habilitados.
    3. Rede volta, clicar "Atualizar dados": aviso some.
    """
    cache = tmp_path / "analise_mercado_caio.csv"
    monkeypatch.setenv("ARCA_ANALISE_MERCADO_CACHE", str(cache))
    AnaliseMercadoCaio.salvar_cache(_dados_brutos_sinteticos(),
                                    caminho=str(cache))

    monkeypatch.setattr(AnaliseMercadoCaio, "coletar_dados",
                        coletar_sem_rede)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Home -> Análise do Mercado -> Modelo Cabrero (offline,
    # com cache) </ACTION>
    # <RESULT> Gráfico com os dados do cache, status avisando que
    # podem estar desatualizados e botões habilitados </RESULT>
    ui.go_MercadoDup_page(window, qtbot, harness.for_visual_check)
    ui.go_ModeloCabrero_page(window, qtbot, harness.for_visual_check)
    qtbot.waitUntil(
        lambda: window.Button_Atualizar_Mercado53.isEnabled()
        and "desatualizados" in window.Label_Status_Mercado53.text(),
        timeout=10000)
    assert "Sem conexão" in window.Label_Status_Mercado53.text()
    assert window.Button_Recalcular_Mercado53.isEnabled()
    logger.info("[OK] Gráfico com os dados do cache, status avisando que podem estar desatualizados e botões habilitados.")

    # <ACTION> Rede volta e o usuário clica Atualizar dados </ACTION>
    # <RESULT> Status perde o aviso de desatualizado </RESULT>
    monkeypatch.setattr(AnaliseMercadoCaio, "coletar_dados",
                        lambda timeout=60: _dados_brutos_sinteticos())
    ui.atualizar_dados_modelo_cabrero(
        window, qtbot, harness.for_visual_check)
    qtbot.waitUntil(
        lambda: window.Button_Atualizar_Mercado53.isEnabled()
        and "desatualizados" not in window.Label_Status_Mercado53.text()
        and "MM" in window.Label_Status_Mercado53.text(),
        timeout=10000)
    logger.info("[OK] Modelo Cabrero offline com cache + atualizar.")


def test_modelo_cabrero_offline_sem_cache(harness, assure_account_exists,
                                           login, monkeypatch, tmp_path):
    """
    Objetivo: com o PC offline e sem cache nenhum, a página mostra
    uma mensagem de erro coerente e os botões voltam a ficar
    habilitados (o app não trava).

    Condições iniciais:
    - Usuário de teste logado, na Home.
    - Internet não é necessária.
    - Nenhum dado da análise salvo.
    - Sem internet.

    Aspectos técnicos:
    - Fixtures: conta e login em banco de teste não oficial (reutilizado
      ou mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Cache em arquivo inexistente em `tmp_path`; coleta simulada
      offline.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: compatível.
      - O corpo do teste não escreve nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Apontar o cache para um arquivo inexistente e simular PC
       sem rede.
    2. Abrir o Modelo Cabrero: status de erro coerente indicando
       "Atualizar dados", botões habilitados.
    """
    monkeypatch.setenv("ARCA_ANALISE_MERCADO_CACHE",
                       str(tmp_path / "sem_cache.csv"))

    monkeypatch.setattr(AnaliseMercadoCaio, "coletar_dados",
                        coletar_sem_rede)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Home -> Análise do Mercado -> Modelo Cabrero (offline,
    # sem cache) </ACTION>
    # <RESULT> Mensagem de erro coerente e botões habilitados
    # (app não trava) </RESULT>
    ui.go_MercadoDup_page(window, qtbot, harness.for_visual_check)
    ui.go_ModeloCabrero_page(window, qtbot, harness.for_visual_check)
    qtbot.waitUntil(
        lambda: window.Button_Atualizar_Mercado53.isEnabled()
        and "Não foi possível carregar" in window.Label_Status_Mercado53.text(),
        timeout=10000)
    assert "Atualizar dados" in window.Label_Status_Mercado53.text()
    assert window.Button_Recalcular_Mercado53.isEnabled()
    logger.info("[OK] Modelo Cabrero offline sem cache: erro coerente.")


def test_modelo_cabrero_sem_login_so_botao_return(harness, monkeypatch):
    """
    Objetivo: sem login, a barra de navegação do Modelo Cabrero tem
    apenas o botão de voltar (como nas outras páginas deslogadas);
    o voltar retorna ao menu Análise do Mercado e depois ao Login.

    Condições iniciais:
    - App na página de Login, sem login.
    - Internet não é necessária.

    Aspectos técnicos:
    - Banco de teste não oficial; cotações substituídas.
    - Análise substituída pelo resultado mínimo; coletores offline.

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
    1. Login -> Análise do Mercado -> Modelo Cabrero, sem logar.
    2. Barra de navegação só com o botão Return.
    3. Voltar ao menu Análise do Mercado e depois ao Login.
    """
    monkeypatch.setattr(AnaliseMercadoCaio, "analisar", _resultado_minimo)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Login -> Análise do Mercado -> Modelo Cabrero (sem
    # logar) </ACTION>
    # <RESULT> Página AnaliseMercadoCaio aberta deslogado, barra de
    # navegação apenas com o botão Return </RESULT>
    assert not window.LoggedIn
    ui.go_Analise_without_login_page(window, qtbot,
                                     harness.for_visual_check)
    ui.go_ModeloCabrero_page(window, qtbot, harness.for_visual_check)
    qtbot.waitUntil(
        lambda: window.Button_Recalcular_Mercado53.isEnabled(),
        timeout=10000)
    assert ui.header_widgets(window) == [window.Button_Return]
    logger.info("[OK] Modelo Cabrero sem login: só botão Return.")

    # <ACTION> Voltar </ACTION>
    # <RESULT> Menu Análise do Mercado </RESULT>
    ui.go_previous_page(window, qtbot, harness.for_visual_check,
                        "AnaliseMercado")
    logger.info("[OK] Menu Análise do Mercado.")

    # <ACTION> Voltar de novo </ACTION>
    # <RESULT> Tela de Login </RESULT>
    ui.go_previous_page(window, qtbot, harness.for_visual_check, "Login")
    logger.info("[OK] Tela de Login.")


def test_modelo_cabrero_gif_loading(harness, assure_account_exists, login,
                                     monkeypatch):
    """
    Objetivo: enquanto o gráfico está sendo carregado, o gif de
    loading (Updating.gif, como nas outras páginas) fica visível e
    rodando sobre o gráfico; ao terminar a análise, ele some.

    Condições iniciais:
    - Usuário de teste logado, na Home.
    - Internet não é necessária.

    Aspectos técnicos:
    - Fixtures: conta e login em banco de teste não oficial (reutilizado
      ou mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Análise bloqueada até o teste liberar; coletores offline.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: compatível.
      - O corpo do teste não escreve nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Abrir o Modelo Cabrero com a análise bloqueada: gif visível
       e movie rodando, botões desabilitados.
    2. Liberar a análise: gif escondido e movie parado, status da
       análise concluída.
    """
    liberar = threading.Event()

    monkeypatch.setattr(AnaliseMercadoCaio, "analisar",
                        criar_analisar_bloqueado(liberar))
    window, qtbot = harness.window, harness.qtbot

    try:
        # <ACTION> Home -> Análise do Mercado -> Modelo Cabrero, com
        # a análise ainda carregando </ACTION>
        # <RESULT> Gif de loading visível e rodando sobre o gráfico,
        # botões desabilitados </RESULT>
        ui.go_MercadoDup_page(window, qtbot, harness.for_visual_check)
        ui.go_ModeloCabrero_page(window, qtbot, harness.for_visual_check)
        qtbot.waitUntil(
            lambda: window.Gif_Loading_Mercado53.isVisible()
            and window.Movie_Loading_Mercado53.state()
            == QMovie.MovieState.Running,
            timeout=10000)
        assert not window.Button_Recalcular_Mercado53.isEnabled()
        assert not window.Button_Atualizar_Mercado53.isEnabled()
        logger.info("[OK] Gif de loading visível e rodando sobre o gráfico, botões desabilitados.")

        # <ACTION> Análise termina </ACTION>
        # <RESULT> Gif escondido e movie parado, status da análise
        # concluída e botões habilitados </RESULT>
        liberar.set()
        qtbot.waitUntil(
            lambda: window.Button_Recalcular_Mercado53.isEnabled()
            and "MM8" in window.Label_Status_Mercado53.text(),
            timeout=10000)
        assert not window.Gif_Loading_Mercado53.isVisible()
        assert window.Movie_Loading_Mercado53.state() \
            == QMovie.MovieState.NotRunning
        logger.info("[OK] Modelo Cabrero: gif de loading mostra e some.")
    finally:
        liberar.set()


def test_modelo_cabrero_grafico_dinamico(harness, assure_account_exists,
                                         login, monkeypatch):
    """
    Objetivo: o gráfico do Modelo Cabrero é dinâmico: toolbar de
    zoom/pan presente, checkboxes mostram/ocultam curva e legenda,
    e o home da toolbar volta à vista inteira depois de um zoom.

    Condições iniciais:
    - Usuário de teste logado, na Home.
    - Internet não é necessária.

    Aspectos técnicos:
    - Fixtures: conta e login em banco de teste não oficial; análise
      substituída pelo resultado mínimo; coletores offline.

    Flags:
    - `--visual-check`: compatível.
    - `--use-official-db`: compatível.
      - O corpo do teste não escreve nela.
    - `--no-teardown`: compatível.

    Main test steps:
    1. Abrir o Modelo Cabrero: toolbar e checkboxes visíveis, todas
       as caixas marcadas.
    2. Desmarcar Emprego e Legenda: curva e legenda somem; remarcar
       Emprego: curva volta.
    3. Zoom manual no eixo e home da toolbar: vista inteira volta.
    """
    monkeypatch.setattr(AnaliseMercadoCaio, "analisar", _resultado_minimo)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Home -> Análise do Mercado -> Modelo Cabrero </ACTION>
    # <RESULT> Toolbar e checkboxes do gráfico visíveis e marcados </RESULT>
    ui.go_MercadoDup_page(window, qtbot, harness.for_visual_check)
    ui.go_ModeloCabrero_page(window, qtbot, harness.for_visual_check)
    qtbot.waitUntil(
        lambda: window.Button_Recalcular_Mercado53.isEnabled(),
        timeout=10000)
    assert window.Toolbar_Grafico53.isVisible()
    assert set(window.Checkboxes_Grafico53) == {
        'emprego', 'ibovespa', 'cruzamentos', 'eventos', 'legenda',
        'grade'}
    assert all(caixa.isChecked()
               for caixa in window.Checkboxes_Grafico53.values())
    logger.info("[OK] Toolbar e checkboxes do gráfico visíveis e marcados.")

    # <ACTION> Desmarcar Emprego e Legenda </ACTION>
    # <RESULT> Curva do emprego e legenda ocultas </RESULT>
    qtbot.mouseClick(window.Checkboxes_Grafico53['emprego'],
                     Qt.LeftButton)
    qtbot.mouseClick(window.Checkboxes_Grafico53['legenda'],
                     Qt.LeftButton)
    assert not window.Artistas_Grafico53['emprego'][0].get_visible()
    assert not window.Artistas_Grafico53['legenda'][0].get_visible()
    assert window.Artistas_Grafico53['ibovespa'][0].get_visible()
    logger.info("[OK] Curva do emprego e legenda ocultas.")

    # <ACTION> Remarcar Emprego </ACTION>
    # <RESULT> Curva do emprego visível de novo </RESULT>
    qtbot.mouseClick(window.Checkboxes_Grafico53['emprego'],
                     Qt.LeftButton)
    assert window.Artistas_Grafico53['emprego'][0].get_visible()
    logger.info("[OK] Curva do emprego visível de novo.")

    # <ACTION> Zoom manual no eixo e home da toolbar </ACTION>
    # <RESULT> Vista inteira restaurada </RESULT>
    eixo = window.Figura_Mercado53.axes[0]
    vista_inteira = eixo.get_xlim()
    eixo.set_xlim(vista_inteira[0], vista_inteira[0]
                  + (vista_inteira[1] - vista_inteira[0]) / 4)
    window.Toolbar_Grafico53.home()
    assert eixo.get_xlim() == vista_inteira
    logger.info("[OK] Vista inteira restaurada.")
