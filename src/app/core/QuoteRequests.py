# -*- coding: utf-8 -*-
"""
core/QuoteRequests.py

Decouples DBManager from YahooFinance via Qt signals.

DBManager emits one of these signals when it needs a quote fetched online;
YahooFinance connects slots to them, runs the fetch off the calling thread and
commits the result back through DBManager.SetQuoteFromFetch().
"""
from PyQt5.QtCore import QObject, pyqtSignal


class QuoteRequestBus(QObject):
    # (ativo, currency) -> YahooFinance.GetCotacao (stocks)
    stock_requested = pyqtSignal(str, str)
    # (ativo, currency) -> YahooFinance.GetCotacaoCripto (crypto)
    cripto_requested = pyqtSignal(str, str)
