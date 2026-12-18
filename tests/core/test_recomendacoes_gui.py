# -*- coding: utf-8 -*-
"""Testes de GUI do painel de recomendações (página 53, Modelo Cabrero).

Review da PR #9: o que vale testar é a conexão com a API, a
recuperação dos dados e os botões da GUI — e, sem internet, o resto
do app não pode travar e as informações na tela devem ser coerentes.

As fontes são simuladas em COLETORES (sem rede de verdade); o painel
é construído de verdade (QWidget/QPushButton/QListWidget) em modo
offscreen, e a coleta roda na QThread real do painel.
"""
import os
import sys
import time

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'app'))

import pytest

pytest.importorskip('PyQt5')

from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QApplication, QWidget

import core.RecomendacoesMercado as Rec
import ui.mercado.HMI_PageBuilders as PageBuilders
from ui.popup.RecomendacoesWindow import RecomendacoesWindow


@pytest.fixture(scope='module')
def qapp():
    app = QApplication.instance() or QApplication([])
    yield app


class _HMIFake(QWidget):
    """Mínimo que o painel usa do HMI: fontes e PageID atual."""

    def __init__(self):
        super().__init__()
        self.font12 = QFont()
        self.font14 = QFont()
        self.font30 = QFont()
        self.PageID = '53'


def _builder(qapp):
    builder = PageBuilders.HMI_PageBuilders.__new__(
        PageBuilders.HMI_PageBuilders)
    builder.HMI = _HMIFake()
    return builder


def _esperar_coleta(builder, qapp, timeout=10.0):
    thread = builder.Thread_Recomendacoes53
    limite = time.time() + timeout
    while thread.isRunning() and time.time() < limite:
        qapp.processEvents()
        time.sleep(0.01)
    assert not thread.isRunning(), 'coleta travou (thread não terminou)'
    qapp.processEvents()  # entrega o sinal resultado_pronto


def _reg(ticker, fonte, score):
    return {'ticker': ticker, 'fonte': fonte, 'score': score,
            'recomendacao': Rec.classificar(score), 'preco': 10.0}


def test_painel_sem_internet_nao_trava_e_tela_coerente(qapp, monkeypatch):
    def offline():
        raise Rec.ErroFonte('falha de rede/dados: sem internet')

    for fonte in Rec.FONTES:
        monkeypatch.setitem(Rec.COLETORES, fonte, offline)
    builder = _builder(qapp)
    painel = builder._PainelRecomendacoes_Mercado53()
    # Enquanto carrega: botão da lista completa desabilitado.
    assert not builder.HMI.Button_ListaCompleta53.isEnabled()
    _esperar_coleta(builder, qapp)

    # Tela coerente: cada aba mostra "Indisponível: ...", o rótulo não
    # finge sucesso e o botão continua desabilitado (nada pra listar).
    for lista in builder.Listas_Recomendacoes53.values():
        textos = [lista.item(i).text() for i in range(lista.count())]
        assert textos and textos[0].startswith('Indisponível:')
    assert 'indisponíveis' in builder.HMI.Label_Recomendacoes53.text()
    assert not builder.HMI.Button_ListaCompleta53.isEnabled()
    painel.deleteLater()


def test_painel_com_dados_e_botao_lista_completa(qapp, monkeypatch):
    monkeypatch.setitem(
        Rec.COLETORES, Rec.FONTE_TRADINGVIEW,
        lambda: [_reg('PETR4', Rec.FONTE_TRADINGVIEW, 0.6),
                 _reg('VALE3', Rec.FONTE_TRADINGVIEW, -0.6)])
    monkeypatch.setitem(
        Rec.COLETORES, Rec.FONTE_BRAPI,
        lambda: [_reg('PETR4', Rec.FONTE_BRAPI, 0.4)])
    builder = _builder(qapp)
    painel = builder._PainelRecomendacoes_Mercado53()
    _esperar_coleta(builder, qapp)

    lista_tv = builder.Listas_Recomendacoes53[Rec.FONTE_TRADINGVIEW]
    textos = [lista_tv.item(i).text() for i in range(lista_tv.count())]
    assert any('Top 10 Compra' in t for t in textos)
    assert any(t.startswith('★ PETR4') for t in textos)  # convergente
    assert builder.HMI.Button_ListaCompleta53.isEnabled()

    # Botão abre o popup com os dados coletados (exec_ substituído
    # para não bloquear o teste numa janela modal).
    abertos = []

    class _PopupFake(object):
        def __init__(self, hmi, por_fonte, convergentes, parent=None):
            abertos.append((por_fonte, convergentes))

        def exec_(self):
            return 0

    monkeypatch.setattr(PageBuilders, 'RecomendacoesWindow', _PopupFake)
    builder.HMI.Button_ListaCompleta53.click()
    assert len(abertos) == 1
    por_fonte, convergentes = abertos[0]
    assert por_fonte[Rec.FONTE_TRADINGVIEW]['registros']
    assert 'PETR4' in convergentes
    painel.deleteLater()


def test_popup_filtros(qapp):
    por_fonte = {
        Rec.FONTE_TRADINGVIEW: {'erro': None, 'registros': [
            _reg('PETR4', Rec.FONTE_TRADINGVIEW, 0.6),
            _reg('VALE3', Rec.FONTE_TRADINGVIEW, -0.6)]},
        Rec.FONTE_BRAPI: {'erro': 'sem token', 'registros': []},
    }
    janela = RecomendacoesWindow(_HMIFake(), por_fonte, {})
    assert janela.Tabela.rowCount() == 2
    janela.Busca_Ticker.setText('petr')
    assert janela.Tabela.rowCount() == 1
    assert 'PETR4' in janela.Tabela.item(0, 0).text()
    janela.Busca_Ticker.setText('')
    janela.Combo_Recomendacao.setCurrentText(Rec.VENDA)
    assert janela.Tabela.rowCount() == 1
    assert 'VALE3' in janela.Tabela.item(0, 0).text()
    janela.close()
