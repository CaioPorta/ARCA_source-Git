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

import pandas as pd
from PyQt5.QtGui import QMovie

import pytest

import core.AnaliseMercadoCaio as AnaliseMercadoCaio
import core.RecomendacoesMercado as Rec
import tests.libs.ui_helpers as ui
from tests.libs.logger_setup import logger


@pytest.fixture(autouse=True)
def _coletores_offline(monkeypatch):
    """Sem rede de verdade: abrir a página 53 dispara a coleta de
    recomendações em thread; sem mock ela bate na TradingView/brapi
    reais e o resultado enfileirado pode cair no teste seguinte
    (QListWidget deletado). Fontes offline = tela coerente."""
    def offline():
        raise Rec.ErroFonte('sem internet (teste)')
    for fonte in Rec.FONTES:
        monkeypatch.setitem(Rec.COLETORES, fonte, offline)


def _resultado_minimo(defasagem=-1, dados_brutos=None, **_kwargs):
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


def _dados_brutos_sinteticos():
    indice = pd.date_range("1999-05-01", periods=330, freq="MS")
    return pd.DataFrame(
        {
            "admissoes": [1000 + i for i in range(330)],
            "desligamentos": [900 + i for i in range(330)],
            "ibovespa": [10000 * (1.01 ** i) for i in range(330)],
        },
        index=indice,
    )


def test_modelo_cabrero_interacoes(harness, assure_account_exists, login,
                                   monkeypatch):
    """
    Objetivo: a página Modelo Cabrero abre, mostra título/controles,
    termina a análise sem travar, recalcula com outra defasagem e
    volta ao menu Análise do Mercado.

    Main test steps:
    1. Home -> Análise do Mercado.
    2. Clicar "Modelo Cabrero": página com título, SpinBox (-1),
       botões Recalcular/Atualizar e status da análise concluída.
    3. Mudar a defasagem para 0 e recalcular: status reflete.
    4. Voltar ao menu Análise do Mercado.
    """
    monkeypatch.setattr(AnaliseMercadoCaio, "analisar", _resultado_minimo)
    window, qtbot = harness.window, harness.qtbot
    ui.visual_sleep(harness.for_visual_check)

    # <ACTION> Home -> Análise do Mercado </ACTION>
    # <RESULT> Menu Análise do Mercado </RESULT>
    ui.go_MercadoDup_page(window, qtbot, harness.for_visual_check)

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

    # <ACTION> Mudar defasagem para 0 e clicar Recalcular </ACTION>
    # <RESULT> Status reflete a nova defasagem </RESULT>
    ui.recalcular_modelo_cabrero(window, qtbot, 0)
    qtbot.waitUntil(
        lambda: window.Button_Recalcular_Mercado53.isEnabled()
        and "+0 meses" in window.Label_Status_Mercado53.text(),
        timeout=10000)
    logger.info("[OK] Modelo Cabrero: interações responderam.")

    # <ACTION> Voltar </ACTION>
    # <RESULT> Menu Análise do Mercado </RESULT>
    ui.go_previous_page(window, qtbot, harness.for_visual_check,
                        "AnaliseMercado")


def test_modelo_cabrero_offline_com_cache(harness, assure_account_exists,
                                           login, monkeypatch, tmp_path):
    """
    Objetivo: com o PC offline mas com cache da última coleta, o app
    não trava, desenha o gráfico com os dados salvos e avisa que
    podem estar desatualizados; ao clicar Atualizar com a rede de
    volta, o aviso some.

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

    def sem_rede(timeout=60):
        raise AnaliseMercadoCaio.ErroColetaDados("sem rede (teste)")

    monkeypatch.setattr(AnaliseMercadoCaio, "coletar_dados", sem_rede)
    window, qtbot = harness.window, harness.qtbot
    ui.visual_sleep(harness.for_visual_check)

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

    # <ACTION> Rede volta e o usuário clica Atualizar dados </ACTION>
    # <RESULT> Status perde o aviso de desatualizado </RESULT>
    monkeypatch.setattr(AnaliseMercadoCaio, "coletar_dados",
                        lambda timeout=60: _dados_brutos_sinteticos())
    ui.atualizar_dados_modelo_cabrero(window, qtbot)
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

    Main test steps:
    1. Apontar o cache para um arquivo inexistente e simular PC
       sem rede.
    2. Abrir o Modelo Cabrero: status de erro coerente indicando
       "Atualizar dados", botões habilitados.
    """
    monkeypatch.setenv("ARCA_ANALISE_MERCADO_CACHE",
                       str(tmp_path / "sem_cache.csv"))

    def sem_rede(timeout=60):
        raise AnaliseMercadoCaio.ErroColetaDados("sem rede (teste)")

    monkeypatch.setattr(AnaliseMercadoCaio, "coletar_dados", sem_rede)
    window, qtbot = harness.window, harness.qtbot
    ui.visual_sleep(harness.for_visual_check)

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

    Main test steps:
    1. Login -> Análise do Mercado -> Modelo Cabrero, sem logar.
    2. Barra de navegação só com o botão Return.
    3. Voltar ao menu Análise do Mercado e depois ao Login.
    """
    monkeypatch.setattr(AnaliseMercadoCaio, "analisar", _resultado_minimo)
    window, qtbot = harness.window, harness.qtbot
    ui.visual_sleep(harness.for_visual_check)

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

    # <ACTION> Voltar de novo </ACTION>
    # <RESULT> Tela de Login </RESULT>
    ui.go_previous_page(window, qtbot, harness.for_visual_check, "Login")


def test_modelo_cabrero_gif_loading(harness, assure_account_exists, login,
                                     monkeypatch):
    """
    Objetivo: enquanto o gráfico está sendo carregado, o gif de
    loading (Updating.gif, como nas outras páginas) fica visível e
    rodando sobre o gráfico; ao terminar a análise, ele some.

    Main test steps:
    1. Abrir o Modelo Cabrero com a análise bloqueada: gif visível
       e movie rodando, botões desabilitados.
    2. Liberar a análise: gif escondido e movie parado, status da
       análise concluída.
    """
    liberar = threading.Event()

    def analisar_bloqueado(defasagem=-1, dados_brutos=None, **_kwargs):
        liberar.wait(timeout=30)
        return _resultado_minimo(defasagem, dados_brutos)

    monkeypatch.setattr(AnaliseMercadoCaio, "analisar", analisar_bloqueado)
    window, qtbot = harness.window, harness.qtbot
    ui.visual_sleep(harness.for_visual_check)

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
