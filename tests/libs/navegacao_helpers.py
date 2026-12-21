# -*- coding: utf-8 -*-
"""Helpers de navegação/header/atalhos dos testes de UI.

Composições exatas do header, abertura de cada página (usada como
dado dos casos parametrizados), seeds mínimos e envio de tecla.
Antes moravam em test_nav_atalhos_header.py (e _seed_bolsa também
em test_nav_trades_bolsa_bancos.py, duplicado).
"""
from datetime import datetime

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav


# Todos os widgets que PutHeader cria, na ordem de criação. O
# header de cada página é um subconjunto ordenado desta lista.
_HEADER_ATTRS = (
    "Button_Return",
    "Button_Home",
    "Button_ShowHideValues",
    "Label_Patrimonio",
    "TextBox_Patrimonio",
    "Label_Rendimento",
    "TextBox_Rendimento",
    "Button_Sair",
    "Button_AttCotacoesManuais",
    "Button_AttCotacoes",
    "Button_Perfil",
    "Button_Currency",
)

# Composições exatas de header, na ordem do HBoxLayout_Header.
_HEADER_VAZIO = ()
_HEADER_SO_RETURN = ("Button_Return",)
_HEADER_HOME = (
    "Button_AttCotacoes",
    "Button_ShowHideValues",
    "Label_Patrimonio",
    "TextBox_Patrimonio",
    "Label_Rendimento",
    "TextBox_Rendimento",
    "Button_Sair",
    "Button_Perfil",
)
_HEADER_COMPLETO = (
    "Button_Return",
    "Button_AttCotacoes",
    "Button_Home",
    "Button_ShowHideValues",
    "Label_Patrimonio",
    "TextBox_Patrimonio",
    "Label_Rendimento",
    "TextBox_Rendimento",
    "Button_AttCotacoesManuais",
    "Button_Perfil",
)
_HEADER_SEM_MANUAIS = (
    "Button_Return",
    "Button_AttCotacoes",
    "Button_Home",
    "Button_ShowHideValues",
    "Label_Patrimonio",
    "TextBox_Patrimonio",
    "Label_Rendimento",
    "TextBox_Rendimento",
    "Button_Perfil",
)
_HEADER_PERFIL = (
    "Button_Return",
    "Button_AttCotacoes",
    "Button_Home",
    "Button_ShowHideValues",
    "Label_Patrimonio",
    "TextBox_Patrimonio",
    "Label_Rendimento",
    "TextBox_Rendimento",
    "Button_AttCotacoesManuais",
    "Button_Currency",
)
_HEADER_INSERCAO_MANUAIS = (
    "Button_Return",
    "Button_Home",
    "Button_ShowHideValues",
    "Label_Patrimonio",
    "TextBox_Patrimonio",
    "Label_Rendimento",
    "TextBox_Rendimento",
    "Button_AttCotacoesManuais",
    "Button_Perfil",
)


def _header_attrs(window):
    """Nomes dos atributos dos widgets do header, na ordem."""
    nomes = {id(getattr(window, nome)): nome
             for nome in _HEADER_ATTRS}
    return tuple(nomes.get(id(widget), type(widget).__name__)
                 for widget in ui.header_widgets(window))


def _pressionar(window, qtbot, tecla, for_visual_check):
    """Enviar a tecla para a janela principal, com o foco nela.

    O foco vai para a janela antes da tecla: com o foco num campo
    de texto, a letra é digitada no campo e não chega ao
    keyPressEvent da janela, que é o comportamento verificado no
    teste de digitação em campo.
    """
    window.setFocus()
    qtbot.keyClick(window, tecla)
    QApplication.instance().processEvents()
    ui.visual_sleep(for_visual_check)


def _pressionar_botao_mouse(window, qtbot, botao, alvo,
                            for_visual_check):
    """Pressionar um botão lateral do mouse sobre um widget.

    O alvo é o nome do atributo do widget que recebe o clique,
    para provar que o atalho vale em qualquer ponto da janela,
    não só sobre o botão Return.
    """
    qtbot.mouseClick(getattr(window, alvo), botao)
    QApplication.instance().processEvents()
    ui.visual_sleep(for_visual_check)


def _pressionar_botao_voltar_mouse(window, qtbot, alvo,
                                   for_visual_check):
    """Pressionar o botão voltar do mouse (botão 4)."""
    _pressionar_botao_mouse(window, qtbot, Qt.BackButton, alvo,
                            for_visual_check)


def _pressionar_botao_avancar_mouse(window, qtbot, alvo,
                                    for_visual_check):
    """Pressionar o botão avançar do mouse (botão 5)."""
    _pressionar_botao_mouse(window, qtbot, Qt.ForwardButton, alvo,
                            for_visual_check)


def _desativar_botao_return(window):
    """Desabilitar o botão Return do header."""
    window.Button_Return.setEnabled(False)


def _seed_bolsa(window):
    window.DBManager.AddCorretora("Bolsa", "XP", "BRL")
    window.DBManager.AddAtivo("PETR4", "Manual", "Ações e Negócios",
                              "Ações Nacionais", "Financiamento", 0.0,
                              "XP", "Bolsa")


def _seed_cripto(window):
    window.DBManager.AddCorretora("Cripto", "Binance", "USD")


def _seed_banco(window):
    window.DBManager.AddBanco("Bradesco", "BRL", None, None)


def preparar_banco_grafico_tabela(window, banco):
    """Preparar o banco do caso parametrizado gráfico/tabela.

    ``banco-vazio`` não semeia nada: a página de gráfico ou de
    tabela abre sobre a conta sem corretora, sem ativo e sem
    operação. ``banco-com-dados`` semeia uma compra de Bolsa
    (XP, PETR4 com cotação manual) e uma compra de Cripto
    (Binance, BTC), os mesmos nomes dos seeds mínimos, para a
    mesma página abrir sobre dados registrados. O ramo fica
    aqui, no setup; o corpo do teste é o mesmo nos dois casos,
    sem ``if``, e o resultado esperado de cada caso vai como
    parâmetro do ``parametrize``.
    """
    if banco == "banco-vazio":
        return
    assert banco == "banco-com-dados", banco
    window.DBManager.AddCorretora("Bolsa", "XP", "BRL")
    window.DBManager.AddAtivo("PETR4", "Manual", "Ações e Negócios",
                              "Ações Nacionais", "Financiamento",
                              25.50, "XP", "Bolsa")
    window.DBManager.AddOperacao_Bolsa(
        Corretora="XP",
        data=datetime(2024, 3, 15, 10, 30, 0),
        Preco_text="25.50",
        Qqt_text="100",
        ativo="PETR4",
        TipoDeOperacao="Compra",
        TaxaB3_text="0.0048",
        Corretagem_text="2.50",
        Obs_text="",
    )
    window.DBManager.AddCorretora("Cripto", "Binance", "USD")
    window.DBManager.AddOperacao_Cripto(
        Corretora="Binance",
        data=datetime(2024, 3, 15, 10, 30, 0),
        Preco_text="50000.00",
        Qqt_text="0.01",
        ativo="BTC",
        TipoDeOperacao="Compra",
        Taxa_text="1.50",
        MoedaDaTaxa_text="USD",
        Conversao_text="1.0",
        Par_Esquerda_text="BTC",
        Par_Direita_text="USD",
        Obs_text="",
    )
    # Sem cotação do BTC o patrimônio da Binance é -1 (cotação
    # zero vira -1 em GetCotacao) e os gráficos do hub abrem
    # sobre patrimônio negativo; a cotação manual deixa o
    # caso com dados no estado normal de uma conta populada.
    window.DBManager.UpdateCotacao("BTC", 50000.00, "Cripto")
    # O estoque de USD da compra também entra no patrimônio da
    # Binance; sem linha de cotação do USD ele é -1 pelo mesmo
    # motivo. A linha manual é o estado de uma conta populada
    # com cotações inseridas manualmente.
    cotacao_usd, _ = window.DBManager.GetDataDB(
        "SELECT * FROM Cotações WHERE Ativo = (?)", [("USD")])
    if len(cotacao_usd) == 0:
        window.DBManager.AddRowInCurrentDB(
            "Cotações", [("Modo", "Manual"),
                         ("DataDeAtualização",
                          datetime(2024, 3, 15, 10, 30, 0)),
                         ("Ativo", "USD"),
                         ("Cotação", 1.0)])


def _clicar(window, qtbot, attr, for_visual_check):
    assert nav.is_clickable(window, attr), attr
    nav.click(window, qtbot, attr, for_visual_check)


def _abrir_login(harness):
    pass


def _abrir_auxilio_senha(harness):
    ui.go_Esqueci_senha_without_login_page(
        harness.window, harness.qtbot, harness.for_visual_check)


def _abrir_criar_usuario(harness):
    ui.go_Criar_usuario_without_login_page(
        harness.window, harness.qtbot, harness.for_visual_check)


def _abrir_importar_usuario(harness):
    ui.go_Importar_usuario_without_login_page(
        harness.window, harness.qtbot, harness.for_visual_check)


def _abrir_analise_mercado(harness):
    ui.go_Analise_without_login_page(
        harness.window, harness.qtbot, harness.for_visual_check)


def _abrir_home(harness):
    pass


def _abrir_negociacoes(harness):
    ui.go_Trades_page(harness.window, harness.qtbot,
                      harness.for_visual_check)


def _abrir_arca(harness):
    ui.go_ARCA_page(harness.window, harness.qtbot,
                    harness.for_visual_check)
    harness.qtbot.wait(500)


def _abrir_desempenho(harness):
    ui.go_Desempenho_page(harness.window, harness.qtbot,
                          harness.for_visual_check)


def _abrir_tributacao(harness):
    ui.go_Tributacao_page(harness.window, harness.qtbot,
                          harness.for_visual_check)


def _abrir_mercado_dup(harness):
    ui.go_MercadoDup_page(harness.window, harness.qtbot,
                          harness.for_visual_check)


def _abrir_bolsa(harness):
    _abrir_negociacoes(harness)
    ui.go_Trades_Bolsa_page(harness.window, harness.qtbot,
                            harness.for_visual_check)


def _abrir_cripto(harness):
    _abrir_negociacoes(harness)
    ui.go_Trades_Criptomoedas_page(harness.window, harness.qtbot,
                                   harness.for_visual_check)


def _abrir_bancos(harness):
    _seed_banco(harness.window)
    _abrir_negociacoes(harness)
    _clicar(harness.window, harness.qtbot, "Button_Bancos",
            harness.for_visual_check)


def _abrir_registros_bolsa(harness):
    _seed_bolsa(harness.window)
    _abrir_bolsa(harness)
    _clicar(harness.window, harness.qtbot, "Button_AlterarOPBolsa",
            harness.for_visual_check)


def _abrir_registros_cripto(harness):
    _seed_cripto(harness.window)
    _abrir_cripto(harness)
    _clicar(harness.window, harness.qtbot,
            "Button_AlterarOPCriptomoedas", harness.for_visual_check)


def _abrir_perfil(harness):
    ui.go_Perfil_page(harness.window, harness.qtbot,
                      harness.for_visual_check)


def _abrir_insercao_manuais(harness):
    _abrir_arca(harness)
    _clicar(harness.window, harness.qtbot,
            "Button_AttCotacoesManuais", harness.for_visual_check)


def _abrir_mudar_email(harness):
    _abrir_perfil(harness)
    _clicar(harness.window, harness.qtbot, "Button_MudarEmail",
            harness.for_visual_check)


def _abrir_mudar_senha(harness):
    _abrir_perfil(harness)
    _clicar(harness.window, harness.qtbot, "Button_MudarSenha",
            harness.for_visual_check)


def _abrir_escolha_moeda(harness):
    _abrir_perfil(harness)
    _clicar(harness.window, harness.qtbot, "Button_Currency",
            harness.for_visual_check)


def _abrir_detalhe_arca(harness):
    _abrir_arca(harness)
    _clicar(harness.window, harness.qtbot,
            "Button_AcoesENegociosInvisivel", harness.for_visual_check)
    harness.qtbot.wait(300)


def _abrir_adicionar_corretora_bolsa(harness):
    _abrir_bolsa(harness)
    _clicar(harness.window, harness.qtbot, "Button_AddCorretora",
            harness.for_visual_check)


def _abrir_adicionar_novo_ativo(harness):
    _abrir_registros_bolsa(harness)
    _clicar(harness.window, harness.qtbot, "Button_AddAtivo",
            harness.for_visual_check)


def _abrir_nova_operacao_bolsa(harness):
    _abrir_registros_bolsa(harness)
    _clicar(harness.window, harness.qtbot, "Button_AddOperacao",
            harness.for_visual_check)


def _abrir_adicionar_novo_banco(harness):
    _abrir_bancos(harness)
    _clicar(harness.window, harness.qtbot, "Button_AddBanco",
            harness.for_visual_check)


def _abrir_adicionar_corretora_cripto(harness):
    _seed_cripto(harness.window)
    _abrir_cripto(harness)
    _clicar(harness.window, harness.qtbot, "Button_AddCorretora",
            harness.for_visual_check)


def _abrir_nova_operacao_cripto(harness):
    _abrir_registros_cripto(harness)
    _clicar(harness.window, harness.qtbot, "Button_AddOperacao",
            harness.for_visual_check)
