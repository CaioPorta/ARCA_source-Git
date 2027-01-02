"""Partição da suíte de testes nos 5 runs paralelos da CI.

A CI (.github/workflows/tests.yml) roda cinco jobs em paralelo, um por
partição, e um job final agrega os cinco relatórios num dashboard só
(scripts/report_charts.py aceita vários relatórios):

- ``basicos``       ("Testes Funcionais básicos"): só os arquivos de
  TESTES_BASICOS. É o check obrigatório (branch protection) — se ele
  falhar, a PR não mergeia. Para adicionar um arquivo aos básicos no
  futuro, basta acrescentar o caminho em TESTES_BASICOS; ele sai
  automaticamente da partição onde estava, sem rodar duas vezes.
- ``db-funcional``  ("Testes de DB Funcionais completa"):
  tests/functional/db inteiro, menos os básicos que estiverem lá.
- ``db-unitario``   ("Testes de DB Unitários completa"): tests/unit
  inteiro (core/backend: DBManager, cálculos, mercado), menos
  tests/unit/ui e menos os básicos que estiverem lá.
- ``ui-funcional``  ("Testes de UI Funcionais completa"):
  tests/functional/ui inteiro, menos os básicos.
- ``ui-unitario``   ("Testes de UI Unitários completa"):
  tests/unit/ui. Hoje ainda não há teste unitário de UI: a partição
  roda vazia (relatório vazio, sem falhar) e arquivo novo nessa pasta
  entra automaticamente — e sai do db-unitario.

Organização da suíte: tests/unit/ é teste unitário (sem HMI, fontes
simuladas); tests/functional/db/ e tests/functional/ui/ são testes
funcionais (conta/banco reais e HMI verdadeira). O marker unit/
functional é aplicado pela pasta (tests/conftest.py).

Todo arquivo tests/**/test_*.py cai em exatamente uma partição —
tests/unit/test_ci_partitions.py trava isso: arquivo novo fora de
unit/functional, ou básico inexistente, quebra esse teste em vez
de sumir silenciosamente da CI.

Uso (é o que cada job da CI chama):
    python scripts/ci_partitions.py basicos
    python scripts/ci_partitions.py ui-funcional -- --collect-only -q
Argumentos depois de ``--`` são repassados ao pytest.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Arquivos do run "Testes Funcionais básicos" (check obrigatório). Caminhos
# relativos à raiz do repositório, com barras normais.
TESTES_BASICOS = [
    "tests/functional/ui/workflow/test_workflow.py",
    "tests/functional/ui/workflow/test_registros_bolsa_crud_basicos.py",
    "tests/functional/ui/workflow/test_registros_cripto_crud_basicos.py",
]

# Pastas de cada partição completa. "basicos" não tem pasta: é a lista
# explícita acima, e os arquivos dela são ignorados nas outras partições.
PASTAS = {
    "db-funcional": ["tests/functional/db"],
    "db-unitario": ["tests/unit"],
    "ui-funcional": ["tests/functional/ui"],
    "ui-unitario": ["tests/unit/ui"],
}

# Pastas que uma partição ignora por pertencerem a outra partição mais
# específica (tests/unit/ui está dentro de tests/unit, mas é UI).
IGNORAR = {
    "db-unitario": ["tests/unit/ui"],
}

PARTICOES = ["basicos", "db-funcional", "db-unitario",
             "ui-funcional", "ui-unitario"]


def particao_do_arquivo(caminho: str) -> str | None:
    """Partição de um arquivo de teste (caminho relativo, barras normais)."""
    if caminho in TESTES_BASICOS:
        return "basicos"
    # Pasta mais específica primeiro: tests/unit/ui/... é ui-unitario,
    # não db-unitario, embora esteja dentro de tests/unit.
    for particao, pastas in sorted(
            PASTAS.items(),
            key=lambda item: max(len(pasta) for pasta in item[1]),
            reverse=True):
        if any(caminho == pasta or caminho.startswith(pasta + "/") for pasta in pastas):
            return particao
    return None


def argumentos_pytest(particao: str) -> list[str]:
    """Argumentos de coleta do pytest para uma partição.

    Caminhos absolutos: o conftest da raiz faz chdir para
    src/assets na importação, então um ``--ignore`` relativo é
    resolvido a partir de lá e não exclui nada — o arquivo básico
    rodava de novo na partição completa e duplicava no relatório
    agregado.
    """
    if particao == "basicos":
        return [str(REPO_ROOT / basico) for basico in TESTES_BASICOS]
    pastas = PASTAS[particao]
    args = [str(REPO_ROOT / pasta) for pasta in pastas]
    # Básico dentro de uma pasta completa sai dela: roda só no run básico.
    for basico in TESTES_BASICOS:
        if any(basico.startswith(pasta + "/") for pasta in pastas):
            args.append(f"--ignore={REPO_ROOT / basico}")
    for pasta in IGNORAR.get(particao, []):
        args.append(f"--ignore={REPO_ROOT / pasta}")
    return args


def arquivos_da_particao(particao: str) -> list[Path]:
    """Arquivos test_*.py que a partição executaria hoje."""
    if particao == "basicos":
        return [REPO_ROOT / basico for basico in TESTES_BASICOS]
    ignorar = [REPO_ROOT / pasta for pasta in IGNORAR.get(particao, [])]
    arquivos = []
    for pasta in PASTAS[particao]:
        for caminho in sorted((REPO_ROOT / pasta).rglob("test_*.py")):
            if caminho.relative_to(REPO_ROOT).as_posix() in TESTES_BASICOS:
                continue
            if any(caminho == i or i in caminho.parents for i in ignorar):
                continue
            arquivos.append(caminho)
    return arquivos


def escrever_relatorio_vazio(particao: str) -> Path:
    """Relatório pytest-html vazio para partição ainda sem testes.

    O job final agrega um relatório por partição; sem este arquivo a
    agregação falharia por relatório ausente. O blob JSON vazio é o
    formato que scripts/report_charts.py lê.
    """
    import html as _html
    import json as _json

    blob = _html.escape(_json.dumps(
        {"title": f"test_results_{particao}.html", "tests": {}}),
        quote=True)
    destino = (REPO_ROOT / "tests" / "test_output"
               / f"test_results_{particao}.html")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(
        "<!DOCTYPE html><html><head><meta charset='utf-8'>"
        f"<title>{particao}</title></head><body>"
        f"<p>Partição {particao}: nenhum teste ainda.</p>"
        f'<div data-jsonblob="{blob}"></div>'
        "</body></html>",
        encoding="utf-8")
    return destino


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] not in PARTICOES:
        print(f"uso: ci_partitions.py {{{'|'.join(PARTICOES)}}} [-- args do pytest]")
        return 2
    particao, resto = argv[0], argv[1:]
    if resto[:1] == ["--"]:
        resto = resto[1:]

    if not arquivos_da_particao(particao):
        destino = escrever_relatorio_vazio(particao)
        print(f"partição {particao} sem testes ainda; "
              f"relatório vazio em {destino}")
        return 0

    # Um relatório HTML por partição; o job final agrega os cinco.
    comando = [
        sys.executable, "-m", "pytest",
        *argumentos_pytest(particao),
        "-v",
        f"--html=test_results_{particao}.html",
        "--self-contained-html",
        *resto,
    ]
    print("+", " ".join(comando), flush=True)
    return subprocess.call(comando, cwd=REPO_ROOT)


if __name__ == "__main__":
    sys.exit(main())
