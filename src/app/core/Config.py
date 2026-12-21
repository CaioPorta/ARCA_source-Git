# -*- coding: utf-8 -*-
"""Configuração local do ARCA, fora do repositório.

Segredos e caminhos específicos da máquina ficam em
``~/.arca/config.toml`` (ver ``config.example.toml`` na raiz do repo),
nunca no código versionado. Sem o arquivo, cada recurso que depende
dele fica indisponível com log claro, em vez de usar um valor
hardcoded.
"""
import os
import tomllib
from pathlib import Path

from core.logger_setup import logger


def caminho_dados_locais():
    return Path.home() / '.arca'


def caminho_config():
    return caminho_dados_locais() / 'config.toml'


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


def configuracao_email(caminho=None):
    """SMTP do e-mail de confirmação, ou None sem remetente/senha."""
    email = _secao(carregar_config(caminho), 'email')
    remetente = str(email.get('sender_email') or '').strip()
    senha = str(email.get('password') or '')
    if not remetente or not senha:
        return None
    return {
        'smtp_server': str(email.get('smtp_server') or 'smtp.gmail.com'),
        'port': int(email.get('port') or 587),
        'sender_email': remetente,
        'password': senha,
    }


def caminho_chromedriver(caminho=None):
    """Chromedriver configurado, ou o ``src/chromedriver.exe`` do repo.

    O padrão é resolvido a partir deste arquivo, não do diretório de
    trabalho: lançar o app de outra pasta não muda o caminho.
    """
    configurado = _secao(carregar_config(caminho), 'paths').get('chromedriver')
    if configurado:
        return str(Path(os.path.expandvars(
            os.path.expanduser(str(configurado)))))
    return str(Path(__file__).resolve().parents[2] / 'chromedriver.exe')


def url_atualizacao(caminho=None):
    """URL de download da atualização, ou None se não configurada."""
    url = str(_secao(carregar_config(caminho), 'updates').get('url') or '')
    return url.strip() or None
