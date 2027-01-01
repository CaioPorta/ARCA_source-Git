# -*- coding: utf-8 -*-
"""Inserção de registro novo a partir da UI.

A DB proíbe dois registros com a mesma data/hora (mesmo segundo) na
mesma tabela: ela recusa a inserção, não adiciona nada e retorna
False sinalizando a causa em
``DBManager.insercao_recusada_por_data_duplicada``. Para o usuário
isso não é proibido: a UI avança o segundo pedido de 1 em 1 até a DB
aceitar. A iteração só acontece nessa recusa; qualquer outro False
(data futura, erro de escrita) volta direto, sem nova tentativa.
"""

from datetime import timedelta


def inserir_avancando_segundo(inserir, data, recusou_por_data_duplicada):
    """Tenta inserir na data pedida, avançando +1s por duplicata.

    ``inserir(data)`` chama a DB e retorna o resultado dela: um bool
    (``AddDepositoOuSaque``, ``AddRowInCurrentDB``) ou a tupla
    ``(sucesso, need_CalcularTributacao)`` de ``AddOperacao_*``.
    ``recusou_por_data_duplicada()`` lê a flag da DB logo após cada
    tentativa. Retorna ``(resultado, data_usada)``: o resultado da
    última tentativa e a data em que ela foi feita.
    """
    while True:
        resultado = inserir(data)
        sucesso = resultado[0] if isinstance(resultado, tuple) else resultado
        if sucesso or not recusou_por_data_duplicada():
            return resultado, data
        data = data + timedelta(seconds=1)
