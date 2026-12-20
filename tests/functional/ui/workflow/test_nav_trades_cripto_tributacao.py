# -*- coding: utf-8 -*-
"""Navegação: Negociações, depois Criptomoedas. Depois Tributação.

Objetivo: todo elemento habilitado é clicável sem crashar e leva
à página esperada ou ao popup esperado. Seed mínimo só para
habilitar botões. Nenhum caso funcional de inserção é assertado.
Nenhum caso funcional de alteração é assertado. Nenhum caso
funcional de remoção é assertado. O export do IR é cancelado no
diálogo de ano.
"""
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QInputDialog
import pytest

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.navegacao_helpers import (
    _pressionar, preparar_banco_grafico_tabela)
from tests.libs.logger_setup import logger


@pytest.mark.official_db_risks_to_be_modified
def test_cripto_subpaginas_case_1(harness, assure_account_exists,
                                  login, monkeypatch):
    """
    Objetivo: com corretora cripto semeada, Adicionar corretora
    abre e volta, Renomear corretora abre e volta e Deletar
    corretora é cancelado sem sair de Criptomoedas.

    Condições iniciais:
    - Logado na conta de teste, na Home.
    - Sem internet necessária.
    - Corretora Binance de Cripto registrada, sem operação.

    Aspectos técnicos:
    - Tester não-oficial (`assure_account_exists`/`login`, `tests/assets/login_tester.toml`, banco em `tests/test_output/` sem `--use-official-db`; preexistente reutilizado ou mínimo criado e apagado no teardown); cotações substituídas (0, `_sem_cotacao_ao_vivo`, sem `--visual-check`); popups capturados (`capture_message_boxes`, Cancel/Ok, sem modal nem destrutivo confirmado).

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: não compatível.
      - Cadastra a Binance nela, sem limpeza.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Seed da corretora Binance.
    2. Home, depois Negociações, depois Criptomoedas.
    3. Abrir Adicionar corretora.
    4. Voltar de Adicionar corretora.
    5. Abrir Renomear corretora.
    6. Voltar de Renomear corretora.
    7. Clicar Deletar corretora com o diálogo cancelado.
    """
    nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Seed da corretora Binance </ACTION>
    # <RESULT> Corretora Binance existe no banco de dados </RESULT>
    window.DBManager.AddCorretora("Cripto", "Binance", "USD")
    logger.info("[OK] Corretora Binance existe no banco de dados.")

    # <ACTION> Home, depois Negociações, depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto </RESULT>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Criptomoedas_page(window, qtbot,
                                   harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesCripto"
    logger.info("[OK] Página EdicaoNegociacoesCripto.")

    # <ACTION> Abrir Adicionar corretora </ACTION>
    # <RESULT> Página AdicionarCorretoraCripto </RESULT>
    assert nav.is_clickable(window, "Button_AddCorretora"), "Button_AddCorretora"
    nav.click(window, qtbot, "Button_AddCorretora", harness.for_visual_check)
    assert nav.page_name(window) == "AdicionarCorretoraCripto"
    logger.info("[OK] Página AdicionarCorretoraCripto.")

    # <ACTION> Voltar de Adicionar corretora </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesCripto"
    logger.info("[OK] Página EdicaoNegociacoesCripto.")

    # <ACTION> Abrir Renomear corretora </ACTION>
    # <RESULT> Página RenomearCorretoraCripto </RESULT>
    assert nav.is_clickable(window, "Button_RenameCorretora"), "Button_RenameCorretora"
    nav.click(window, qtbot, "Button_RenameCorretora",
              harness.for_visual_check)
    assert nav.page_name(window) == "RenomearCorretoraCripto"
    logger.info("[OK] Página RenomearCorretoraCripto.")

    # <ACTION> Voltar de Renomear corretora </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesCripto"
    logger.info("[OK] Página EdicaoNegociacoesCripto.")

    # <ACTION> Clicar Deletar corretora com o diálogo cancelado </ACTION>
    # <RESULT> Continua na página EdicaoNegociacoesCripto </RESULT>
    assert nav.is_clickable(window, "Button_DeleteCorretora"), "Button_DeleteCorretora"
    nav.click(window, qtbot, "Button_DeleteCorretora",
              harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesCripto"
    logger.info("[OK] Cripto case 1 sem crash.")


@pytest.mark.official_db_risks_to_be_modified
@pytest.mark.parametrize(
    "banco,corretoras_esperadas",
    [
        pytest.param("banco-vazio", 0, id="banco-vazio"),
        pytest.param("banco-com-dados", 2, id="banco-com-dados"),
    ],
)
def test_cripto_subpaginas_case_2(harness, assure_account_exists,
                                  login, monkeypatch, banco,
                                  corretoras_esperadas):
    """
    Objetivo: com corretora cripto semeada, com a tabela de
    Registros sobre o banco vazio (sem operação) e sobre o
    banco com dados (com operação de Bolsa e de Cripto
    registradas, parâmetro banco), Registros abre, Nova
    operação abre, cada botão de tipo de operação responde sem
    sair da página, cada botão de info abre o seu popup, Alterar
    operação abre e volta e Deletar operação abre e é cancelado.

    Condições iniciais:
    - Logado na conta de teste, na Home.
    - Sem internet necessária.
    - Corretora Binance de Cripto registrada pelo seed do teste.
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
      - Cadastra a Binance nela, sem limpeza; no caso
        banco-com-dados também cadastra as compras e a XP.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Preparar o banco do caso indicado pelo
       parâmetro banco. O número de corretoras
       registradas é exatamente
       corretoras_esperadas.
    2. Seed da corretora Binance.
    3. Home, depois Negociações, depois Criptomoedas.
    4. Abrir Registros.
    5. Abrir Nova operação.
    6. Clicar Compra na nova operação.
    7. Clicar Venda na nova operação.
    8. Clicar Depósito na nova operação.
    9. Clicar Saque na nova operação.
    10. Clicar Drop na nova operação.
    11. Clicar Burn na nova operação.
    12. Clicar Stake na nova operação.
    13. Clicar Unstake na nova operação.
    14. Clicar Hold na nova operação.
    15. Clicar Unhold na nova operação.
    16. Clicar Limpar campos na nova operação.
    17. Clicar Button_Info3 na nova operação.
    18. Clicar Button_Info8 na nova operação.
    19. Clicar Button_Info9 na nova operação.
    20. Clicar Button_Info10 na nova operação.
    21. Clicar Button_Info11 na nova operação.
    22. Clicar Button_Info12 na nova operação.
    23. Clicar Button_Info13 na nova operação.
    24. Clicar Button_Info14 na nova operação.
    25. Clicar Button_Info15 na nova operação.
    26. Voltar de Nova operação para Registros.
    27. Abrir Alterar operação.
    28. Voltar de Alterar operação para Registros.
    29. Abrir Deletar operação.
    30. Cancelar Deletar operação e voltar para Registros.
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

    # <ACTION> Seed da corretora Binance </ACTION>
    # <RESULT> Corretora Binance existe no banco de dados </RESULT>
    window.DBManager.AddCorretora("Cripto", "Binance", "USD")
    logger.info("[OK] Corretora Binance existe no banco de dados.")

    # <ACTION> Home, depois Negociações, depois Criptomoedas </ACTION>
    # <RESULT> Página EdicaoNegociacoesCripto </RESULT>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Criptomoedas_page(window, qtbot,
                                   harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesCripto"
    logger.info("[OK] Página EdicaoNegociacoesCripto.")

    # <ACTION> Abrir Registros </ACTION>
    # <RESULT> Página RegistrosCripto </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPCriptomoedas"), "Button_AlterarOPCriptomoedas"
    nav.click(window, qtbot, "Button_AlterarOPCriptomoedas",
              harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto"
    logger.info("[OK] Página RegistrosCripto.")

    # <ACTION> Abrir Nova operação </ACTION>
    # <RESULT> Página InformarNovaOperacaoCripto </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    nav.click(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"
    logger.info("[OK] Página InformarNovaOperacaoCripto.")

    # <ACTION> Clicar Compra na nova operação </ACTION>
    # <RESULT> Continua na página InformarNovaOperacaoCripto </RESULT>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    nav.click(window, qtbot, "Button_Compra", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"
    logger.info("[OK] Continua na página InformarNovaOperacaoCripto.")

    # <ACTION> Clicar Venda na nova operação </ACTION>
    # <RESULT> Continua na página InformarNovaOperacaoCripto </RESULT>
    assert nav.is_clickable(window, "Button_Venda"), "Button_Venda"
    nav.click(window, qtbot, "Button_Venda", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"
    logger.info("[OK] Continua na página InformarNovaOperacaoCripto.")

    # <ACTION> Clicar Depósito na nova operação </ACTION>
    # <RESULT> Continua na página InformarNovaOperacaoCripto </RESULT>
    assert nav.is_clickable(window, "Button_Deposito"), "Button_Deposito"
    nav.click(window, qtbot, "Button_Deposito", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"
    logger.info("[OK] Continua na página InformarNovaOperacaoCripto.")

    # <ACTION> Clicar Saque na nova operação </ACTION>
    # <RESULT> Continua na página InformarNovaOperacaoCripto </RESULT>
    assert nav.is_clickable(window, "Button_Saque"), "Button_Saque"
    nav.click(window, qtbot, "Button_Saque", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"
    logger.info("[OK] Continua na página InformarNovaOperacaoCripto.")

    # <ACTION> Clicar Drop na nova operação </ACTION>
    # <RESULT> Continua na página InformarNovaOperacaoCripto </RESULT>
    assert nav.is_clickable(window, "Button_Drop"), "Button_Drop"
    nav.click(window, qtbot, "Button_Drop", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"
    logger.info("[OK] Continua na página InformarNovaOperacaoCripto.")

    # <ACTION> Clicar Burn na nova operação </ACTION>
    # <RESULT> Continua na página InformarNovaOperacaoCripto </RESULT>
    assert nav.is_clickable(window, "Button_Burn"), "Button_Burn"
    nav.click(window, qtbot, "Button_Burn", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"
    logger.info("[OK] Continua na página InformarNovaOperacaoCripto.")

    # <ACTION> Clicar Stake na nova operação </ACTION>
    # <RESULT> Continua na página InformarNovaOperacaoCripto </RESULT>
    assert nav.is_clickable(window, "Button_Stake"), "Button_Stake"
    nav.click(window, qtbot, "Button_Stake", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"
    logger.info("[OK] Continua na página InformarNovaOperacaoCripto.")

    # <ACTION> Clicar Unstake na nova operação </ACTION>
    # <RESULT> Continua na página InformarNovaOperacaoCripto </RESULT>
    assert nav.is_clickable(window, "Button_Unstake"), "Button_Unstake"
    nav.click(window, qtbot, "Button_Unstake", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"
    logger.info("[OK] Continua na página InformarNovaOperacaoCripto.")

    # <ACTION> Clicar Hold na nova operação </ACTION>
    # <RESULT> Continua na página InformarNovaOperacaoCripto </RESULT>
    assert nav.is_clickable(window, "Button_Hold"), "Button_Hold"
    nav.click(window, qtbot, "Button_Hold", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"
    logger.info("[OK] Continua na página InformarNovaOperacaoCripto.")

    # <ACTION> Clicar Unhold na nova operação </ACTION>
    # <RESULT> Continua na página InformarNovaOperacaoCripto </RESULT>
    assert nav.is_clickable(window, "Button_Unhold"), "Button_Unhold"
    nav.click(window, qtbot, "Button_Unhold", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"
    logger.info("[OK] Continua na página InformarNovaOperacaoCripto.")

    # <ACTION> Clicar Limpar campos na nova operação </ACTION>
    # <RESULT> Continua na página InformarNovaOperacaoCripto </RESULT>
    assert nav.is_clickable(window, "Button_LimparCampos"), "Button_LimparCampos"
    nav.click(window, qtbot, "Button_LimparCampos", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"
    logger.info("[OK] Continua na página InformarNovaOperacaoCripto.")

    # <ACTION> Clicar Button_Info3 na nova operação </ACTION>
    # <RESULT> Popup de Button_Info3 abre </RESULT>
    assert nav.is_clickable(window, "Button_Info3"), "Button_Info3"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info3", harness.for_visual_check)
    assert len(popups) > antes, "Popup Button_Info3 não abriu"
    logger.info("[OK] Popup de Button_Info3 abre.")

    # <ACTION> Clicar Button_Info8 na nova operação </ACTION>
    # <RESULT> Popup de Button_Info8 abre </RESULT>
    assert nav.is_clickable(window, "Button_Info8"), "Button_Info8"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info8", harness.for_visual_check)
    assert len(popups) > antes, "Popup Button_Info8 não abriu"
    logger.info("[OK] Popup de Button_Info8 abre.")

    # <ACTION> Clicar Button_Info9 na nova operação </ACTION>
    # <RESULT> Popup de Button_Info9 abre </RESULT>
    assert nav.is_clickable(window, "Button_Info9"), "Button_Info9"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info9", harness.for_visual_check)
    assert len(popups) > antes, "Popup Button_Info9 não abriu"
    logger.info("[OK] Popup de Button_Info9 abre.")

    # <ACTION> Clicar Button_Info10 na nova operação </ACTION>
    # <RESULT> Popup de Button_Info10 abre </RESULT>
    assert nav.is_clickable(window, "Button_Info10"), "Button_Info10"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info10", harness.for_visual_check)
    assert len(popups) > antes, "Popup Button_Info10 não abriu"
    logger.info("[OK] Popup de Button_Info10 abre.")

    # <ACTION> Clicar Button_Info11 na nova operação </ACTION>
    # <RESULT> Popup de Button_Info11 abre </RESULT>
    assert nav.is_clickable(window, "Button_Info11"), "Button_Info11"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info11", harness.for_visual_check)
    assert len(popups) > antes, "Popup Button_Info11 não abriu"
    logger.info("[OK] Popup de Button_Info11 abre.")

    # <ACTION> Clicar Button_Info12 na nova operação </ACTION>
    # <RESULT> Popup de Button_Info12 abre </RESULT>
    assert nav.is_clickable(window, "Button_Info12"), "Button_Info12"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info12", harness.for_visual_check)
    assert len(popups) > antes, "Popup Button_Info12 não abriu"
    logger.info("[OK] Popup de Button_Info12 abre.")

    # <ACTION> Clicar Button_Info13 na nova operação </ACTION>
    # <RESULT> Popup de Button_Info13 abre </RESULT>
    assert nav.is_clickable(window, "Button_Info13"), "Button_Info13"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info13", harness.for_visual_check)
    assert len(popups) > antes, "Popup Button_Info13 não abriu"
    logger.info("[OK] Popup de Button_Info13 abre.")

    # <ACTION> Clicar Button_Info14 na nova operação </ACTION>
    # <RESULT> Popup de Button_Info14 abre </RESULT>
    assert nav.is_clickable(window, "Button_Info14"), "Button_Info14"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info14", harness.for_visual_check)
    assert len(popups) > antes, "Popup Button_Info14 não abriu"
    logger.info("[OK] Popup de Button_Info14 abre.")

    # <ACTION> Clicar Button_Info15 na nova operação </ACTION>
    # <RESULT> Popup de Button_Info15 abre </RESULT>
    assert nav.is_clickable(window, "Button_Info15"), "Button_Info15"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info15", harness.for_visual_check)
    assert len(popups) > antes, "Popup Button_Info15 não abriu"
    logger.info("[OK] Popup de Button_Info15 abre.")

    # <ACTION> Voltar de Nova operação </ACTION>
    # <RESULT> Página RegistrosCripto </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto"
    logger.info("[OK] Página RegistrosCripto.")

    # <ACTION> Abrir Alterar operação </ACTION>
    # <RESULT> Página AlterarOperacaoCripto </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOperacao"), "Button_AlterarOperacao"
    nav.click(window, qtbot, "Button_AlterarOperacao",
              harness.for_visual_check)
    assert nav.page_name(window) == "AlterarOperacaoCripto"
    logger.info("[OK] Página AlterarOperacaoCripto.")

    # <ACTION> Voltar de Alterar operação </ACTION>
    # <RESULT> Página RegistrosCripto </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto"
    logger.info("[OK] Página RegistrosCripto.")

    # <ACTION> Abrir Deletar operação </ACTION>
    # <RESULT> Página DeletarOperacaoCripto </RESULT>
    assert nav.is_clickable(window, "Button_DeletarOperacao"), "Button_DeletarOperacao"
    nav.click(window, qtbot, "Button_DeletarOperacao",
              harness.for_visual_check)
    assert nav.page_name(window) == "DeletarOperacaoCripto"
    logger.info("[OK] Página DeletarOperacaoCripto.")

    # <ACTION> Cancelar Deletar operação </ACTION>
    # <RESULT> Página RegistrosCripto </RESULT>
    assert nav.is_clickable(window, "Button_Cancelar"), "Button_Cancelar"
    nav.click(window, qtbot, "Button_Cancelar", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosCripto"
    logger.info("[OK] Cripto case 2 sem crash.")


@pytest.mark.official_db_risks_to_be_modified
@pytest.mark.parametrize(
    "banco,corretoras_esperadas,botao_voltar_cotacoes",
    [
        pytest.param("banco-vazio", 0, "Button_Pronto",
                     id="banco-vazio"),
        pytest.param("banco-com-dados", 2, "Button_Voltar",
                     id="banco-com-dados"),
    ],
)
def test_tributacao_elementos(harness, assure_account_exists, login,
                              monkeypatch, banco,
                              corretoras_esperadas,
                              botao_voltar_cotacoes):
    """
    Objetivo: com a tabela de tributação sobre o banco vazio e
    sobre o banco com dados (parâmetro banco), o toggle
    Button_DTeST cicla três vezes sem crashar, o toggle
    Button_CriptoeB3 cicla três vezes sem crashar, Exportar IR
    cancelado no ano não sai da página e cotações manuais pelo
    atalho de teclado C abre e volta pelo botão indicado pelo
    parâmetro botao_voltar_cotacoes. O botão de cotações
    manuais não existe no header da Tributação; o acesso é só
    pelo atalho C. No caso banco-vazio nenhuma cotação manual
    é semeada, então a página InsercaoCotacoesManuais
    adiciona Button_Pronto ao layout e não adiciona
    Button_Voltar ao layout, e Button_Pronto está conectado
    para retornar à página anterior. No caso banco-com-dados
    há cotações manuais semeadas, a tabela de cotações
    manuais é exibida e o retorno é pelo Button_Voltar.

    Condições iniciais:
    - Logado na conta de teste, na Home.
    - Banco vazio, sem cotações manuais, no caso banco-vazio.
    - Uma compra de Bolsa e uma compra de Cripto registradas,
      com cotações manuais, no caso banco-com-dados.
    - Sem internet necessária.

    Aspectos técnicos:
    - Tester não-oficial (`assure_account_exists`/`login`, `tests/assets/login_tester.toml`, banco em `tests/test_output/` sem `--use-official-db`; preexistente reutilizado ou mínimo criado e apagado no teardown); cotações substituídas (0, `_sem_cotacao_ao_vivo`, sem `--visual-check`); diálogo de ano do Exportar IR cancelado (`QInputDialog.getItem` não confirmado); seed do caso banco-com-dados por `preparar_banco_grafico_tabela`, sem limpeza.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: não compatível.
      - Só com conta oficial sem cotações manuais (incompatível se
        houver), pode gravar cotações manuais ao confirmar e o
        caso banco-com-dados semeia compras sem limpeza.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Preparar o banco do caso indicado pelo
       parâmetro banco. O número de corretoras
       registradas é exatamente
       corretoras_esperadas.
    2. Home, depois Tributação.
    3. Clicar o toggle Button_DTeST três vezes.
    4. Clicar o toggle Button_CriptoeB3 três vezes.
    5. Clicar Exportar IR e cancelar no ano.
    6. Abrir cotações manuais pelo atalho de teclado C.
    7. Clicar no botão indicado pelo parâmetro
       botao_voltar_cotacoes nas cotações manuais.
    8. Voltar para a Home.
    """
    window, qtbot = harness.window, harness.qtbot
    monkeypatch.setattr(
        QInputDialog, "getItem",
        staticmethod(lambda *a, **k: ("", False)))

    # <ACTION> Preparar o banco do caso indicado pelo
    # parâmetro banco </ACTION>
    # <RESULT> O número de corretoras registradas é
    # exatamente corretoras_esperadas </RESULT>
    preparar_banco_grafico_tabela(window, banco)
    corretoras, _ = window.DBManager.GetDataDB(
        "SELECT * FROM Corretoras")
    assert len(corretoras) == corretoras_esperadas, banco
    logger.info("[OK] O número de corretoras registradas é exatamente corretoras_esperadas.")

    # <ACTION> Home, depois Tributação </ACTION>
    # <RESULT> Página Tributacao </RESULT>
    ui.go_Tributacao_page(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "Tributacao"
    logger.info("[OK] Página Tributacao.")

    # <ACTION> Clicar o toggle Button_DTeST três vezes </ACTION>
    # <RESULT> Cada clique continua na página Tributacao </RESULT>
    for _ in range(3):
        assert nav.is_clickable(window, "Button_DTeST"), "Button_DTeST"
        nav.click(window, qtbot, "Button_DTeST", harness.for_visual_check)
        assert nav.page_name(window) == "Tributacao"
    logger.info("[OK] Cada clique continua na página Tributacao.")

    # <ACTION> Clicar o toggle Button_CriptoeB3 três vezes </ACTION>
    # <RESULT> Cada clique continua na página Tributacao </RESULT>
    for _ in range(3):
        assert nav.is_clickable(window, "Button_CriptoeB3"), "Button_CriptoeB3"
        nav.click(window, qtbot, "Button_CriptoeB3", harness.for_visual_check)
        assert nav.page_name(window) == "Tributacao"
    logger.info("[OK] Cada clique continua na página Tributacao.")

    # <ACTION> Clicar Exportar IR e cancelar no ano </ACTION>
    # <RESULT> Continua na página Tributacao </RESULT>
    assert nav.is_clickable(window, "Button_RegistrarMudancas"), "Button_RegistrarMudancas"
    nav.click(window, qtbot, "Button_RegistrarMudancas",
              harness.for_visual_check)
    assert nav.page_name(window) == "Tributacao"
    logger.info("[OK] Continua na página Tributacao.")

    # <ACTION> Abrir cotações manuais pelo atalho de teclado C </ACTION>
    # <RESULT> Página auxiliar InsercaoCotacoesManuais </RESULT>
    _pressionar(window, qtbot, Qt.Key_C, harness.for_visual_check)
    assert nav.aux_page_name(window) == "InsercaoCotacoesManuais"
    logger.info("[OK] Página auxiliar InsercaoCotacoesManuais.")

    # <ACTION> Clicar no botão indicado pelo parâmetro
    # botao_voltar_cotacoes nas cotações manuais </ACTION>
    # <RESULT> Página Tributacao </RESULT>
    assert nav.is_clickable(window, botao_voltar_cotacoes), \
        botao_voltar_cotacoes
    nav.click(window, qtbot, botao_voltar_cotacoes,
              harness.for_visual_check)
    assert nav.page_name(window) == "Tributacao"
    logger.info("[OK] Página Tributacao.")

    # <ACTION> Voltar de Tributação </ACTION>
    # <RESULT> Página Home </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Tributação sem crash.")

