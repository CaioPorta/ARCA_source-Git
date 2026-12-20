"""Testes funcionais (GUI) do painel de recomendações do Modelo Cabrero.

Review da PR #9: nada de HMI mock — usa a HMI verdadeira (fixtures
harness/login, navegação real até a página 53). Só as fontes de dados
são simuladas em COLETORES (sem rede de verdade) e a análise do
gráfico é substituída por um resultado mínimo, como em
test_modelo_cabrero.py.

Padrão do repo: cada teste tem docstring com o objetivo e os
principais passos, e comentários com balizas
# <ACTION> </ACTION> / # </RESULT> </RESULT> no corpo. Interações de
UI ficam em tests/libs/ui_helpers.py (.github/AGENTS.md).
"""
import core.RecomendacoesMercado as Rec
from tests.libs.cabrero_ui_helpers import (
    _abrir_modelo_cabrero, _esperar_coleta,
    filtrar_popup_lista_completa)
from tests.libs.recomendacoes_helpers import (
    instalar_coletores_offline, registro_recomendacao)
import tests.libs.ui_helpers as ui
from tests.libs.logger_setup import logger


def test_painel_sem_internet_nao_trava_e_tela_coerente(
        harness, assure_account_exists, login, monkeypatch):
    """
    Sem internet, o painel não trava e a tela é coerente.

    Condições iniciais:
    - Usuário de teste logado, na Home.
    - Internet não é necessária.
    - As fontes de recomendação estão sem internet.

    Aspectos técnicos:
    - Fixtures: conta e login em banco de teste não oficial (reutilizado
      ou mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Fontes simuladas offline (falha de rede); análise mínima
      substituída.

    Flags:
    - `--visual-check`: janela visível com pausa a cada transição; modal
      e cotação reais podem aparecer/buscar na internet (mocks próprios
      do teste continuam).
    - `--use-official-db`: exige a conta oficial existente; o corpo do
      teste não escreve nela.
    - `--no-teardown`: janela fica aberta até fechar manualmente (só com
      `--visual-check` e um único teste); os demais teardowns rodam,
      limpezas de fixture antes da espera.

    Main test steps:
    1 - Simular falha de rede em todas as fontes e abrir o Modelo Cabrero.
    2 - Esperar a coleta terminar.
    3 - Conferir "Indisponível" nas abas, rótulo honesto e botão desabilitado.
    """
    # <ACTION> Fontes offline e abrir a página do Modelo Cabrero </ACTION>
    instalar_coletores_offline(
        monkeypatch, 'falha de rede/dados: sem internet')
    window, qtbot = _abrir_modelo_cabrero(harness, monkeypatch)

    # <RESULT> Enquanto carrega, botão da lista completa desabilitado </RESULT>
    assert not window.Button_ListaCompleta53.isEnabled()
    logger.info("[OK] Enquanto carrega, botão da lista completa desabilitado.")

    # <ACTION> Esperar a coleta terminar </ACTION>
    _esperar_coleta(window, qtbot)

    # <RESULT> Cada aba mostra "Indisponível: ...", o rótulo não finge
    # sucesso e o botão continua desabilitado (nada pra listar) </RESULT>
    for fonte in Rec.FONTES:
        textos = ui.recomendacoes_textos(window, fonte)
        assert textos and textos[0].startswith('Indisponível:')
    assert 'indisponíveis' in window.Label_Recomendacoes53.text()
    assert not window.Button_ListaCompleta53.isEnabled()
    logger.info("[OK] Painel sem internet: tela coerente, sem travar.")


def test_painel_com_dados_e_botao_lista_completa(
        harness, assure_account_exists, login, monkeypatch):
    """
    Com dados, Top 10/★ aparecem e o botão abre a lista completa.

    Condições iniciais:
    - Usuário de teste logado, na Home.
    - Internet não é necessária.
    - Recomendações disponíveis: PETR4 nas duas fontes e VALE3 no
      TradingView.

    Aspectos técnicos:
    - Fixtures: conta e login em banco de teste não oficial (reutilizado
      ou mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Fontes simuladas com registros sintéticos; análise mínima
      substituída.

    Flags:
    - `--visual-check`: janela visível com pausa a cada transição; modal
      e cotação reais podem aparecer/buscar na internet (mocks próprios
      do teste continuam).
    - `--use-official-db`: exige a conta oficial existente; o corpo do
      teste não escreve nela.
    - `--no-teardown`: janela fica aberta até fechar manualmente (só com
      `--visual-check` e um único teste); os demais teardowns rodam,
      limpezas de fixture antes da espera.

    Main test steps:
    1 - Simular as fontes com PETR4 convergente e abrir o Modelo Cabrero.
    2 - Esperar a coleta e conferir Top 10, ★ e botão habilitado.
    3 - Clicar "Ver lista completa" e conferir o popup real e seus filtros.
    """
    # <ACTION> Fontes com dados e abrir a página do Modelo Cabrero </ACTION>
    monkeypatch.setitem(
        Rec.COLETORES, Rec.FONTE_TRADINGVIEW,
        lambda: [registro_recomendacao('PETR4', Rec.FONTE_TRADINGVIEW, 0.6, preco=10.0),
                 registro_recomendacao('VALE3', Rec.FONTE_TRADINGVIEW, -0.6, preco=10.0)])
    monkeypatch.setitem(
        Rec.COLETORES, Rec.FONTE_BRAPI,
        lambda: [registro_recomendacao('PETR4', Rec.FONTE_BRAPI, 0.4, preco=10.0)])
    window, qtbot = _abrir_modelo_cabrero(harness, monkeypatch)
    _esperar_coleta(window, qtbot)

    # <RESULT> Top 10 com ★ no convergente e botão habilitado </RESULT>
    textos = ui.recomendacoes_textos(window, Rec.FONTE_TRADINGVIEW)
    assert any('Top 10 Compra' in t for t in textos)
    assert any(t.startswith('★ PETR4') for t in textos)
    assert window.Button_ListaCompleta53.isEnabled()
    logger.info("[OK] Top 10 com ★ no convergente e botão habilitado.")

    # <ACTION> Clicar "Ver lista completa" e filtrar no popup </ACTION>

    total, filtrado, venda = ui.interagir_popup_lista_completa(
        window, qtbot, filtrar_popup_lista_completa,
        harness.for_visual_check)

    # <RESULT> Popup lista tudo; busca e filtro de recomendação funcionam </RESULT>
    assert total == 3
    assert filtrado[0] == 2 and 'PETR4' in filtrado[1]
    assert venda[0] == 1 and 'VALE3' in venda[1]
    logger.info("[OK] Painel com dados: Top 10, ★, popup e filtros.")


def test_token_brapi_inserido_pela_gui(
        harness, assure_account_exists, login, monkeypatch, tmp_path):
    """
    Token da brapi entra pela GUI, persiste e pode ser removido.

    Condições iniciais:
    - Usuário de teste logado, na Home.
    - Internet não é necessária.
    - Nenhum token da brapi salvo.

    Aspectos técnicos:
    - Fixtures: conta e login em banco de teste não oficial (reutilizado
      ou mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Token isolado em `tmp_path` (real de `~/.arca` intocado); fontes
      simuladas com PETR4, análise mínima.

    Flags:
    - `--visual-check`: janela visível com pausa a cada transição; modal
      e cotação reais podem aparecer/buscar na internet (mocks próprios
      do teste continuam).
    - `--use-official-db`: exige a conta oficial existente; o corpo do
      teste não escreve nela.
    - `--no-teardown`: janela fica aberta até fechar manualmente (só com
      `--visual-check` e um único teste); os demais teardowns rodam,
      limpezas de fixture antes da espera.

    Main test steps:
    1 - Abrir o Modelo Cabrero sem token salvo.
    2 - Inserir o token pelo botão/diálogo (campo password, vazio).
    3 - Conferir salvo local, botão "configurado" e recoletar.
    4 - Remover deixando o campo vazio e conferir.
    """
    # <ACTION> Token isolado em tmp, fontes simuladas, abrir a página </ACTION>
    caminho = str(tmp_path / 'brapi_token')
    monkeypatch.setattr(Rec, 'caminho_token_brapi', lambda: caminho)
    monkeypatch.setitem(
        Rec.COLETORES, Rec.FONTE_TRADINGVIEW,
        lambda: [registro_recomendacao('PETR4', Rec.FONTE_TRADINGVIEW, 0.6, preco=10.0)])
    monkeypatch.setitem(
        Rec.COLETORES, Rec.FONTE_BRAPI,
        lambda: [registro_recomendacao('PETR4', Rec.FONTE_BRAPI, 0.4, preco=10.0)])
    window, qtbot = _abrir_modelo_cabrero(harness, monkeypatch)
    _esperar_coleta(window, qtbot)

    # <RESULT> Botão indica token não configurado </RESULT>
    assert 'não configurado' in window.Button_TokenBrapi53.text()
    assert Rec.carregar_token_brapi() is None
    logger.info("[OK] Botão indica token não configurado.")

    # <ACTION> Inserir o token pelo diálogo da GUI </ACTION>
    dialogo = ui.interagir_dialogo_token_brapi(
        window, qtbot, 'token-de-teste', harness.for_visual_check)
    _esperar_coleta(window, qtbot)

    # <RESULT> Campo password e vazio; token salvo; botão configurado </RESULT>
    from PyQt5.QtWidgets import QLineEdit
    assert dialogo['echo'] == QLineEdit.Password
    assert dialogo['preenchido'] == ''
    assert Rec.carregar_token_brapi() == 'token-de-teste'
    assert 'configurado' in window.Button_TokenBrapi53.text()
    assert 'não configurado' not in window.Button_TokenBrapi53.text()
    logger.info("[OK] Campo password e vazio; token salvo; botão configurado.")

    # <ACTION> Remover deixando o campo vazio </ACTION>
    ui.interagir_dialogo_token_brapi(
        window, qtbot, '', harness.for_visual_check)
    _esperar_coleta(window, qtbot)

    # <RESULT> Token removido e botão volta a não configurado </RESULT>
    assert Rec.carregar_token_brapi() is None
    assert 'não configurado' in window.Button_TokenBrapi53.text()
    logger.info("[OK] Token brapi pela GUI: inserir, persistir, remover.")
