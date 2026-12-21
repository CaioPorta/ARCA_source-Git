# -*- coding: utf-8 -*-
"""Configuração local do ARCA, fora do repositório.

A configuração do e-mail de confirmação fica em
``~/.arca/config.toml`` (ver ``config.example.toml`` na raiz do repo).
Sem o arquivo, o recurso fica indisponível com log claro, em vez de
usar um valor hardcoded.
"""
import tomllib
from pathlib import Path

from core.logger_setup import logger


# O chromedriver sempre fica neste caminho relativo ao repositório.
CAMINHO_RELATIVO_CHROMEDRIVER = Path('src') / 'chromedriver.exe'
CAMINHO_CHROMEDRIVER = (
    Path(__file__).resolve().parents[3] / CAMINHO_RELATIVO_CHROMEDRIVER)


def caminho_dados_locais():
    return Path.home() / '.arca'


def caminho_config():
    return caminho_dados_locais() / 'config.toml'


# Balisas do config.example.toml, vazias, para o arquivo local inicial.
CONFIG_INICIAL = '''[email]
smtp_server = ""
port = 0
sender_email = ""
password = ""
'''


def garantir_config_local(caminho=None):
    """Cria ``~/.arca/config.toml`` vazio se ele ainda não existir.

    Chamado na abertura do app, invisível para o usuário (sem popup):
    falha de escrita só vira log, nunca impede o app de abrir.
    """
    caminho = Path(caminho) if caminho is not None else caminho_config()
    try:
        if caminho.exists():
            return caminho
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(CONFIG_INICIAL, encoding='utf-8')
    except OSError:
        logger.exception('Não foi possível criar %s', caminho)
    return caminho


def carregar_config(caminho=None):
    caminho = Path(caminho) if caminho is not None else caminho_config()
    try:
        with open(caminho, 'rb') as arquivo:
            return tomllib.load(arquivo)
    except FileNotFoundError:
        return {}
    except (OSError, tomllib.TOMLDecodeError):
        logger.exception('Configuração local inválida em %s', caminho)
        return {}


def _secao(config, nome):
    secao = config.get(nome)
    return secao if isinstance(secao, dict) else {}


# Remetente esperado, o mesmo do config.example.toml.
REMETENTE_EMAIL_CONFIRMACAO = 'confirmacaodeemailfinancas@gmail.com'


def configuracao_email(caminho=None):
    """SMTP do e-mail de confirmação, ou None sem remetente/senha.

    O remetente tem que ser o do config.example.toml; outro remetente
    é recusado (log de erro e None), para não enviar confirmação de
    uma conta qualquer por engano de preenchimento.
    """
    email = _secao(carregar_config(caminho), 'email')
    remetente = str(email.get('sender_email') or '').strip()
    senha = str(email.get('password') or '')
    if not remetente or not senha:
        return None
    if remetente != REMETENTE_EMAIL_CONFIRMACAO:
        logger.error(
            'Remetente do e-mail de confirmação inesperado em %s: %s '
            '(esperado %s, como no config.example.toml)',
            caminho or caminho_config(), remetente,
            REMETENTE_EMAIL_CONFIRMACAO)
        return None
    return {
        'smtp_server': str(email.get('smtp_server') or 'smtp.gmail.com'),
        'port': int(email.get('port') or 587),
        'sender_email': remetente,
        'password': senha,
    }


def caminho_chromedriver():
    """Caminho constante do ``src/chromedriver.exe`` do repositório.

    Resolvido a partir deste arquivo, não do diretório de trabalho:
    lançar o app de outra pasta não muda o caminho.
    """
    return str(CAMINHO_CHROMEDRIVER)
