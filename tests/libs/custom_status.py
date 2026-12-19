"""Status customizado "Defect" para o relatório de testes (pytest-html v4).

Uso:
    @pytest.mark.defect("DEFECT-TODO: To be investigated")
    def test_algo(...):
        ...

Semântica:
- Teste com marker ``defect`` se comporta como skip na execução: o corpo
  não roda (nem fixtures), então um defeito conhecido não deixa a CI
  vermelha nem derruba o processo.
- No report, Defect é uma categoria própria, separada de Skipped:
  o resumo do pytest mostra ``N defect`` fora de ``M skipped``, a
  annotation de contagens da CI traz ``defect=`` separado de
  ``skipped=`` (sem dupla contagem) e o dashboard
  (scripts/report_charts.py) conta o status "Defect" à parte, com a
  coluna "Result detail" = "Defect" no pytest-html.
- Skip genuíno (``@pytest.mark.skip`` e afins) continua Skipped.
- Como o teste não executa, não há detecção de "defeito não observado":
  ao corrigir o defeito, remover o marker e rodar o teste de novo.
- Vários markers ``defect`` no mesmo teste acumulam as razões.
- O número do defeito é definido pelo Caio; até lá usa-se
  ``DEFECT-TODO``. O mesmo número só se repete para defeitos idênticos.

Os hooks são ligados em tests/conftest.py (coleta e resumo terminal
chamam as funções daqui, para não colidir com os hooks de mesmo nome
do conftest). O marker em si é declarado em pytest.ini.
"""

import html
import json

import pytest

_REGISTRY = {}  # nodeid -> {"reasons": [...], "observed": bool}

RESULT_DETAIL_HEADER = "<th>Result detail</th>"
DEFECT_REASONS_HEADER = '<th class="col-defect-reasons">Defect reasons</th>'

KNOWN_DEFECT_PREFIX = "Known defect"


def defect_reasons(item):
    """Razões de todos os markers ``defect`` do item, em ordem."""
    reasons = []
    for marker in item.iter_markers(name="defect"):
        reason = marker.kwargs.get("reason")
        if reason is None and marker.args:
            reason = marker.args[0]
        reasons.append(str(reason) if reason else "known defect")
    return reasons


def apply_defect_skip(items):
    """Marca itens ``defect`` como skip de execução, com a razão no motivo.

    Chamado pelo ``pytest_collection_modifyitems`` do conftest. O motivo
    "Known defect (<razões>)" é reconhecido pelo report_charts.py para
    agrupar por issue conhecida.
    """
    for item in items:
        reasons = defect_reasons(item)
        if not reasons:
            continue
        _REGISTRY[item.nodeid] = {"reasons": reasons, "observed": True}
        item.add_marker(
            pytest.mark.skip(
                reason="%s (%s)" % (KNOWN_DEFECT_PREFIX, "; ".join(reasons))
            )
        )


def is_defect_report(report):
    """True se o report é de um teste com marker ``defect``."""
    if getattr(report, "defect_reasons", None):
        return True
    info = _REGISTRY.get(getattr(report, "nodeid", ""), {})
    if info.get("reasons") and getattr(report, "skipped", False):
        return KNOWN_DEFECT_PREFIX in str(getattr(report, "longrepr", ""))
    return False


def separate_defect_stats(terminalreporter):
    """Move reports Defect de ``skipped`` para a categoria ``defect``.

    Chamado no início do ``pytest_terminal_summary`` do conftest, antes
    de o pytest imprimir a linha final de contagens: o resumo passa a
    mostrar ``N defect`` separado de ``M skipped``, sem dupla contagem
    (o total de reports não muda). Retorna quantos foram movidos.
    """
    stats = terminalreporter.stats
    skipped = stats.get("skipped", [])
    defect = [report for report in skipped if is_defect_report(report)]
    if not defect:
        stats.setdefault("defect", [])
        return 0
    stats["skipped"] = [report for report in skipped if report not in defect]
    stats["defect"] = stats.get("defect", []) + defect
    return len(defect)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    reasons = defect_reasons(item)
    if not reasons:
        return
    _REGISTRY[item.nodeid] = {"reasons": reasons, "observed": True}
    report.defect_reasons = reasons
    if report.failed:
        # Rede de segurança: o skip de coleta já impede a execução, mas
        # se alguma fase falhar mesmo assim, vira Defect, não Failed.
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
    is_defect = bool(reasons) and report.skipped and (
        KNOWN_DEFECT_PREFIX in str(report.longrepr)
        or getattr(report, "defect_reasons", None)
    )
    detail = "Defect" if is_defect else ""
    cells.append("<td>%s</td>" % detail)
    shown = reasons if is_defect else []
    cells.append(
        '<td class="col-defect-reasons" data-reasons="%s">%s</td>'
        % (
            html.escape(json.dumps(shown), quote=True),
            html.escape("; ".join(shown)),
        )
    )
