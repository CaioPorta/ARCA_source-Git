# -*- coding: utf-8 -*-
"""Diagnostico CI: nomear falhas em annotation legivel via API.

O log completo do runner nao e acessivel pela integracao; a
annotation do check-run e. So age no GitHub Actions.

Emissao incremental: cada falha vira annotation na hora
(pytest_runtest_logreport), nao no fim da suite. Se um clique
derrubar o processo Qt, o terminal_summary nunca roda e as
falhas anteriores somem junto. Niveis alternados pra nao
estourar o limite de 10 annotations por nivel/step.
Conteudo sanitizado ASCII, sem "::" no corpo. Escape: %, CR, LF.
"""
import os
import re

_contador = [0]
_config = [None]
_niveis = ("error", "warning", "notice")


def _sanitize(texto):
    texto = str(texto).encode("ascii", "replace").decode("ascii")
    texto = re.sub(r"[^\x20-\x7e]", " ", texto)
    return texto.replace("::", ": :")


def _escape(texto):
    return (texto.replace("%", "%25")
                 .replace("\r", "%0D")
                 .replace("\n", "%0A"))


def pytest_collection_modifyitems(session, config, items):
    # conftest de subdiretorio carrega depois do pytest_configure;
    # este hook e o primeiro ponto confiavel pra guardar o config.
    _config[0] = config


def _emit(message):
    nivel = _niveis[_contador[0] % len(_niveis)]
    _contador[0] += 1
    comando = f"::{nivel} title=UI nav falhas::{_escape(message)}\n"
    dados = comando.encode("ascii", "replace")
    capture = None
    if _config[0] is not None:
        capture = _config[0].pluginmanager.get_plugin("capturemanager")
    if capture is not None:
        with capture.global_and_fixture_disabled():
            os.write(1, dados)
    else:
        os.write(1, dados)


def pytest_runtest_logreport(report):
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    if report.outcome != "failed":
        return
    try:
        crash = getattr(getattr(report, "longrepr", None),
                        "reprcrash", None)
        detail = ""
        if crash is not None:
            bruto = str(getattr(crash, "message", "") or "").strip()
            if bruto:
                detail = bruto.splitlines()[0][:140]
        _emit(_sanitize(
            f"{report.when} {report.nodeid} :: {detail}"))
    except Exception as exc:
        _emit(_sanitize(f"diagnostico falhou: {exc!r}"))


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    stats = terminalreporter.stats
    _emit("resumo failed {} error {} passed {} exitstatus {}".format(
        len(stats.get("failed", [])), len(stats.get("error", [])),
        len(stats.get("passed", [])), exitstatus))
