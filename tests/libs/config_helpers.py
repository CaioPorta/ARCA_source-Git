# -*- coding: utf-8 -*-
"""Helpers dos testes de configuração local."""


def escrever_config(tmp_path, texto):
    caminho = tmp_path / 'config.toml'
    caminho.write_text(texto, encoding='utf-8')
    return str(caminho)
