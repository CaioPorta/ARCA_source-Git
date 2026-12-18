# -*- coding: utf-8 -*-
"""Diagnostico CI: nomear falhas em annotation legivel via API.

O log completo do runner nao e acessivel pela integracao; a
annotation do check-run e. So age no GitHub Actions.

Conteudo sanitizado pra ASCII puro, sem "::" no corpo e sem
caracteres de controle. Emissao via os.write no fd 1 (fora da
captura do pytest e sem wrap de terminal). Qualquer excecao no
proprio diagnostico vira annotation simples, nunca quebra a
suite nem some em silencio. Escape: %, CR e LF, nessa ordem.
"""
import os
import re


def _sanitize(texto):
    texto = str(texto).encode("ascii", "replace").decode("ascii")
    texto = re.sub(r"[^\x20-\x7e]", " ", texto)
    return texto.replace("::", ": :")


def _escape(texto):
    return (texto.replace("%", "%25")
                 .replace("\r", "%0D")
                 .replace("\n", "%0A"))


def _emit(nivel, message):
    comando = f"::{nivel} title=UI nav falhas::{_escape(message)}\n"
    os.write(1, comando.encode("ascii", "replace"))


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    if os.environ.get("GITHUB_ACTIONS") != "true" or exitstatus == 0:
        return
    try:
        lines = []
        counts = {}
        for key in ("failed", "error"):
            reports = terminalreporter.stats.get(key, [])
            counts[key] = len(reports)
            for report in reports:
                crash = getattr(getattr(report, "longrepr", None),
                                "reprcrash", None)
                detail = ""
                if crash is not None:
                    bruto = str(getattr(crash, "message", "") or "").strip()
                    if bruto:
                        detail = bruto.splitlines()[0][:140]
                lines.append(_sanitize(
                    f"{key} {report.nodeid} :: {detail}"))
        cabecalho = (f"failed {counts.get('failed', 0)} "
                     f"error {counts.get('error', 0)} total {len(lines)}")
        if not lines:
            lines = [f"exitstatus {exitstatus}"]
        niveis = ("error", "warning", "notice")
        for indice, start in enumerate(range(0, len(lines), 5)):
            chunk = lines[start:start + 5]
            if start == 0:
                chunk = [cabecalho] + chunk
            _emit(niveis[indice % len(niveis)], "\n".join(chunk))
    except Exception as exc:  # diagnostico nunca quebra a suite
        _emit("error", _sanitize(f"diagnostico falhou: {exc!r}"))
