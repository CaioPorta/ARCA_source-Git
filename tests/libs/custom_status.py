"""Status customizado "Defect" para o relatório de testes (pytest-html v4).

Uso:
    @pytest.mark.defect("falha conhecida na main: <descrição ou issue>")
    def test_algo(...):
        ...

Semântica (consumida por scripts/report_charts.py):
- Teste com marker ``defect`` que FALHA (ou erra) é reportado como *skip*
  com a coluna "Result detail" = "Defect". O dashboard conta esses casos
  como status próprio "Defect", fora de Failed/Skipped — ou seja, falha
  conhecida e documentada não deixa a CI vermelha, mas continua visível.
- Teste com marker ``defect`` que PASSA continua "Passed" e as razões são
  registradas na célula ``col-defect-reasons``; o dashboard lista esses
  casos em "Defects not observed" (defeito marcado não se manifestou —
  candidato a remover o marker).
- Vários markers ``defect`` no mesmo teste acumulam as razões.

Os hooks são registrados em tests/conftest.py. O marker em si é declarado
em pytest.ini (sem warning de marker desconhecido).
"""

import html
import json

import pytest

_REGISTRY = {}  # nodeid -> {"reasons": [...], "observed": bool}

_REGISTRY = {}  # nodeid -> {"reasons": [...], "observed": bool}

RESULT_DETAIL_HEADER = "<th>Result detail</th>"
DEFECT_REASONS_HEADER = '<th class="col-defect-reasons">Defect reasons</th>'


def defect_reasons(item):
    """Razões de todos os markers ``defect`` do item, em ordem."""
    reasons = []
    for marker in item.iter_markers(name="defect"):
        reason = marker.kwargs.get("reason")
        if reason is None and marker.args:
            reason = marker.args[0]
        reasons.append(str(reason) if reason else "known defect")
    return reasons


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    reasons = defect_reasons(item)
    if not reasons:
        return
    _REGISTRY[item.nodeid] = {"reasons": reasons, "observed": False}
    if report.failed:
        _REGISTRY[item.nodeid]["observed"] = True
        original = ""
        if report.longrepr is not None:
            original = str(report.longrepr).strip().splitlines()[-1] if str(report.longrepr).strip() else ""
        # Formato "Known defect observed (...)" é reconhecido pelo
        # report_charts.py para agrupar por issue conhecida.
        message = "Known defect observed (%s)" % "; ".join(reasons)
        if original:
            message = "%s\n%s" % (message, original)
        report.outcome = "skipped"
        report.longrepr = (str(item.fspath), item.location[1], message)


def pytest_html_results_table_header(cells):
    cells.append(RESULT_DETAIL_HEADER)
    cells.append(DEFECT_REASONS_HEADER)


def pytest_html_results_table_row(report, cells):
    # A célula "Result detail" é emitida SEM classe de propósito:
    # scripts/report_charts.py a identifica como a única <td> sem atributos.
    info = _REGISTRY.get(report.nodeid, {})
    reasons = info.get("reasons", [])
    observed = info.get("observed", False)
    # observed pode ainda não estar marcado quando o pytest-html monta a
    # linha; o longrepr do skip convertido é a fonte confiável.
    if reasons and report.skipped and "Known defect observed" in str(report.longrepr):
        observed = True
    detail = "Defect" if (reasons and observed) else ""
    cells.append("<td>%s</td>" % detail)
    # Razões só para teste que passou (defeito não observado); nos demais
    # casos a célula vai vazia para não duplicar a informação do skip.
    shown = reasons if (reasons and not observed and report.passed) else []
    cells.append(
        '<td class="col-defect-reasons" data-reasons="%s">%s</td>'
        % (
            html.escape(json.dumps(shown), quote=True),
            html.escape("; ".join(shown)),
        )
    )
