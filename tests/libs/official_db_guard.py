# -*- coding: utf-8 -*-
"""Guarda do banco oficial nos testes.

Com ``--use-official-db`` a suíte aponta para a conta oficial do
usuário. Os testes abaixo alteram esse banco (seeds sem limpeza,
senha/e-mail alterados, importações que apagam linhas) e dois deles
apagam a conta oficial e a recriam vazia:
``test_delete_account`` e
``test_delete_user_db_com_users_db_ativo``.

A lista é a classificação ``--use-official-db``: não compatível das
docstrings dos testes (condições iniciais/Flags). Ao classificar um
teste novo como não compatível, ele entra aqui também — o teste
unitário ``test_official_db_guard`` confere que cada entrada existe.
"""

MOTIVO_SKIP = (
    "altera o banco oficial; pulado com --use-official-db "
    "para não modificar/apagar a conta oficial"
)

# (arquivo, função) dos testes que alteram o banco oficial.
TESTES_QUE_ALTERAM_BANCO_OFICIAL = frozenset({
    ("tests/functional/db/test_functionalities_db.py", "test_create_user"),
    ("tests/functional/db/test_functionalities_db.py", "test_remove_user"),
    ("tests/functional/db/test_functionalities_db.py", "test_get_passwd_by_user_usa_path_registrado"),
    ("tests/functional/db/test_functionalities_db.py", "test_add_banco_inserts_bank_and_returns_true"),
    ("tests/functional/db/test_functionalities_db.py", "test_add_banco_returns_false_on_duplicate"),
    ("tests/functional/db/test_functionalities_db.py", "test_add_banco_records_cotacao_when_mode_provided"),
    ("tests/functional/db/test_functionalities_db.py", "test_add_deposito_ou_saque_inserts_and_returns_true"),
    ("tests/functional/db/test_functionalities_db.py", "test_add_deposito_ou_saque_rejects_same_date"),
    ("tests/functional/db/test_functionalities_db.py", "test_add_deposito_ou_saque_orders_rows_by_date"),
    ("tests/functional/db/test_functionalities_db.py", "test_add_corretora"),
    ("tests/functional/db/test_functionalities_db.py", "test_add_corretora_crypto"),
    ("tests/functional/db/test_functionalities_db.py", "test_add_ativo"),
    ("tests/functional/db/test_functionalities_db.py", "test_add_operacao_bolsa"),
    ("tests/functional/db/test_functionalities_db.py", "test_add_operacao_bolsa_rejects_same_date"),
    ("tests/functional/db/test_functionalities_db.py", "test_add_operacao_cripto"),
    ("tests/functional/db/test_functionalities_db.py", "test_add_operacao_cripto_accepts_same_date"),
    ("tests/functional/db/test_functionalities_db.py", "test_delete_user_db_com_users_db_ativo"),
    ("tests/functional/db/test_functionalities_db.py", "test_set_quote_from_fetch_so_atualiza_loading"),
    ("tests/functional/db/test_get_all_operacoes_none.py", "test_get_all_operacoes_cripto_ativo_none_retorna_operacoes"),
    ("tests/functional/db/test_get_all_operacoes_none.py", "test_get_all_operacoes_cripto_ativo_texto_retorna_operacoes"),
    ("tests/functional/db/test_get_all_operacoes_none.py", "test_get_all_operacoes_bolsa_retorna_operacoes"),
    ("tests/functional/ui/user_management/test_functionalities_user.py", "test_delete_account"),
    ("tests/functional/ui/workflow/test_nav_atalhos_header.py", "test_header_com_login"),
    ("tests/functional/ui/workflow/test_nav_atalhos_header.py", "test_escape_com_login"),
    ("tests/functional/ui/workflow/test_nav_atalhos_header.py", "test_escape_subpaginas"),
    ("tests/functional/ui/workflow/test_nav_confirmacao_email_senha.py", "test_alteracao_senha_valida_case_3"),
    ("tests/functional/ui/workflow/test_nav_confirmacao_email_senha.py", "test_confirmacao_email_criar_case_1"),
    ("tests/functional/ui/workflow/test_nav_confirmacao_email_senha.py", "test_confirmacao_email_pos_mudanca_case_1"),
    ("tests/functional/ui/workflow/test_nav_home_parametros.py", "test_perfil_subpaginas"),
    ("tests/functional/ui/workflow/test_nav_import_export_arquivos.py", "test_exportar_excel_sucesso"),
    ("tests/functional/ui/workflow/test_nav_import_export_arquivos.py", "test_trocar_foto_perfil_sucesso"),
    ("tests/functional/ui/workflow/test_nav_import_export_arquivos.py", "test_trocar_foto_perfil_cancelado"),
    ("tests/functional/ui/workflow/test_nav_import_export_arquivos.py", "test_mudar_path_usuario_sucesso"),
    ("tests/functional/ui/workflow/test_nav_import_export_arquivos.py", "test_mudar_path_usuario_cancelado"),
    ("tests/functional/ui/workflow/test_nav_import_export_arquivos.py", "test_mudar_path_usuario_mesma_pasta"),
    ("tests/functional/ui/workflow/test_nav_import_export_arquivos.py", "test_importar_db_usuario_novo_sucesso"),
    ("tests/functional/ui/workflow/test_nav_import_export_arquivos.py", "test_importar_db_usuario_existente_recusado"),
    ("tests/functional/ui/workflow/test_nav_import_export_arquivos.py", "test_importar_excel_sucesso"),
    ("tests/functional/ui/workflow/test_nav_import_export_arquivos.py", "test_importar_excel_cancelado"),
    ("tests/functional/ui/workflow/test_nav_import_export_arquivos.py", "test_importar_excel_arquivo_invalido"),
    ("tests/functional/ui/workflow/test_nav_mercado_desempenho_arca.py", "test_desempenho_combos"),
    ("tests/functional/ui/workflow/test_nav_mercado_desempenho_arca.py", "test_arca_paginas_detalhe"),
    ("tests/functional/ui/workflow/test_nav_trades_bolsa_bancos.py", "test_bolsa_sem_corretora_botoes_desabilitados"),
    ("tests/functional/ui/workflow/test_nav_trades_bolsa_bancos.py", "test_bolsa_com_corretora_subpaginas"),
    ("tests/functional/ui/workflow/test_nav_trades_bolsa_bancos.py", "test_bancos_com_banco_subpaginas"),
    ("tests/functional/ui/workflow/test_nav_trades_cripto_tributacao.py", "test_cripto_subpaginas_case_1"),
    ("tests/functional/ui/workflow/test_nav_trades_cripto_tributacao.py", "test_cripto_subpaginas_case_2"),
    ("tests/functional/ui/workflow/test_nav_trades_cripto_tributacao.py", "test_tributacao_elementos"),
    ("tests/functional/ui/workflow/test_workflow.py", "test_registros_bolsa_apos_arca_e_tributacao"),
})


def altera_banco_oficial(caminho_relativo, nome_teste):
    """True se o teste está na lista, ignorando sufixo de parametrize."""
    nome = nome_teste.split("[", 1)[0]
    return (caminho_relativo, nome) in TESTES_QUE_ALTERAM_BANCO_OFICIAL
