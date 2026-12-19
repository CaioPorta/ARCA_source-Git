"""Status customizado "Defect" para o relatório de testes (pytest-html v4).

Uso:
    @pytest.mark.defect("DEFECT-TODO: To be investigated")
    def test_algo(...):
        ...

Semântica:
- Teste com marker ``defect`` EXECUTA normalmente, incluindo fixtures.
- Se o teste falhar ou der erro, ele é reportado na categoria
  ``Defect``, separada de ``Failed`` e de ``Skipped``: o resumo do
  pytest mostra ``N defect`` fora de ``M skipped``, a annotation de
  contagens da CI traz ``defect=`` separado de ``skipped=`` (sem
  dupla contagem), o pytest-html marca "Result detail" = "Defect" e
  o dashboard (scripts/report_charts.py) conta Defect à parte. Um
  defeito conhecido e documentado não deixa a CI vermelha.
- Se o teste passar, ele é reportado como ``Passed``; as razões são
  registradas na célula ``col-defect-reasons`` e o dashboard lista o
  caso em "Defects not observed" (marker candidato a remoção).
- Skip genuíno em teste sem marker ``defect`` continua ``Skipped``.
- Vários markers ``defect`` no mesmo teste acumulam as razões.
- O número do defeito é definido pelo Caio; até lá usa-se
  ``DEFECT-TODO``. O mesmo número só se repete para defeitos idênticos.

Os hooks são ligados em tests/conftest.py (o resumo terminal chama
``separate_defect_stats`` daqui, para não colidir com o hook de mesmo
nome do conftest). O marker em si é declarado em pytest.ini.
"""

import html
import json

import pytest

_REGISTRY = {}  # nodeid -> {"reasons": [...], "observed": bool}

RESULT_DETAIL_HEADER = "<th>Result detail</th>"
DEFECT_REASONS_HEADER = '<th class="col-defect-reasons">Defect reasons</th>'

KNOWN_DEFECT_PREFIX = "Known defect observed"


def defect_reasons(item):
    """Razões de todos os markers ``defect`` do item, em ordem."""
    reasons = []
    for marker in item.iter_markers(name="defect"):
        reason = marker.kwargs.get("reason")
        if reason is None and marker.args:
            reason = marker.args[0]
        reasons.append(str(reason) if reason else "known defect")
    return reasons



def is_defect_report(report):
    """True se o report deve ser contado como Defect, não Skipped.

    Só reports skipped entram: a falha de um teste ``defect`` é
    convertida para skipped em ``pytest_runtest_makereport`` e um skip
    genuíno dentro de um teste ``defect`` também é Defect. Report
    passed de teste ``defect`` continua Passed.
    """
    if not getattr(report, "skipped", False):
        return False
    if getattr(report, "defect_reasons", None):
        return True
    info = _REGISTRY.get(getattr(report, "nodeid", ""), {})
    return bool(info.get("reasons")) and KNOWN_DEFECT_PREFIX in str(
        getattr(report, "longrepr", "")
    )


def separate_defect_stats(terminalreporter):
    """Move reports Defect de ``skipped`` para a categoria ``defect``.

    Chamado no início do ``pytest_terminal_summary`` do conftest, antes
    de o pytest imprimir a linha final de contagens: o resumo passa a
    mostrar ``N defect`` separado de ``M skipped``, sem dupla contagem.
    Um mesmo teste pode gerar mais de um report Defect (falha no corpo
    e erro no teardown, por exemplo); a categoria conta testes
    distintos, como o dashboard, então só o primeiro report de cada
    nodeid entra em ``defect``. Retorna quantos testes foram movidos.
    """
    stats = terminalreporter.stats
    skipped = stats.get("skipped", [])
    defect_reports = [report for report in skipped if is_defect_report(report)]
    if not defect_reports:
        stats.setdefault("defect", [])
        return 0
    stats["skipped"] = [
        report for report in skipped if report not in defect_reports
    ]
    seen = {report.nodeid for report in stats.get("defect", [])}
    defect = []
    for report in defect_reports:
        if report.nodeid not in seen:
            seen.add(report.nodeid)
            defect.append(report)
    stats["defect"] = stats.get("defect", []) + defect
    return len(defect)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    reasons = defect_reasons(item)
    if not reasons:
        return
    observed = _REGISTRY.get(item.nodeid, {}).get("observed", False)
    _REGISTRY[item.nodeid] = {"reasons": reasons, "observed": observed}
    report.defect_reasons = reasons
    if report.failed:
        _REGISTRY[item.nodeid]["observed"] = True
        # O teste executou e falhou: vira Defect, não Failed nem Skipped.
        original = ""
        if report.longrepr is not None:
            original = str(report.longrepr).strip().splitlines()[-1] if str(report.longrepr).strip() else ""
        message = "%s (%s)" % (KNOWN_DEFECT_PREFIX, "; ".join(reasons))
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
    reasons = getattr(report, "defect_reasons", None) or info.get("reasons", [])
    observed = info.get("observed", False)
    # observed pode ainda não estar marcado quando o pytest-html monta a
    # linha; o longrepr da falha convertida é a fonte confiável.
    if reasons and report.skipped and KNOWN_DEFECT_PREFIX in str(report.longrepr):
        observed = True
    is_defect = bool(reasons) and report.skipped and (
        observed or getattr(report, "defect_reasons", None)
    )
    detail = "Defect" if is_defect else ""
    cells.append("<td>%s</td>" % detail)
    # Razões só para teste que passou (defeito não observado); no caso
    # Defect a razão já está no longrepr, para não duplicar.
    shown = reasons if (reasons and not observed and report.passed) else []
    cells.append(
        '<td class="col-defect-reasons" data-reasons="%s">%s</td>'
        % (
            html.escape(json.dumps(shown), quote=True),
            html.escape("; ".join(shown)),
        )
    )
