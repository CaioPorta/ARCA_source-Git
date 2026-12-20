# -*- coding: utf-8 -*-
"""Teste unitário do layout da figura do Modelo Cabrero.

Regressão do "UserWarning: Tight layout not applied": com o canvas
na coluna estreita da página, título em duas linhas, legenda longa
e colorbar faziam o `figura.tight_layout()` colapsar as margens e
não aplicar layout nenhum. A figura passou a usar constrained
layout, aplicado a cada desenho.
"""
import warnings

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize

from ui.mercado.HMI_PageBuilders import criar_figura_mercado53


def test_figura_cabrero_sem_warning_de_tight_layout():
    """
    Objetivo: desenhar o gráfico do Modelo Cabrero num canvas
    estreito não emite warning de layout não aplicado.

    Condições iniciais:
    - Figura do Modelo Cabrero ainda sem gráfico desenhado.
    - Sem internet necessária.

    Aspectos técnicos:
    - Canvas Agg (sem janela); figura reduzida para o tamanho
      estreito em que o tight layout colapsava.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1. Criar a figura e conferir o layout constrained.
    2. Desenhar curvas, legenda longa e colorbar em canvas estreito.
    3. Conferir que nenhum warning de layout foi emitido.
    """
    # <ACTION> Criar a figura do Modelo Cabrero </ACTION>
    # <RESULT> Figura com constrained layout, sem tight layout
    # </RESULT>
    figura = criar_figura_mercado53()
    assert type(figura.get_layout_engine()).__name__ == \
        "ConstrainedLayoutEngine"

    # <ACTION> Desenhar título em duas linhas, legenda longa e
    # colorbar num canvas estreito </ACTION>
    # <RESULT> Desenho concluído sem warning de layout </RESULT>
    figura.set_size_inches(6, 3)
    canvas = FigureCanvasAgg(figura)
    eixo = figura.add_subplot(111)
    eixo.plot([0, 1], [0, 1],
              label="Emprego formal melhorando / piorando "
                    "(variação da razão admissões/demissões)")
    eixo.plot([0, 1], [1, 0],
              label="Bolsa subindo / caindo (Ibovespa, "
                    "variação em 12 meses)")
    eixo.set_title("Emprego formal × Ibovespa — sobem juntas em "
                   "tempos bons, caem juntas em crise\n"
                   "normalizadas (z ponderado)")
    eixo.set_ylabel("desvios-padrão da média (z ponderado)")
    eixo.legend(fontsize=9)
    figura.colorbar(ScalarMappable(norm=Normalize(0, 40)), ax=eixo)
    with warnings.catch_warnings(record=True) as emitidos:
        warnings.simplefilter("always")
        canvas.draw()
    mensagens = [str(aviso.message) for aviso in emitidos]
    assert not [mensagem for mensagem in mensagens
                if "layout not applied" in mensagem], mensagens
