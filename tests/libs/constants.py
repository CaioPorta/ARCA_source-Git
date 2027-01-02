# -*- coding: utf-8 -*-
"""Constantes compartilhadas dos helpers de teste."""

# Botão de cada tipo de operação da página de nova operação Bolsa.
BOTOES_TIPO_OPERACAO = {
    "Compra": "Button_Compra",
    "Venda": "Button_Venda",
    "Desdobramento": "Button_Desdobramento",
    "Grupamento": "Button_Grupamento",
    "Bonificação": "Button_Bonificacao",
}

# Botão de cada tipo de operação da página de nova operação Cripto.
BOTOES_TIPO_OPERACAO_CRIPTO = {
    "BUY": "Button_Compra",
    "SELL": "Button_Venda",
    "RECEIVE": "Button_Deposito",
    "SEND": "Button_Saque",
    "DROP": "Button_Drop",
}

# Nome do tipo de operação Cripto como apresentado na UI.
TIPOS_OPERACAO_CRIPTO_UI = {
    "BUY": "Compra",
    "SELL": "Venda",
    "RECEIVE": "Depósito",
    "SEND": "Saque",
    "DROP": "Drop",
}

# Colunas da tabela Bruto de Cripto, na ordem gravada no banco.
COLUNAS_BRUTO_CRIPTO_DB = (
    "Obs", "Data", "Tipo", "ParEsquerdo", "ParDireito",
    "Preco", "Qqt", "Taxa", "MoedaDaTaxa", "Conversao")

# Colunas da tabela de operações de Cripto como apresentadas na UI
# (CreateTable_40_2), na ordem exibida. Os valores numéricos são
# formatados pela UI com '%.8f': até 8 casas depois da vírgula.
COLUNAS_BRUTO_CRIPTO_UI = (
    "Data", "Par", "Tipo", "Preço", "Qqt", "Taxa",
    "Moeda da taxa", "Conversão", "Obs")
