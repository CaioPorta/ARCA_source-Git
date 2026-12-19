"""Testes da categoria Defect separada de Skipped no report.

Objetivo: garantir que teste com marker defect não executa, é contado
como Defect (não como Skipped, sem dupla contagem) e que skip genuíno
continua Skipped, no resumo do pytest e no dashboard.
"""

import importlib.util
import os
from types import SimpleNamespace

import pytest

from tests.libs import custom_status


class _FakeMarker:
    def __init__(self, reason):
        self.args = (reason,)
        self.kwargs = {}


class _FakeItem:
    def __init__(self, nodeid, defect_reason=None):
        self.nodeid = nodeid
        self._defect_reason = defect_reason
        self.added_markers = []

    def iter_markers(self, name=None):
        assert name == "defect"
        if self._defect_reason is None:
            return iter(())
        return iter((_FakeMarker(self._defect_reason),))

    def add_marker(self, marker):
        self.added_markers.append(marker)


def _skipped_report(nodeid, longrepr, defect_reasons=None):
    report = SimpleNamespace(
        nodeid=nodeid,
        outcome="skipped",
        skipped=True,
        passed=False,
        failed=False,
        longrepr=longrepr,
    )
    if defect_reasons is not None:
        report.defect_reasons = defect_reasons
    return report


def test_defect_item_recebe_skip_de_execucao():
    """
    Objetivo: item com marker defect vira skip de execução com a razão.

    Main test steps:
    1. Aplicar apply_defect_skip num item defect
    2. Verificar o marker skip adicionado com a razão do defeito
    """
    # <ACTION> Aplicar o skip de execução no item defect </ACTION>
    item = _FakeItem("test_a.py::test_defect", "DEFECT-TODO: To be investigated")
    custom_status.apply_defect_skip([item])

    # <RESULT> Um marker skip foi adicionado com a razão do defeito </RESULT>
    assert len(item.added_markers) == 1
    marker = item.added_markers[0]
    assert marker.name == "skip"
    assert marker.kwargs["reason"] == (
        "Known defect (DEFECT-TODO: To be investigated)"
    )


def test_item_sem_defect_nao_recebe_skip():
    """
    Objetivo: item sem marker defect não é alterado na coleta.

    Main test steps:
    1. Aplicar apply_defect_skip num item sem defect
    2. Verificar que nenhum marker foi adicionado
    """
    # <ACTION> Aplicar o skip de execução no item sem defect </ACTION>
    item = _FakeItem("test_a.py::test_normal")
    custom_status.apply_defect_skip([item])

    # <RESULT> Nenhum marker foi adicionado ao item </RESULT>
    assert item.added_markers == []


def test_stats_separa_defect_de_skipped_sem_dupla_contagem():
    """
    Objetivo: resumo conta Defect fora de Skipped, sem dupla contagem.

    Main test steps:
    1. Separar as stats com um report defect e um skip genuíno
    2. Verificar defect=1, skipped=1 e total preservado
    """
    # <ACTION> Separar as stats do resumo terminal </ACTION>
    defect = _skipped_report(
        "test_a.py::test_defect",
        "Known defect (DEFECT-TODO: To be investigated)",
        defect_reasons=["DEFECT-TODO: To be investigated"],
    )
    genuine = _skipped_report("test_a.py::test_skip", "Skipped: motivo normal")
    reporter = SimpleNamespace(stats={"skipped": [defect, genuine]})
    moved = custom_status.separate_defect_stats(reporter)

    # <RESULT> Defect saiu de skipped e o total não mudou </RESULT>
    assert moved == 1
    assert reporter.stats["defect"] == [defect]
    assert reporter.stats["skipped"] == [genuine]
    total = len(reporter.stats["defect"]) + len(reporter.stats["skipped"])
    assert total == 2


def test_stats_sem_defect_mantem_skipped():
    """
    Objetivo: sem report defect, skipped genuíno fica intacto.

    Main test steps:
    1. Separar as stats só com skip genuíno
    2. Verificar skipped preservado e defect vazio
    """
    # <ACTION> Separar as stats só com skip genuíno </ACTION>
    genuine = _skipped_report("test_a.py::test_skip", "Skipped: motivo normal")
    reporter = SimpleNamespace(stats={"skipped": [genuine]})
    moved = custom_status.separate_defect_stats(reporter)

    # <RESULT> Nada foi movido e defect ficou vazio </RESULT>
    assert moved == 0
    assert reporter.stats["skipped"] == [genuine]
    assert reporter.stats["defect"] == []


def test_html_row_defect_marca_result_detail():
    """
    Objetivo: linha HTML do defect traz Result detail = Defect.

    Main test steps:
    1. Montar a linha HTML de um report defect
    2. Verificar a célula Result detail e as razões
    """
    # <ACTION> Montar a linha HTML do report defect </ACTION>
    report = _skipped_report(
        "test_a.py::test_defect",
        "Known defect (DEFECT-TODO: To be investigated)",
        defect_reasons=["DEFECT-TODO: To be investigated"],
    )
    cells = []
    custom_status.pytest_html_results_table_row(report, cells)

    # <RESULT> Result detail é Defect e a razão aparece </RESULT>
    assert cells[0] == "<td>Defect</td>"
    assert "DEFECT-TODO: To be investigated" in cells[1]


def test_html_row_skip_genuino_sem_result_detail():
    """
    Objetivo: linha HTML de skip genuíno não vira Defect.

    Main test steps:
    1. Montar a linha HTML de um skip genuíno
    2. Verificar Result detail vazio
    """
    # <ACTION> Montar a linha HTML do skip genuíno </ACTION>
    report = _skipped_report("test_a.py::test_skip", "Skipped: motivo normal")
    cells = []
    custom_status.pytest_html_results_table_row(report, cells)

    # <RESULT> Result detail ficou vazio </RESULT>
    assert cells[0] == "<td></td>"


def _load_report_charts():
    path = os.path.join(
        os.path.dirname(__file__), "..", "..", "scripts", "report_charts.py"
    )
    spec = importlib.util.spec_from_file_location("report_charts", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_dashboard_conta_defect_separado_de_skipped():
    """
    Objetivo: dashboard conta Defect, Skipped e Passed à parte.

    Main test steps:
    1. Construir o modelo com um defect, um skip genuíno e um passed
    2. Verificar as contagens gerais separadas
    """
    # <ACTION> Construir o modelo do dashboard </ACTION>
    report_charts = _load_report_charts()
    phase_defect = {
        "result": "Skipped",
        "duration": "0.01",
        "log": "Known defect (DEFECT-TODO: To be investigated)",
        "resultsTableRow": ["<td>Defect</td>"],
    }
    phase_skip = {
        "result": "Skipped",
        "duration": "0.01",
        "log": "Skipped: motivo normal",
        "resultsTableRow": ["<td></td>"],
    }
    phase_passed = {
        "result": "Passed",
        "duration": "0.01",
        "log": "",
        "resultsTableRow": ["<td></td>"],
    }
    model = report_charts.build_model(
        {
            "title": "test",
            "tests": {
                "test_a.py::test_defect": [phase_defect],
                "test_a.py::test_skip": [phase_skip],
                "test_a.py::test_passed": [phase_passed],
            },
        },
        group_params=False,
    )

    # <RESULT> Cada categoria foi contada separadamente </RESULT>
    assert model["overall"] == {"Defect": 1, "Skipped": 1, "Passed": 1}
