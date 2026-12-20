# -*- coding: utf-8 -*-
"""Helpers dos testes de banco de dados.

Leitura direta via sqlite (GetDataDB/GetAllDataDB, antes em
tests/db_management/db_helpers.py (pasta hoje tests/functional/db/)), separador/nomes de tabela do
DBManager, retornos sentinela VAZIO e seeds de operação.
"""
from datetime import datetime

# Separator used by DBManager when building broker table names
# (e.g. "XP" + Bolsa -> ¨XP¨Bolsa¨DepSaq).


_SEP = "\u00a8"


def _dep_saq_table(broker="XP", bolsa_or_crypto="Bolsa"):
    return f"{_SEP}{broker}{_SEP}{bolsa_or_crypto}{_SEP}DepSaq"


_VAZIO_BOLSA = [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0",
                 "0", "0", " ")]


_VAZIO_CRIPTO = [("00-00-0000 00:00:00", "VAZIO", "VAZIO", "0",
                  "0", "0", "VAZIO", "0", " ")]


def _seed_cripto_com_operacao(window):
    window.DBManager.AddCorretora("Cripto", "BinanceNone", "USD")
    window.DBManager.AddOperacao_Cripto(
        Corretora="BinanceNone",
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


def _seed_bolsa_com_operacao(window):
    window.DBManager.AddCorretora("Bolsa", "XPNone", "BRL")
    window.DBManager.AddAtivo("PETR4", "Manual",
                              "Ações e Negócios",
                              "Ações Nacionais", "Financiamento",
                              0.0, "XPNone", "Bolsa")
    window.DBManager.AddOperacao_Bolsa(
        Corretora="XPNone",
        data=datetime(2024, 3, 15, 10, 30, 0),
        Preco_text="25.50",
        Qqt_text="100",
        ativo="PETR4",
        TipoDeOperacao="Compra",
        TaxaB3_text="0.0048",
        Corretagem_text="2.50",
        Obs_text="",
    )


def GetDataDB(conn, command, params=''):
    cursor = conn.cursor()
    RETORNO = []
    if params=='': RETORNO = list(cursor.execute(command))
    else: RETORNO = list(cursor.execute(command, params))
    return RETORNO, cursor

def GetAllDataDB(conn, command, params=''):
    cursor = conn.cursor()
    RETORNO = []
    if params=='': RETORNO = list(cursor.execute(command))
    else: RETORNO = list(cursor.execute(command, params))
    return RETORNO, cursor
