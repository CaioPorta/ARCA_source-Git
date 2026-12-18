# -*- coding: utf-8 -*-
"""Diagnostico CI: nomear falhas em annotation legivel via API.

O log completo do runner nao e acessivel pela integracao; a
annotation do check-run e. So age no GitHub Actions.

Conteudo sanitizado pra ASCII puro, sem "::" no corpo e sem
caracteres de controle: detalhe de erro com acento/mojibake faz
o runner descartar o workflow command inteiro (annotation some).
Uma annotation por grupo de 5 falhas, niveis alternados pra nao
estourar o limite de 10 annotations por nivel/step do GitHub.
Escape de workflow command: %, CR e LF, nessa ordem.
"""
import os
import re


def _sanitize(texto):
    texto = texto.encode("ascii", "replace").decode("ascii")
    texto = re.sub(r"[^\x20-\x7e]", " ", texto)
    return texto.replace("::", ": :")


def _escape(texto):
    return (texto.replace("%", "%25")
                 .replace("\r", "%0D")
                 .replace("\n", "%0A"))


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    if os.environ.get("GITHUB_ACTIONS") != "true" or exitstatus == 0:
        return
    lines = []
    counts = {}
    for key in ("failed", "error"):
        reports = terminalreporter.stats.get(key, [])
        counts[key] = len(reports)
        for report in reports:
            crash = getattr(getattr(report, "longrepr", None),
                            "reprcrash", None)
            detail = ""
            if crash is not None and getattr(crash, "message", ""):
                detail = crash.message.strip().splitlines()[0][:140]
            lines.append(_sanitize(f"{key} {report.nodeid} :: {detail}"))
    cabecalho = (f"failed {counts.get('failed', 0)} "
                 f"error {counts.get('error', 0)} total {len(lines)}")
    if not lines:
        lines = [f"exitstatus {exitstatus}"]
    niveis = ("error", "warning", "notice")
    terminalreporter.ensure_newline()
    for indice, start in enumerate(range(0, len(lines), 5)):
        chunk = lines[start:start + 5]
        if start == 0:
            chunk = [cabecalho] + chunk
        message = _escape("\n".join(chunk))
        nivel = niveis[indice % len(niveis)]
        terminalreporter.write_line(
            f"::{nivel} title=UI nav falhas::{message}")
