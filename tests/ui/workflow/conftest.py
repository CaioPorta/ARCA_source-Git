# -*- coding: utf-8 -*-
"""Diagnóstico CI: nomear falhas em annotation legível via API.

O log completo do runner não é acessível pela integração; a
annotation do check-run é. Só age no GitHub Actions.
"""
import os


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    if os.environ.get("GITHUB_ACTIONS") != "true" or exitstatus == 0:
        return
    lines = []
    for key in ("failed", "error"):
        for report in terminalreporter.stats.get(key, []):
            crash = getattr(getattr(report, "longrepr", None),
                            "reprcrash", None)
            detail = ""
            if crash is not None:
                detail = f"{crash.path}:{crash.lineno} {crash.message}"
            texto = str(getattr(report, "longreprtext", "") or "")
            cauda = " | ".join(texto.strip().splitlines()[-6:])
            detail = f"{detail} || {cauda}"[:350]
            lines.append(f"{key} {report.nodeid} :: {detail}")
    if not lines:
        lines = [f"exitstatus={exitstatus} stats="
                 + ",".join(f"{k}:{len(v)}" for k, v in
                            terminalreporter.stats.items())]
    for start in range(0, len(lines), 5):
        chunk = lines[start:start + 5]
        message = "\n".join(chunk).replace("::", ": :").replace("%", "%25") \
            .replace("\r", "%0D").replace("\n", "%0A")
        os.write(1, f"::error title=UI nav falhas::{message}\n"
                 .encode("utf-8", "replace"))
