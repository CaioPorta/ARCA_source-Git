# -*- coding: utf-8 -*-
"""Configuração local (~/.arca/config.toml) fora do repositório."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'app'))

from unittest.mock import Mock

from core import Config
from tests.libs.config_helpers import escrever_config




def test_sem_config_email_indisponivel(tmp_path):
    """
    Sem config.toml, o e-mail de confirmação fica indisponível.

    Condições iniciais:
    - Nenhuma configuração local presente.
    - Sem internet necessária.

    Aspectos técnicos:
    - Arquivo temporário inexistente.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Pedir a configuração de e-mail.
    2 - Conferir que ela é None, sem valor hardcoded.
    """
    # <ACTION> Pedir a configuração de e-mail sem config.toml </ACTION>
    resultado = Config.configuracao_email(str(tmp_path / 'config.toml'))
    # <RESULT> Nenhuma configuração de e-mail é inventada </RESULT>
    assert resultado is None


def test_config_email_completa(tmp_path):
    """
    Config.toml completo fornece servidor, porta, remetente e senha.

    Condições iniciais:
    - Configuração local de e-mail preenchida.
    - Sem internet necessária.

    Aspectos técnicos:
    - Arquivo temporário com valores fictícios.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Pedir a configuração de e-mail.
    2 - Conferir os quatro valores lidos do arquivo.
    """
    caminho = escrever_config(tmp_path, '[email]\n'
                        'smtp_server = "smtp.exemplo.com"\n'
                        'port = 2525\n'
                        'sender_email = "remetente@exemplo.com"\n'
                        'password = "segredo-ficticio"\n')
    # <ACTION> Pedir a configuração de e-mail do config.toml </ACTION>
    resultado = Config.configuracao_email(caminho)
    # <RESULT> Os valores vêm do arquivo local </RESULT>
    assert resultado == {
        'smtp_server': 'smtp.exemplo.com',
        'port': 2525,
        'sender_email': 'remetente@exemplo.com',
        'password': 'segredo-ficticio',
    }


def test_config_email_sem_senha_indisponivel(tmp_path):
    """
    Remetente sem senha não habilita o envio de e-mail.

    Condições iniciais:
    - Configuração local de e-mail incompleta.
    - Sem internet necessária.

    Aspectos técnicos:
    - Arquivo temporário só com o remetente.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Pedir a configuração de e-mail.
    2 - Conferir que ela é None.
    """
    caminho = escrever_config(tmp_path, '[email]\n'
                        'sender_email = "remetente@exemplo.com"\n')
    # <ACTION> Pedir a configuração de e-mail incompleta </ACTION>
    resultado = Config.configuracao_email(caminho)
    # <RESULT> E-mail indisponível sem senha configurada </RESULT>
    assert resultado is None


def test_chromedriver_constante_fora_do_cwd(tmp_path, monkeypatch):
    """
    O chromedriver é a constante src/chromedriver.exe do repositório.

    Condições iniciais:
    - App lançado de uma pasta qualquer.
    - Sem internet necessária.

    Aspectos técnicos:
    - Diretório de trabalho temporário.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Mudar para uma pasta temporária e pedir o caminho.
    2 - Conferir src/chromedriver.exe, sem depender da pasta atual.
    """
    monkeypatch.chdir(tmp_path)
    # <ACTION> Pedir o caminho do chromedriver de outra pasta </ACTION>
    resultado = Config.caminho_chromedriver()
    # <RESULT> Caminho do repo, independente do diretório atual </RESULT>
    assert resultado == str(Config.CAMINHO_CHROMEDRIVER)
    assert resultado.endswith(os.path.join('src', 'chromedriver.exe'))
    assert not resultado.startswith(str(tmp_path))


def test_config_invalida_nao_quebra(tmp_path, monkeypatch):
    """
    Config.toml inválido é logado e tratado como ausente.

    Condições iniciais:
    - Configuração local com sintaxe inválida.
    - Sem internet necessária.

    Aspectos técnicos:
    - Arquivo temporário inválido.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Carregar a configuração inválida.
    2 - Conferir dicionário vazio, sem exceção.
    """
    caminho = escrever_config(tmp_path, '[email\nsem fechar\n')
    monkeypatch.setattr(Config, 'logger', Mock())
    # <ACTION> Carregar o config.toml inválido </ACTION>
    resultado = Config.carregar_config(caminho)
    # <RESULT> Configuração vazia, sem quebrar o app </RESULT>
    assert resultado == {}
