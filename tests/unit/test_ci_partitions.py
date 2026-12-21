"""Testes da partição da CI em 5 runs (scripts/ci_partitions.py).

Objetivo: garantir que nenhum arquivo de teste some da CI nem roda em
dois runs quando a suíte é dividida em básicos / DB funcional / DB unitário / UI funcional /
UI unitário, e que a agregação dos relatórios acusa sobreposição.
"""

from pathlib import Path

import pytest

from tests.libs.core_helpers import (
    REPO_ROOT, ci_partitions, report_charts)


def test_particao_cobre_todos_os_arquivos_de_teste():
    """
    Objetivo: todo tests/**/test_*.py pertence a exatamente uma partição
    da CI, e todo arquivo básico listado existe.

    Condições iniciais:
    - Suíte completa do projeto, a conferir na divisão da CI.
    - Sem internet necessária.

    Aspectos técnicos:
    - Só lê arquivos do repositório.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1. Listar os arquivos de teste do repositório.
    2. Classificar cada um na sua partição.
    3. Conferir que nenhum ficou sem partição e que os básicos existem.
    """
    # <ACTION> Listar os arquivos de teste e classificar cada um. </ACTION>
    arquivos = sorted(
        caminho.relative_to(REPO_ROOT).as_posix()
        for caminho in (REPO_ROOT / "tests").rglob("test_*.py")
    )
    sem_particao = [a for a in arquivos if ci_partitions.particao_do_arquivo(a) is None]
    basicos_inexistentes = [
        b for b in ci_partitions.TESTES_BASICOS if not (REPO_ROOT / b).is_file()
    ]

    # <RESULT> Nenhum arquivo sem partição e nenhum básico inexistente. </RESULT>
    assert sem_particao == [], f"arquivos fora das partições da CI: {sem_particao}"
    assert basicos_inexistentes == [], f"básicos inexistentes: {basicos_inexistentes}"


def test_agregacao_de_relatorios_acusa_teste_duplicado():
    """
    Objetivo: agregar relatórios de runs sobrepostos falha nomeando o
    teste duplicado, em vez de contar o mesmo teste duas vezes no
    relatório final.

    Condições iniciais:
    - Dois relatórios simulados com o mesmo teste.
    - Sem internet necessária.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1. Montar dois relatórios com o mesmo teste.
    2. Agregar os dois.
    3. Conferir o erro nomeando o teste duplicado.
    """
    # <ACTION> Agregar dois relatórios contendo o mesmo teste. </ACTION>
    relatorio = {"title": "run", "tests": {"tests/ui/test_x.py::test_x": []}}

    # <RESULT> A agregação falha nomeando o teste duplicado. </RESULT>
    with pytest.raises(SystemExit, match=r"test_x"):
        report_charts.merge_reports([relatorio, relatorio])


def test_argumentos_pytest_excluem_basicos_com_caminho_absoluto():
    """
    Objetivo: a partição completa exclui os arquivos básicos com
    --ignore de caminho absoluto (o conftest faz chdir para
    src/assets; --ignore relativo não excluía nada e o básico
    rodava duplicado, quebrando o relatório agregado).

    Condições iniciais:
    - Divisão da CI definida, sem executar teste nenhum.
    - Sem internet necessária.

    Aspectos técnicos:
    - Só lê a definição das partições.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1. Pedir os argumentos de coleta das três partições.
    2. Conferir que todo caminho é absoluto e que a UI exclui cada
       básico que está dentro de tests/functional/ui.
    """
    # <ACTION> Pedir os argumentos das cinco partições. </ACTION>
    argumentos = {
        particao: ci_partitions.argumentos_pytest(particao)
        for particao in ci_partitions.PARTICOES
    }

    # <RESULT> Caminhos absolutos e exclusão dos básicos na UI.
    # </RESULT>
    for particao, args in argumentos.items():
        for arg in args:
            caminho = arg.removeprefix("--ignore=")
            assert Path(caminho).is_absolute(), (
                f"{particao}: caminho relativo {arg!r} não exclui "
                "nada depois do chdir do conftest")
    ignores_ui = [a for a in argumentos["ui-funcional"]
                  if a.startswith("--ignore=")]
    for basico in ci_partitions.TESTES_BASICOS:
        if basico.startswith("tests/functional/ui/"):
            assert f"--ignore={REPO_ROOT / basico}" in ignores_ui


def test_particoes_sao_as_cinco_da_ci():
    """
    Objetivo: as partições são exatamente as cinco apresentadas na CI,
    na ordem, e um arquivo em tests/unit/ui é UI unitário (não DB
    unitário, embora esteja dentro de tests/unit).

    Condições iniciais:
    - Divisão da CI definida, sem executar teste nenhum.
    - Sem internet necessária.

    Aspectos técnicos:
    - Só lê a definição das partições.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1. Conferir a lista de partições.
    2. Classificar um arquivo de cada pasta.
    """
    # <ACTION> Conferir partições e classificação por pasta. </ACTION>
    classificacao = {
        caminho: ci_partitions.particao_do_arquivo(caminho)
        for caminho in [
            "tests/functional/db/test_x.py",
            "tests/unit/test_x.py",
            "tests/functional/ui/test_x.py",
            "tests/unit/ui/test_x.py",
        ]
    }

    # <RESULT> Cinco partições na ordem e cada pasta na sua. </RESULT>
    assert ci_partitions.PARTICOES == [
        "basicos", "db-funcional", "db-unitario",
        "ui-funcional", "ui-unitario",
    ]
    assert classificacao == {
        "tests/functional/db/test_x.py": "db-funcional",
        "tests/unit/test_x.py": "db-unitario",
        "tests/functional/ui/test_x.py": "ui-funcional",
        "tests/unit/ui/test_x.py": "ui-unitario",
    }
