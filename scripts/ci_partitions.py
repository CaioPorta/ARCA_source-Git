"""Partição da suíte de testes nos 3 runs paralelos da CI.

A CI (.github/workflows/tests.yml) roda três jobs em paralelo, um por
partição, e um job final agrega os três relatórios num dashboard só
(scripts/report_charts.py aceita vários relatórios):

- ``basicos``  ("Testes básicos"): só os arquivos de TESTES_BASICOS.
  É o check obrigatório (branch protection) — se ele falhar, a PR não
  mergeia. Para adicionar um arquivo aos básicos no futuro, basta
  acrescentar o caminho em TESTES_BASICOS; ele sai automaticamente da
  partição onde estava (ui/db), sem rodar duas vezes.
- ``ui``       ("Testes de UI completa"): tests/functional/ui inteiro,
  menos os básicos que estiverem dentro de tests/functional/ui.
- ``db``       ("Testes de DB completa"): tests/functional/db e
  tests/unit (unitário não é UI nem DB funcional; vai junto do DB por
  ser o restante "backend" da suíte), menos os básicos que estiverem
  nessas pastas.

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
    python scripts/ci_partitions.py ui -- --collect-only -q
Argumentos depois de ``--`` são repassados ao pytest.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Arquivos do run "Testes básicos" (check obrigatório). Caminhos
# relativos à raiz do repositório, com barras normais.
TESTES_BASICOS = [
    "tests/functional/ui/workflow/test_workflow.py",
    "tests/functional/ui/workflow/test_registros_cripto_crud_basicos.py",
]

# Pastas de cada partição completa. "basicos" não tem pasta: é a lista
# explícita acima, e os arquivos dela são ignorados nas outras partições.
PASTAS = {
    "ui": ["tests/functional/ui"],
    "db": ["tests/functional/db", "tests/unit"],
}

PARTICOES = ["basicos", "ui", "db"]


def particao_do_arquivo(caminho: str) -> str | None:
    """Partição de um arquivo de teste (caminho relativo, barras normais)."""
    if caminho in TESTES_BASICOS:
        return "basicos"
    for particao, pastas in PASTAS.items():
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
    return args


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] not in PARTICOES:
        print(f"uso: ci_partitions.py {{{'|'.join(PARTICOES)}}} [-- args do pytest]")
        return 2
    particao, resto = argv[0], argv[1:]
    if resto[:1] == ["--"]:
        resto = resto[1:]

    # Um relatório HTML por partição; o job final agrega os três.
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
