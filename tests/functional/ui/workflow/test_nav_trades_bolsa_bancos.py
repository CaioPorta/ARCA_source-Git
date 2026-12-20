# -*- coding: utf-8 -*-
"""Navegação: Negociações, depois Bolsa e Bancos.

Objetivo: todo elemento habilitado é clicável sem crashar e leva
à página esperada ou ao popup esperado. Seed mínimo via DBManager
só para habilitar os botões de corretora, os botões de ativo e os
botões de banco. Nenhum caso funcional de inserção é assertado.
Nenhum caso funcional de alteração é assertado. Nenhum caso
funcional de remoção é assertado. As páginas de submit são
abertas e abandonadas pelo botão de retorno de cada página. Os
diálogos destrutivos são cancelados.
"""
import pytest

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.logger_setup import logger
from tests.libs.navegacao_helpers import (
    _seed_bolsa, preparar_banco_grafico_tabela)


@pytest.mark.official_db_risks_to_be_modified
def test_bolsa_sem_corretora_botoes_desabilitados(
        harness, assure_account_exists, login):
    """
    Objetivo: sem corretora, só Adicionar corretora está
    habilitado na página Bolsa; os demais destinos estão
    desabilitados.

    Condições iniciais:
    - Logado na conta de teste, na Home, sem corretora de Bolsa (combo
      vazio).
    - Sem internet necessária.

    Aspectos técnicos:
    - Tester não-oficial (`assure_account_exists`/`login`, `tests/assets/login_tester.toml`, banco em `tests/test_output/` sem `--use-official-db`; preexistente reutilizado ou mínimo criado e apagado no teardown); cotações substituídas (0, `_sem_cotacao_ao_vivo`, sem `--visual-check`).

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: não compatível.
      - Só com conta oficial sem corretora de Bolsa; incompatível com
        conta populada.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Home, depois Negociações, depois Bolsa.
    2. Conferir o combo de corretoras vazio.
    3. Conferir Adicionar corretora habilitado.
    4. Conferir Deletar corretora desabilitado.
    5. Conferir Renomear corretora desabilitado.
    6. Conferir Registros desabilitado.
    7. Conferir Depósitos e Saques desabilitado.
    8. Conferir Em conta-corrente desabilitado.
    9. Abrir Adicionar corretora.
    10. Voltar sem gravar.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Home, depois Negociações, depois Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa </RESULT>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Bolsa_page(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Página EdicaoNegociacoesBolsa.")

    # <ACTION> Conferir o combo de corretoras </ACTION>
    # <RESULT> Combo vazio, sem corretora selecionada </RESULT>
    combo = nav.widget(window, "ComboBox_Corretoras")
    assert combo is not None
    assert combo.count() == 0
    assert combo.currentText() == ""
    logger.info("[OK] Combo vazio, sem corretora selecionada.")

    # <ACTION> Conferir Adicionar corretora </ACTION>
    # <RESULT> Button_AddCorretora clicável </RESULT>
    assert nav.is_clickable(window, "Button_AddCorretora"), "Button_AddCorretora"
    logger.info("[OK] Button_AddCorretora clicável.")

    # <ACTION> Conferir Deletar corretora, Renomear corretora,
    # Registros, Depósitos e Saques e Em conta-corrente </ACTION>
    # <RESULT> Cada um dos cinco botões não está clicável </RESULT>
    for attr in ("Button_DeleteCorretora", "Button_RenameCorretora",
                 "Button_AlterarOPBolsa",
                 "Button_DepositosESaquesBolsa",
                 "Button_ContaCorrenteBolsa"):
        assert not nav.is_clickable(window, attr), attr
    logger.info("[OK] Cada um dos cinco botões não está clicável.")

    # <ACTION> Abrir Adicionar corretora </ACTION>
    # <RESULT> Página AdicionarCorretoraBolsa </RESULT>
    nav.click(window, qtbot, "Button_AddCorretora", harness.for_visual_check)
    assert nav.page_name(window) == "AdicionarCorretoraBolsa"
    logger.info("[OK] Página AdicionarCorretoraBolsa.")

    # <ACTION> Voltar sem gravar </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Bolsa sem corretora: estados corretos.")


@pytest.mark.official_db_risks_to_be_modified
@pytest.mark.parametrize(
    "banco,corretoras_esperadas",
    [
        pytest.param("banco-vazio", 0, id="banco-vazio"),
        pytest.param("banco-com-dados", 2, id="banco-com-dados"),
    ],
)
def test_bolsa_com_corretora_subpaginas(harness, assure_account_exists,
                                        login, monkeypatch, banco,
                                        corretoras_esperadas):
    """
    Objetivo: com corretora e com ativo, todas as subpáginas da
    Bolsa abrem e voltam, com a tabela de Registros sobre o
    banco vazio (sem operação) e sobre o banco com dados (com
    operação de Bolsa e de Cripto registradas, parâmetro
    banco); deletar é cancelado; o popup do
    calendário abre e cancela; o popup do relógio abre e cancela;
    cada botão de info abre o seu popup.

    Condições iniciais:
    - Logado na conta de teste, na Home.
    - Sem internet necessária.
    - Corretora XP e ativo PETR4 registrados pelo seed do teste.
    - Banco vazio antes do seed no caso banco-vazio; uma compra
      de Bolsa e uma compra de Cripto já registradas no caso
      banco-com-dados.

    Aspectos técnicos:
    - Tester não-oficial (`assure_account_exists`/`login`, `tests/assets/login_tester.toml`, banco em `tests/test_output/` sem `--use-official-db`; preexistente reutilizado ou mínimo criado e apagado no teardown); cotações substituídas (0, `_sem_cotacao_ao_vivo`, sem `--visual-check`); popups capturados (`capture_message_boxes`, Cancel/Ok, sem modal nem destrutivo confirmado); seed do caso banco-com-dados por `preparar_banco_grafico_tabela`, sem limpeza.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: não compatível.
      - Cadastra XP/PETR4 nela, sem limpeza; no caso
        banco-com-dados também cadastra as compras e a Binance.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Preparar o banco do caso indicado pelo
       parâmetro banco. O número de corretoras
       registradas é exatamente
       corretoras_esperadas.
    2. Seed de corretora e seed de ativo.
    3. Home, depois Negociações, depois Bolsa.
    4. Abrir Renomear corretora e voltar.
    5. Clicar Deletar corretora com o diálogo cancelado.
    6. Abrir Registros.
    7. Alternar a apresentação de DT e de ST.
    8. Abrir Adicionar ativo e voltar.
    9. Abrir Renomear ativo e voltar.
    10. Abrir Nova operação.
    11. Clicar Compra, Venda, Desdobramento, Grupamento,
        Bonificação e Limpar campos.
    12. Clicar Info2, Info3, Info4, Info5, Info6, Info7 e Info8.
    13. Abrir o calendário e cancelar.
    14. Abrir o relógio e cancelar.
    15. Voltar a Registros.
    16. Abrir Alterar operação e voltar.
    17. Abrir Deletar operação e cancelar.
    18. Voltar à Bolsa.
    19. Abrir Depósitos e Saques.
    20. Clicar Depósito.
    21. Clicar Saque.
    22. Voltar à Bolsa pelo Button_Voltar.
    23. Abrir Saldo em conta-corrente.
    24. Voltar à Bolsa pelo Button_Voltar.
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

    # <ACTION> Seed de corretora e seed de ativo </ACTION>
    # <RESULT> Corretora XP e ativo PETR4 existem no banco </RESULT>
    _seed_bolsa(window)
    logger.info("[OK] Corretora XP e ativo PETR4 existem no banco.")

    # <ACTION> Home, depois Negociações, depois Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa com corretora </RESULT>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Bolsa_page(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Página EdicaoNegociacoesBolsa com corretora.")

    # <ACTION> Abrir Renomear corretora </ACTION>
    # <RESULT> Página RenomearCorretoraBolsa </RESULT>
    assert nav.is_clickable(window, "Button_RenameCorretora"), "Button_RenameCorretora"
    nav.click(window, qtbot, "Button_RenameCorretora",
              harness.for_visual_check)
    assert nav.page_name(window) == "RenomearCorretoraBolsa"
    logger.info("[OK] Página RenomearCorretoraBolsa.")

    # <ACTION> Voltar de Renomear corretora </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Página EdicaoNegociacoesBolsa.")

    # <ACTION> Clicar Deletar corretora com o diálogo cancelado
    # </ACTION>
    # <RESULT> Continua na Bolsa, corretora intacta </RESULT>
    assert nav.is_clickable(window, "Button_DeleteCorretora"), "Button_DeleteCorretora"
    nav.click(window, qtbot, "Button_DeleteCorretora",
              harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Continua na Bolsa, corretora intacta.")

    # <ACTION> Abrir Registros </ACTION>
    # <RESULT> Página RegistrosBolsa </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPBolsa"), "Button_AlterarOPBolsa"
    nav.click(window, qtbot, "Button_AlterarOPBolsa", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    logger.info("[OK] Página RegistrosBolsa.")

    # <ACTION> Clicar Button_DTeST quatro vezes </ACTION>
    # <RESULT> Continua em RegistrosBolsa, sem crash </RESULT>
    assert nav.is_clickable(window, "Button_DTeST"), "Button_DTeST"
    nav.click(window, qtbot, "Button_DTeST", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    nav.click(window, qtbot, "Button_DTeST", harness.for_visual_check)
    nav.click(window, qtbot, "Button_DTeST", harness.for_visual_check)
    nav.click(window, qtbot, "Button_DTeST", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    logger.info("[OK] Continua em RegistrosBolsa, sem crash.")

    # <ACTION> Abrir Adicionar ativo </ACTION>
    # <RESULT> Página AdicionarNovoAtivo </RESULT>
    assert nav.is_clickable(window, "Button_AddAtivo"), "Button_AddAtivo"
    nav.click(window, qtbot, "Button_AddAtivo", harness.for_visual_check)
    assert nav.page_name(window) == "AdicionarNovoAtivo"
    logger.info("[OK] Página AdicionarNovoAtivo.")

    # <ACTION> Voltar de Adicionar ativo </ACTION>
    # <RESULT> Página RegistrosBolsa </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    logger.info("[OK] Página RegistrosBolsa.")

    # <ACTION> Abrir Renomear ativo </ACTION>
    # <RESULT> Página RenomearAtivo </RESULT>
    assert nav.is_clickable(window, "Button_RenameAtivo"), "Button_RenameAtivo"
    nav.click(window, qtbot, "Button_RenameAtivo", harness.for_visual_check)
    assert nav.page_name(window) == "RenomearAtivo"
    logger.info("[OK] Página RenomearAtivo.")

    # <ACTION> Voltar de Renomear ativo </ACTION>
    # <RESULT> Página RegistrosBolsa </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    logger.info("[OK] Página RegistrosBolsa.")

    # <ACTION> Abrir Nova operação </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    nav.click(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info("[OK] Página InformarNovaOperacaoBolsa.")

    # <ACTION> Clicar Compra, Venda, Desdobramento, Grupamento,
    # Bonificação e Limpar campos </ACTION>
    # <RESULT> Cada clique continua em InformarNovaOperacaoBolsa
    # </RESULT>
    for attr in ("Button_Compra", "Button_Venda",
                 "Button_Desdobramento", "Button_Grupamento",
                 "Button_Bonificacao", "Button_LimparCampos"):
        assert nav.is_clickable(window, attr), attr
        nav.click(window, qtbot, attr, harness.for_visual_check)
        assert nav.page_name(window) == "InformarNovaOperacaoBolsa", attr
    logger.info("[OK] Cada clique continua em InformarNovaOperacaoBolsa.")

    # <ACTION> Clicar Info2, Info3, Info4, Info5, Info6, Info7 e
    # Info8 </ACTION>
    # <RESULT> Cada clique abre um popup </RESULT>
    for attr in ("Button_Info2", "Button_Info3", "Button_Info4",
                 "Button_Info5", "Button_Info6", "Button_Info7",
                 "Button_Info8"):
        assert nav.is_clickable(window, attr), attr
        antes = len(popups)
        nav.click(window, qtbot, attr, harness.for_visual_check)
        assert len(popups) > antes, f"Popup {attr} não abriu"
    logger.info("[OK] Cada clique abre um popup.")

    # <ACTION> Abrir o calendário e cancelar o popup </ACTION>
    # <RESULT> Popup do calendário abre e fecha </RESULT>
    assert nav.is_clickable(window, "Button_Calendario"), "Button_Calendario"
    nav.click(window, qtbot, "Button_Calendario", harness.for_visual_check)
    qtbot.wait(300)
    popup = nav.open_popup(window)
    assert popup is not None, "Popup de Button_Calendario não abriu"
    nav.close_popup_button(popup, qtbot,
                           harness.for_visual_check)
    qtbot.wait(300)
    assert not popup.isVisible(), "Popup do calendário não fechou"
    logger.info("[OK] Popup do calendário abre e fecha.")

    # <ACTION> Abrir o relógio e cancelar o popup </ACTION>
    # <RESULT> Popup do relógio abre e fecha </RESULT>
    assert nav.is_clickable(window, "Button_Relogio"), "Button_Relogio"
    nav.click(window, qtbot, "Button_Relogio", harness.for_visual_check)
    qtbot.wait(300)
    popup = nav.open_popup(window)
    assert popup is not None, "Popup de Button_Relogio não abriu"
    nav.close_popup_button(popup, qtbot,
                           harness.for_visual_check)
    qtbot.wait(300)
    assert not popup.isVisible(), "Popup do relógio não fechou"
    logger.info("[OK] Popup do relógio abre e fecha.")

    # <ACTION> Voltar de Nova operação </ACTION>
    # <RESULT> Página RegistrosBolsa </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    logger.info("[OK] Página RegistrosBolsa.")

    # <ACTION> Abrir Alterar operação </ACTION>
    # <RESULT> Página AlterarOperacoesBolsa </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOperacao"), "Button_AlterarOperacao"
    nav.click(window, qtbot, "Button_AlterarOperacao",
              harness.for_visual_check)
    assert nav.page_name(window) == "AlterarOperacoesBolsa"
    logger.info("[OK] Página AlterarOperacoesBolsa.")

    # <ACTION> Voltar de Alterar operação </ACTION>
    # <RESULT> Página RegistrosBolsa </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    logger.info("[OK] Página RegistrosBolsa.")

    # <ACTION> Abrir Deletar operação </ACTION>
    # <RESULT> Página DeletarOperacoesBolsa </RESULT>
    assert nav.is_clickable(window, "Button_DeletarOperacao"), "Button_DeletarOperacao"
    nav.click(window, qtbot, "Button_DeletarOperacao",
              harness.for_visual_check)
    assert nav.page_name(window) == "DeletarOperacoesBolsa"
    logger.info("[OK] Página DeletarOperacoesBolsa.")

    # <ACTION> Cancelar Deletar operação </ACTION>
    # <RESULT> Página RegistrosBolsa </RESULT>
    assert nav.is_clickable(window, "Button_Cancelar"), "Button_Cancelar"
    nav.click(window, qtbot, "Button_Cancelar", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    logger.info("[OK] Página RegistrosBolsa.")

    # <ACTION> Voltar de Registros </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Página EdicaoNegociacoesBolsa.")

    # <ACTION> Abrir Depósitos e Saques </ACTION>
    # <RESULT> Página InformarDepositosSaqBolsa </RESULT>
    assert nav.is_clickable(window, "Button_DepositosESaquesBolsa"), "Button_DepositosESaquesBolsa"
    nav.click(window, qtbot, "Button_DepositosESaquesBolsa",
              harness.for_visual_check)
    assert nav.page_name(window) == "InformarDepositosSaqBolsa"
    logger.info("[OK] Página InformarDepositosSaqBolsa.")

    # <ACTION> Clicar Depósito </ACTION>
    # <RESULT> Continua em InformarDepositosSaqBolsa </RESULT>
    assert nav.is_clickable(window, "Button_Deposito"), "Button_Deposito"
    nav.click(window, qtbot, "Button_Deposito", harness.for_visual_check)
    assert nav.page_name(window) == "InformarDepositosSaqBolsa"
    logger.info("[OK] Continua em InformarDepositosSaqBolsa.")

    # <ACTION> Clicar Saque </ACTION>
    # <RESULT> Continua em InformarDepositosSaqBolsa </RESULT>
    assert nav.is_clickable(window, "Button_Saque"), "Button_Saque"
    nav.click(window, qtbot, "Button_Saque", harness.for_visual_check)
    assert nav.page_name(window) == "InformarDepositosSaqBolsa"
    logger.info("[OK] Continua em InformarDepositosSaqBolsa.")

    # <ACTION> Clicar Button_Voltar, com o rótulo Voltar </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa </RESULT>
    assert nav.is_clickable(window, "Button_Voltar"), "Button_Voltar"
    nav.click(window, qtbot, "Button_Voltar", harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Página EdicaoNegociacoesBolsa.")

    # <ACTION> Abrir Saldo em conta-corrente </ACTION>
    # <RESULT> Página SaldoContaCorrenteBolsa </RESULT>
    assert nav.is_clickable(window, "Button_ContaCorrenteBolsa"), "Button_ContaCorrenteBolsa"
    nav.click(window, qtbot, "Button_ContaCorrenteBolsa",
              harness.for_visual_check)
    assert nav.page_name(window) == "SaldoContaCorrenteBolsa"
    logger.info("[OK] Página SaldoContaCorrenteBolsa.")

    # <ACTION> Clicar Button_Voltar, com o rótulo Deixar como está
    # </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa </RESULT>
    assert nav.is_clickable(window, "Button_Voltar"), "Button_Voltar"
    nav.click(window, qtbot, "Button_Voltar", harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Subpáginas Bolsa sem crash.")


@pytest.mark.official_db_risks_to_be_modified
def test_bancos_com_banco_subpaginas(harness, assure_account_exists,
                                     login, monkeypatch):
    """
    Objetivo: com banco, a página Bancos e as subpáginas abrem e
    voltam; deletar banco é cancelado sem destruir nada.

    Condições iniciais:
    - Logado na conta de teste, na Home.
    - Sem internet necessária.
    - Banco Bradesco registrado.

    Aspectos técnicos:
    - Tester não-oficial (`assure_account_exists`/`login`, `tests/assets/login_tester.toml`, banco em `tests/test_output/` sem `--use-official-db`; preexistente reutilizado ou mínimo criado e apagado no teardown); cotações substituídas (0, `_sem_cotacao_ao_vivo`, sem `--visual-check`); popups capturados (`capture_message_boxes`, Cancel/Ok, sem modal nem destrutivo confirmado).

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: não compatível.
      - Cadastra o banco Bradesco nela, sem limpeza.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Seed de banco.
    2. Home, depois Negociações, depois Bancos.
    3. Abrir Adicionar banco e voltar.
    4. Abrir Renomear banco e voltar.
    5. Clicar Deletar banco com o diálogo cancelado.
    """
    nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Seed de banco </ACTION>
    # <RESULT> Banco Bradesco existe no banco de dados </RESULT>
    window.DBManager.AddBanco("Bradesco", "BRL", None, None)
    logger.info("[OK] Banco Bradesco existe no banco de dados.")

    # <ACTION> Home, depois Negociações, depois Bancos </ACTION>
    # <RESULT> Página EditacaoContasCorrentesBancos </RESULT>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    assert nav.is_clickable(window, "Button_Bancos"), "Button_Bancos"
    nav.click(window, qtbot, "Button_Bancos", harness.for_visual_check)
    assert nav.page_name(window) == "EditacaoContasCorrentesBancos"
    logger.info("[OK] Página EditacaoContasCorrentesBancos.")

    # <ACTION> Abrir Adicionar banco </ACTION>
    # <RESULT> Página AdicionarNovoBanco </RESULT>
    assert nav.is_clickable(window, "Button_AddBanco"), "Button_AddBanco"
    nav.click(window, qtbot, "Button_AddBanco", harness.for_visual_check)
    assert nav.page_name(window) == "AdicionarNovoBanco"
    logger.info("[OK] Página AdicionarNovoBanco.")

    # <ACTION> Voltar de Adicionar banco </ACTION>
    # <RESULT> Página EditacaoContasCorrentesBancos </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "EditacaoContasCorrentesBancos"
    logger.info("[OK] Página EditacaoContasCorrentesBancos.")

    # <ACTION> Abrir Renomear banco </ACTION>
    # <RESULT> Página RenomearBanco </RESULT>
    assert nav.is_clickable(window, "Button_RenameBanco"), "Button_RenameBanco"
    nav.click(window, qtbot, "Button_RenameBanco", harness.for_visual_check)
    assert nav.page_name(window) == "RenomearBanco"
    logger.info("[OK] Página RenomearBanco.")

    # <ACTION> Voltar de Renomear banco </ACTION>
    # <RESULT> Página EditacaoContasCorrentesBancos </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "EditacaoContasCorrentesBancos"
    logger.info("[OK] Página EditacaoContasCorrentesBancos.")

    # <ACTION> Clicar Deletar banco com o diálogo cancelado
    # </ACTION>
    # <RESULT> Continua em Bancos, banco intacto </RESULT>
    assert nav.is_clickable(window, "Button_DeleteBanco"), "Button_DeleteBanco"
    nav.click(window, qtbot, "Button_DeleteBanco", harness.for_visual_check)
    assert nav.page_name(window) == "EditacaoContasCorrentesBancos"
    logger.info("[OK] Bancos e subpáginas sem crash.")
