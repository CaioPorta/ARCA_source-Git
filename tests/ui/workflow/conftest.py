# -*- coding: utf-8 -*-
"""Diagnostico CI: nomear falhas em annotation legivel via API.

O log completo do runner nao e acessivel pela integracao; a
annotation do check-run e. So age no GitHub Actions.

Emissao: uma unica annotation com todas as falhas (nomes exatos +
primeira linha do erro), escrita fora da captura do pytest
(capturemanager desativado + stdout real). Sem isso o comando
::error:: cai no buffer de captura e nunca chega ao runner;
com varias annotations, o limite de 10 por nivel/step do GitHub
descarta o excedente. Escape de workflow command: %, CR e LF,
nessa ordem, so no corpo da mensagem.
"""
import os
import sys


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
                detail = crash.message.strip().splitlines()[0][:160]
            lines.append(f"{key} {report.nodeid} :: {detail}")
    if not lines:
        lines = [f"exitstatus={exitstatus} stats="
                 + ",".join(f"{k}:{len(v)}" for k, v in
                            terminalreporter.stats.items())]
    title = (f"UI nav falhas failed={counts.get('failed', 0)} "
             f"error={counts.get('error', 0)} total={len(lines)}")
    message = _escape("\n".join(lines))
    comando = f"::error title={title}::{message}"
    capture = config.pluginmanager.get_plugin("capturemanager")
    if capture is not None:
        with capture.global_and_fixture_disabled():
            print(comando, file=sys.__stdout__, flush=True)
    else:
        print(comando, file=sys.__stdout__, flush=True)
