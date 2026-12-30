# -*- coding: utf-8 -*-
"""Sequências específicas de Cripto — Testes básicos.

Objetivo: registrar pela HMI verdadeira, operação a operação,
as sequências específicas das planilhas de referência
(dados.xlsx, dados2.xlsx e dados3.xlsx), conferindo resultado,
cotação BRL, volume e estoque, custo e preço médio das moedas
afetadas a cada registro, como nas sequências específicas de
Bolsa. A primeira divergência para o teste: o erro da primeira
cascata todo o resto. Estes testes rodam no run "Testes
básicos" da CI (scripts/ci_partitions.py).
"""
import pytest

import tests.libs.crud_cripto_helpers as crud
import tests.libs.ui_nav_helpers as nav
from tests.libs.logger_setup import logger


# 227 operações pela UI: acima do timeout padrão de 90s no runner.
@pytest.mark.timeout(300)
@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_sequencia_especifica_1(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: registrar as 227 operações (2021-02-07 a 2021-08-31, 18 moedas)
    pela UI, conferindo cada operação no Refinado contra a
    planilha de referência. Usuário insere data (UTC-3),
    par, tipo, preço, quantidade, taxa e moeda da taxa;
    harness insere conversão e observação.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.
    - Tolerâncias de arredondamento da planilha: relativa
      de 2e-4, resultado com mínimo de R$ 0,15 e custo com
      mínimo de R$ 0,02. Preço médio esperado zero (estoque
      residual ~0) não é conferido.
    - Resultado das linhas 138 e 144 da planilha não fecha
      com a fórmula (diferenças de R$ 1,74 e R$ 37,68):
      incoerência da planilha, não conferido.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Registrar RECEIVE BRL qtt 50.55 a 1 em 2021-02-07 16:14:16: resultado 0.
    2. Registrar RECEIVE BRL qtt 49.45 a 1 em 2021-02-07 16:35:09: resultado 0.
    3. Registrar BUY BTCBRL qtt 0.000477 a 209292 em 2021-02-07 16:47:58: resultado 0.
    4. Registrar SELL BTCBRL qtt 0.0002 a 300000 em 2021-02-19 15:51:36: resultado 0.
    5. Registrar BUY BTCBRL qtt 9.8e-05 a 306573 em 2021-02-22 01:00:20: resultado 0.
    6. Registrar BUY BTCBRL qtt 0.000102 a 295000 em 2021-02-22 09:20:54: resultado 0.
    7. Registrar SELL BTCBRL qtt 0.000334 a 302000 em 2021-02-22 12:02:39: resultado 0.
    8. Registrar SELL BTCBRL qtt 0.000143 a 300000 em 2021-02-22 17:02:57: resultado 0.
    9. Registrar BUY BTCBRL qtt 0.000476 a 302099 em 2021-02-22 18:08:28: resultado 0.
    10. Registrar SELL BTCEUR qtt 0.000475 a 44722.35 em 2021-02-22 18:08:52: resultado 0.
    11. Registrar BUY BTCEUR qtt 0.000276 a 39200 em 2021-02-23 11:38:27: resultado 0.
    12. Registrar BUY BTCEUR qtt 0.000273 a 38000 em 2021-02-23 11:51:57: resultado 0.
    13. Registrar SELL BTCBRL qtt 0.000549 a 260696 em 2021-02-23 16:24:27: resultado 0.
    14. Registrar BUY BTCBRL qtt 0.000189 a 265000 em 2021-02-23 18:11:53: resultado 0.
    15. Registrar SELL BTCBRL qtt 0.000189 a 270000 em 2021-02-23 18:24:04: resultado 0.
    16. Registrar BUY BTCBRL qtt 0.000163 a 265074 em 2021-02-23 21:21:02: resultado 0.
    17. Registrar BUY BTCBRL qtt 0.000115 a 262715 em 2021-02-23 21:24:15: resultado 0.
    18. Registrar BUY BTCBRL qtt 0.000114 a 263009 em 2021-02-23 21:24:57: resultado 0.
    19. Registrar SELL BTCBRL qtt 0.000188 a 270000 em 2021-02-23 22:00:27: resultado 0.
    20. Registrar SELL BTCBRL qtt 0.000114 a 279000 em 2021-02-23 23:03:03: resultado 0.
    21. Registrar SELL BTCBRL qtt 9e-05 a 280000 em 2021-02-23 23:07:31: resultado 0.
    22. Registrar BUY USDTBRL qtt 7.15 a 5.6 em 2021-02-25 19:09:43: resultado 0.
    23. Registrar BUY USDTBRL qtt 2.7 a 5.601 em 2021-02-25 19:10:13: resultado 0.
    24. Registrar BUY USDTBRL qtt 1.82 a 5.601 em 2021-02-25 19:10:27: resultado 0.
    25. Registrar BUY UNFIUSDT qtt 0.38 a 29.95 em 2021-02-25 19:10:37: resultado 0.
    26. Registrar BUY BTCBRL qtt 0.000167 a 248000 em 2021-02-28 13:01:10: resultado 0.
    27. Registrar RECEIVE BRL qtt 154.58 a 1 em 2021-03-01 11:19:43: resultado 0.
    28. Registrar BUY BTCBRL qtt 0.000321 a 273000 em 2021-03-01 14:58:00: resultado 0.
    29. Registrar BUY DOTBTC qtt 0.1 a 0.00070682 em 2021-03-01 15:07:07: resultado 0.
    30. Registrar BUY BTCBRL qtt 0.00016 a 274015 em 2021-03-01 15:10:16: resultado 0.
    31. Registrar BUY BTCBRL qtt 0.000174 a 277000 em 2021-03-01 22:15:31: resultado 0.
    32. Registrar BUY BTCBRL qtt 5.9e-05 a 276000 em 2021-03-02 03:01:28: resultado 0.
    33. Registrar RECEIVE EUR qtt 100 a 1 em 2021-03-06 19:07:38: resultado 0.
    34. Registrar BUY BTCEUR qtt 0.002399 a 40850.354 em 2021-03-06 19:10:46: resultado 0.
    35. Registrar RECEIVE EUR qtt 166.28 a 1 em 2021-03-06 19:14:31: resultado 0.
    36. Registrar BUY BTCEUR qtt 0.003988 a 40860.08 em 2021-03-06 19:14:31: resultado 0.
    37. Registrar SELL BTCBRL qtt 0.005162 a 279000 em 2021-03-06 19:30:25: resultado 0.
    38. Registrar SELL BTCBRL qtt 0.000114 a 279990 em 2021-03-06 19:33:32: resultado 0.
    39. Registrar SEND BRL qtt 1472.25 a 1 em 2021-03-07 13:43:09: resultado 39.29.
    40. Registrar SELL BTCBRL qtt 0.000405 a 291000 em 2021-03-07 20:52:30: resultado 0.
    41. Registrar BUY BTCBRL qtt 0.000343 a 292000 em 2021-03-07 21:34:35: resultado 0.
    42. Registrar SELL BTCBRL qtt 0.000343 a 292502 em 2021-03-07 22:06:57: resultado 0.
    43. Registrar BUY ADABTC qtt 10 a 2.17e-05 em 2021-03-08 17:28:35: resultado 0.
    44. Registrar BUY ADABTC qtt 5 a 2.165e-05 em 2021-03-08 17:33:51: resultado 0.
    45. Registrar BUY BNBUSDT qtt 0.00117532 a 235.96127012 em 2021-03-08 18:14:16: resultado 0.
    46. Registrar BUY BNBEUR qtt 0.00014381 a 199.38203184 em 2021-03-08 18:14:16: resultado 0.
    47. Registrar BUY ATOMBTC qtt 0.3 a 0.0003656 em 2021-03-08 18:17:40: resultado 0.
    48. Registrar SEND ADA qtt 14.985 a 5.897848329415206 em 2021-03-08 18:22:00: resultado 0.
    49. Registrar SEND ATOM qtt 0.3 a 99.34344792705451 em 2021-03-08 18:22:00: resultado 0.
    50. Registrar SELL BTCBRL qtt 0.00027 a 302000 em 2021-03-08 18:59:14: resultado 0.
    51. Registrar SELL BTCBRL qtt 6.9e-05 a 304300 em 2021-03-08 21:01:51: resultado 0.
    52. Registrar SELL BTCBRL qtt 0.000178 a 304300 em 2021-03-08 21:01:51: resultado 0.
    53. Registrar SELL BTCBRL qtt 0.00012 a 304300 em 2021-03-08 21:01:52: resultado 0.
    54. Registrar SELL BTCBRL qtt 3.9e-05 a 304300 em 2021-03-08 21:01:53: resultado 0.
    55. Registrar BUY BTCBRL qtt 0.000129 a 310500 em 2021-03-09 01:23:43: resultado 0.
    56. Registrar BUY BTCBRL qtt 0.000254 a 310000 em 2021-03-09 04:05:29: resultado 0.
    57. Registrar BUY BTCBRL qtt 0.000195 a 313816 em 2021-03-09 09:03:06: resultado 0.
    58. Registrar BUY BTCBRL qtt 0.000196 a 313583 em 2021-03-09 09:05:10: resultado 0.
    59. Registrar SEND BTC qtt 0.00020191 a 279301.9032704896 em 2021-03-09 15:11:51: resultado 0.
    60. Registrar BUY LINKBRL qtt 0.22637 a 180.3 em 2021-03-09 17:37:18: resultado 0.
    61. Registrar BUY DOTBRL qtt 0.17 a 220.32 em 2021-03-09 17:38:54: resultado 0.
    62. Registrar BUY BNBBRL qtt 0.00203473 a 1671.09832754 em 2021-03-09 18:14:10: resultado 0.
    63. Registrar SELL BTCUSDT qtt 0.000487 a 54700.01 em 2021-03-09 20:39:06: resultado 0.
    64. Registrar BUY BANDUSDT qtt 1.76 a 14.9558 em 2021-03-09 21:28:06: resultado 0.
    65. Registrar RECEIVE BRL qtt 1000 a 1 em 2021-03-09 21:36:45: resultado 0.
    66. Registrar BUY BTCBRL qtt 0.001546 a 323434 em 2021-03-09 21:42:44: resultado 0.
    67. Registrar BUY BTCBRL qtt 0.00153 a 322881 em 2021-03-09 21:47:03: resultado 0.
    68. Registrar BUY BTCBRL qtt 1.8e-05 a 322880 em 2021-03-09 21:47:03: resultado 0.
    69. Registrar RECEIVE BRL qtt 400 a 1 em 2021-03-10 10:44:16: resultado 0.
    70. Registrar BUY USDTBRL qtt 69.26 a 5.776 em 2021-03-10 10:50:04: resultado 0.
    71. Registrar BUY XEMUSDT qtt 111.83 a 0.6213 em 2021-03-10 10:51:34: resultado 0.
    72. Registrar SELL BTCUSDT qtt 0.000389 a 57600 em 2021-03-11 15:47:47: resultado 0.
    73. Registrar BUY ADAUSDT qtt 20 a 1.11618 em 2021-03-11 16:27:22: resultado 0.
    74. Registrar BUY BNBUSDT qtt 2.81e-06 a 291.44839857 em 2021-03-11 17:26:21: resultado 0.
    75. Registrar BUY BNBBRL qtt 6.466e-05 a 1631.70429941 em 2021-03-11 17:26:21: resultado 0.
    76. Registrar SELL BTCBRL qtt 0.003124 a 322000 em 2021-03-11 18:00:32: resultado 0.
    77. Registrar BUY BTCBRL qtt 0.003124 a 322000 em 2021-03-11 18:34:07: resultado 0.
    78. Registrar SELL BTCBRL qtt 0.003188 a 323000 em 2021-03-11 19:21:14: resultado 0.
    79. Registrar BUY BTCBRL qtt 0.003207 a 321000 em 2021-03-11 21:09:04: resultado 0.
    80. Registrar SELL XEMUSDT qtt 111.71 a 0.551 em 2021-03-11 22:22:28: resultado 0.
    81. Registrar BUY BTCUSDT qtt 0.001079 a 57054.16 em 2021-03-11 22:35:30: resultado 0.
    82. Registrar SELL BTCBRL qtt 0.004285 a 312926 em 2021-03-12 10:57:11: resultado 0.
    83. Registrar SELL XEMBNB qtt 0.00817 a 0.00133782 em 2021-03-12 11:10:27: resultado 0.
    84. Registrar SELL DOTBNB qtt 0.0099 a 0.1345202 em 2021-03-12 11:10:27: resultado 0.
    85. Registrar SELL UNFIUSDT qtt 0.37 a 32.97 em 2021-03-12 12:01:04: resultado 0.
    86. Registrar SELL DOTBRL qtt 0.26 a 200 em 2021-03-12 12:53:29: resultado 0.
    87. Registrar BUY AAVEUSDT qtt 0.03 a 394.1 em 2021-03-13 09:50:51: resultado 0.
    88. Registrar BUY USDTBRL qtt 18.41 a 5.593 em 2021-03-13 10:43:43: resultado 0.
    89. Registrar BUY UNFIUSDT qtt 0.56 a 33.3 em 2021-03-13 11:01:33: resultado 0.
    90. Registrar BUY CHZBRL qtt 12.5 a 4 em 2021-03-13 11:07:35: resultado 0.
    91. Registrar BUY BTCBRL qtt 0.00012 a 333000 em 2021-03-13 13:30:39: resultado 0.
    92. Registrar BUY BTCBRL qtt 0.00063 a 333000 em 2021-03-13 13:30:39: resultado 0.
    93. Registrar BUY USDTBRL qtt 77.13 a 5.588 em 2021-03-13 14:54:48: resultado 0.
    94. Registrar BUY USDTBRL qtt 46.2 a 5.588 em 2021-03-13 14:55:12: resultado 0.
    95. Registrar BUY BTCUSDT qtt 0.000842 a 60078.3 em 2021-03-13 15:13:51: resultado 0.
    96. Registrar BUY BTCBRL qtt 0.000885 a 338597 em 2021-03-13 16:10:51: resultado 0.
    97. Registrar BUY CHZUSDT qtt 29.9 a 0.68147 em 2021-03-13 16:28:08: resultado 0.
    98. Registrar BUY CHZUSDT qtt 18.9 a 0.63441 em 2021-03-13 17:02:08: resultado 0.
    99. Registrar BUY BTCUSDT qtt 0.000335 a 59550 em 2021-03-14 21:22:52: resultado 0.
    100. Registrar SELL BTCUSDT qtt 0.000335 a 56285.71 em 2021-03-15 06:23:57: resultado 0.
    101. Registrar SELL AAVEUSDT qtt 0.029 a 351.58 em 2021-03-15 22:03:39: resultado 0.
    102. Registrar SELL BANDUSDT qtt 1.75 a 13.427 em 2021-03-16 22:28:56: resultado 0.
    103. Registrar BUY ETHUSDT qtt 0.02065 a 1768 em 2021-03-17 00:26:32: resultado 0.
    104. Registrar BUY BNBUSDT qtt 0.071 a 255.2644 em 2021-03-17 00:30:53: resultado 0.
    105. Registrar SELL ADAUSDT qtt 19.9 a 1.42 em 2021-03-17 18:19:31: resultado 0.
    106. Registrar BUY LINKUSDT qtt 0.63 a 29.1 em 2021-03-18 16:54:04: resultado 0.
    107. Registrar SELL UNFIUSDT qtt 0.56 a 29 em 2021-03-18 21:20:48: resultado 0.
    108. Registrar BUY BTCUSDT qtt 0.000205 a 58752.07 em 2021-03-19 12:24:12: resultado 0.
    109. Registrar BUY BTCUSDT qtt 0.000216 a 58652.07 em 2021-03-19 12:25:36: resultado 0.
    110. Registrar SELL ETHUSDT qtt 0.01031 a 1838 em 2021-03-19 17:12:00: resultado 0.
    111. Registrar SELL USDTBRL qtt 37.26 a 5.558 em 2021-03-20 15:54:29: resultado 0.
    112. Registrar BUY USDTBRL qtt 11.21 a 5.556 em 2021-03-20 15:57:51: resultado 0.
    113. Registrar SELL USDTBRL qtt 12.76 a 5.558 em 2021-03-20 15:58:59: resultado 0.
    114. Registrar SEND BRL qtt 215 a 1 em 2021-03-20 16:01:48: resultado 3.38.
    115. Registrar SELL BTCUSDT qtt 0.000182 a 57299.68 em 2021-03-21 11:16:36: resultado 0.
    116. Registrar BUY LTCUSDT qtt 0.05324 a 195.9 em 2021-03-21 11:54:24: resultado 0.
    117. Registrar SELL BTCUSDT qtt 0.00018 a 57272.68 em 2021-03-21 12:04:09: resultado 0.
    118. Registrar BUY LTCUSDT qtt 0.05247 a 196.5 em 2021-03-21 12:13:37: resultado 0.
    119. Registrar SELL ETHBRL qtt 0.01 a 10056.41 em 2021-03-21 16:52:13: resultado 0.
    120. Registrar SELL ETHBRL qtt 0.00031 a 10056.41 em 2021-03-21 16:52:14: resultado 0.
    121. Registrar BUY BNBUSDT qtt 1.51e-06 a 266.89403973 em 2021-03-21 18:14:55: resultado 0.
    122. Registrar SELL UNFIBNB qtt 0.00906 a 0.10578035 em 2021-03-21 18:14:55: resultado 0.
    123. Registrar SELL AAVEBNB qtt 0.00097 a 1.3828969 em 2021-03-21 18:14:55: resultado 0.
    124. Registrar SELL BANDBNB qtt 0.00824 a 0.05316019 em 2021-03-21 18:14:55: resultado 0.
    125. Registrar SELL ADABNB qtt 0.08 a 0.004488 em 2021-03-21 18:14:55: resultado 0.
    126. Registrar DROP ALICE qtt 0.00265135 a 0 em 2021-03-21 18:14:55: resultado 0.
    127. Registrar SELL ALICEBNB qtt 0.00040332 a 0.05313398 em 2021-03-21 18:14:55: resultado 0.
    128. Registrar SELL BNBBRL qtt 0.04047 a 1516 em 2021-03-22 11:28:05: resultado 0.
    129. Registrar SELL BTCBRL qtt 0.002155 a 310000 em 2021-03-22 16:59:44: resultado 0.
    130. Registrar SELL ALICEBNB qtt 7.988e-05 a 0.0470706 em 2021-03-22 23:34:48: resultado 0.
    131. Registrar SELL ETHBNB qtt 9.35e-06 a 6.5604278 em 2021-03-22 23:34:48: resultado 0.
    132. Registrar SELL BTCBRL qtt 0.000162 a 308300 em 2021-03-23 10:50:14: resultado 0.
    133. Registrar RECEIVE EUR qtt 20 a 1 em 2021-03-27 11:55:22: resultado 0.
    134. Registrar BUY BTCEUR qtt 0.000421 a 46555.819 em 2021-03-27 11:55:22: resultado 0.
    135. Registrar SELL BTCBRL qtt 0.00032 a 318000 em 2021-03-27 12:18:38: resultado 0.
    136. Registrar SEND BRL qtt 985.12 a 1 em 2021-03-27 12:21:21: resultado -96.26.
    137. Registrar SELL CHZUSDT qtt 61.2 a 0.528 em 2021-03-29 22:14:15: resultado 0.
    138. Registrar SELL CHZBNB qtt 0.0512 a 0.0019205 em 2021-03-29 22:15:38: resultado 0.
    139. Registrar BUY BNBUSDT qtt 4.69e-06 a 274.28571428 em 2021-03-29 22:15:38: resultado 0.
    140. Registrar SELL ALICEBNB qtt 0.00080158 a 0.05793557 em 2021-03-29 22:15:38: resultado 0.
    141. Registrar SELL USDTBRL qtt 32.28 a 5.783 em 2021-03-29 22:37:15: resultado 0.
    142. Registrar SEND BRL qtt 186.68 a 1 em 2021-03-29 23:38:23: resultado -17.91.
    143. Registrar SELL LTCUSDT qtt 0.06554 a 231.48 em 2021-04-06 08:42:33: resultado 0.
    144. Registrar SELL BTCBRL qtt 4.9e-05 a 340300 em 2021-04-10 01:16:30: resultado 0.
    145. Registrar SELL BTCBRL qtt 0.00011 a 340300 em 2021-04-10 01:16:31: resultado 0.
    146. Registrar SELL LTCUSDT qtt 0.04017 a 253.55 em 2021-04-10 20:52:52: resultado 0.
    147. Registrar SELL LINKBRL qtt 0.6174 a 202 em 2021-04-13 13:53:55: resultado 0.
    148. Registrar SELL LINKBRL qtt 0.11398 a 211 em 2021-04-13 21:55:12: resultado 0.
    149. Registrar SELL LINKBRL qtt 0.12499 a 211 em 2021-04-13 21:55:21: resultado 0.
    150. Registrar DROP TLM qtt 0.33723384 a 0 em 2021-04-15 10:41:27: resultado 0.
    151. Registrar SELL TLMBNB qtt 0.16384729 a 0.00097877 em 2021-04-15 10:41:27: resultado 0.
    152. Registrar SELL ALICEBNB qtt 0.00136657 a 0.02336506 em 2021-04-15 10:41:27: resultado 0.
    153. Registrar BUY BTCBRL qtt 0.000428 a 353000 em 2021-04-16 01:37:53: resultado 0.
    154. Registrar BUY DOTUSDT qtt 0.3 a 41.65 em 2021-04-16 02:01:33: resultado 0.
    155. Registrar BUY LINKUSDT qtt 0.33 a 38 em 2021-04-17 23:51:33: resultado 0.
    156. Registrar BUY LINKBRL qtt 0.20738 a 196 em 2021-04-22 18:03:26: resultado 0.
    157. Registrar BUY DOTBRL qtt 0.21 a 171 em 2021-04-22 22:49:15: resultado 0.
    158. Registrar BUY BNBBRL qtt 0.00050986 a 3156.73751618 em 2021-04-27 21:42:26: resultado 0.
    159. Registrar SELL TLMBNB qtt 0.09125366 a 0.00057762 em 2021-04-27 21:42:26: resultado 0.
    160. Registrar BUY BNBUSDT qtt 0.0005588 a 574.98693629 em 2021-04-27 21:42:26: resultado 0.
    161. Registrar SELL BTCBRL qtt 0.000294 a 310813 em 2021-04-30 12:54:53: resultado 0.
    162. Registrar BUY BTCBRL qtt 0.000151 a 303000 em 2021-05-03 21:57:06: resultado 0.
    163. Registrar BUY BTCBRL qtt 4e-06 a 295343 em 2021-05-04 20:48:42: resultado 0.
    164. Registrar BUY BTCBRL qtt 0.00015 a 295343 em 2021-05-04 20:48:42: resultado 0.
    165. Registrar SELL LINKUSDT qtt 0.209 a 51 em 2021-05-05 04:20:26: resultado 0.
    166. Registrar SELL TLMBNB qtt 0.08213289 a 0.00075316 em 2021-05-11 17:58:02: resultado 0.
    167. Registrar BUY BNBBRL qtt 4.058e-05 a 3528.83193691 em 2021-05-11 17:58:02: resultado 0.
    168. Registrar SELL BTCBRL qtt 0.000175 a 270428 em 2021-05-12 21:51:09: resultado 0.
    169. Registrar SELL BTCBRL qtt 5.5e-05 a 270434 em 2021-05-12 21:51:09: resultado 0.
    170. Registrar SELL BTCBRL qtt 0.000369 a 269624 em 2021-05-12 21:51:48: resultado 0.
    171. Registrar BUY USDTBRL qtt 0.03 a 5.399 em 2021-05-12 21:53:07: resultado 0.
    172. Registrar BUY USDTBRL qtt 9.26 a 5.399 em 2021-05-12 21:53:09: resultado 0.
    173. Registrar BUY USDTBRL qtt 5.68 a 5.399 em 2021-05-12 21:53:18: resultado 0.
    174. Registrar BUY BTCBRL qtt 7.8e-05 a 255500 em 2021-05-15 14:01:04: resultado 0.
    175. Registrar BUY BTCBRL qtt 8e-05 a 250000 em 2021-05-15 20:41:38: resultado 0.
    176. Registrar BUY BTCBRL qtt 8.3e-05 a 240290 em 2021-05-16 22:14:36: resultado 0.
    177. Registrar BUY BTCUSDT qtt 0.000301 a 42555.13 em 2021-05-17 01:03:41: resultado 0.
    178. Registrar BUY BTCBRL qtt 4.6e-05 a 225543 em 2021-05-18 20:09:11: resultado 0.
    179. Registrar BUY BTCBRL qtt 5e-05 a 209018 em 2021-05-19 01:41:34: resultado 0.
    180. Registrar BUY BTCUSDT qtt 0.000357 a 35800.13 em 2021-05-19 09:49:04: resultado 0.
    181. Registrar RECEIVE EUR qtt 200 a 1 em 2021-06-05 21:55:49: resultado 0.
    182. Registrar BUY BTCEUR qtt 0.006776 a 28925.619 em 2021-06-05 21:55:49: resultado 0.
    183. Registrar RECEIVE EUR qtt 200 a 1 em 2021-06-06 14:53:38: resultado 0.
    184. Registrar BUY BTCEUR qtt 0.006579 a 29791.761 em 2021-06-06 14:53:38: resultado 0.
    185. Registrar RECEIVE EUR qtt 200 a 1 em 2021-06-06 15:30:25: resultado 0.
    186. Registrar BUY BTCEUR qtt 0.006561 a 29873.495 em 2021-06-06 15:30:25: resultado 0.
    187. Registrar RECEIVE EUR qtt 200 a 1 em 2021-06-06 15:32:50: resultado 0.
    188. Registrar BUY BTCEUR qtt 0.006569 a 29837.114 em 2021-06-06 15:32:50: resultado 0.
    189. Registrar SELL BTCBRL qtt 0.012643 a 159741 em 2021-06-08 15:16:02: resultado 0.
    190. Registrar SELL BTCBRL qtt 0.006258 a 159791 em 2021-06-08 15:16:02: resultado 0.
    191. Registrar SELL BTCBRL qtt 2e-05 a 159800 em 2021-06-08 15:16:02: resultado 0.
    192. Registrar SELL BTCBRL qtt 0.000788 a 159780 em 2021-06-08 15:16:02: resultado 0.
    193. Registrar SELL BTCUSDT qtt 0.006776 a 37100 em 2021-06-09 22:36:09: resultado 0.
    194. Registrar SELL BTCBRL qtt 0.000507 a 194000 em 2021-06-10 10:03:17: resultado 0.
    195. Registrar SELL BTCUSDT qtt 0.000268 a 39863.18 em 2021-06-14 20:06:27: resultado 0.
    196. Registrar SEND BRL qtt 2000 a 1 em 2021-06-15 16:40:37: resultado -309.19.
    197. Registrar BUY BTCUSDT qtt 0.001243 a 36200 em 2021-06-18 18:00:00: resultado 0.
    198. Registrar SELL BTCUSDT qtt 0.001096 a 35207.95 em 2021-06-18 18:55:55: resultado 0.
    199. Registrar BUY BTCUSDT qtt 0.001261 a 35103.26 em 2021-06-19 03:28:56: resultado 0.
    200. Registrar BUY BTCBRL qtt 0.001737 a 179037 em 2021-06-20 10:05:07: resultado 0.
    201. Registrar BUY BTCUSDT qtt 0.000956 a 34563.18 em 2021-06-20 10:05:14: resultado 0.
    202. Registrar BUY BTCUSDT qtt 0.003908 a 34169.01 em 2021-06-20 10:11:28: resultado 0.
    203. Registrar SELL BTCUSDT qtt 0.000366 a 30210 em 2021-06-22 12:14:58: resultado 0.
    204. Registrar SELL BTCUSDT qtt 0.00589 a 29862.13 em 2021-06-22 12:25:37: resultado 0.
    205. Registrar BUY BTCUSDT qtt 0.003518 a 32079.52 em 2021-06-23 00:09:24: resultado 0.
    206. Registrar BUY BTCBRL qtt 0.00582 a 160300 em 2021-06-25 16:22:08: resultado 0.
    207. Registrar BUY BTCUSDT qtt 0.002733 a 31500 em 2021-06-25 18:03:36: resultado 0.
    208. Registrar BUY BNBBTC qtt 0.06 a 0.00831 em 2021-06-27 10:25:00: resultado 0.
    209. Registrar SELL BTCUSDT qtt 0.000342 a 34293.18 em 2021-06-27 17:15:19: resultado 0.
    210. Registrar SELL BNBBTC qtt 0.03 a 0.008626 em 2021-06-29 04:55:22: resultado 0.
    211. Registrar BUY BTCUSDT qtt 0.000346 a 33162.02 em 2021-07-01 03:45:24: resultado 0.
    212. Registrar BUY BTCUSDT qtt 0.000324 a 32562.02 em 2021-07-08 01:41:18: resultado 0.
    213. Registrar SELL BTCUSDT qtt 0.000345 a 32000 em 2021-07-13 21:24:21: resultado 0.
    214. Registrar SELL BTCUSDT qtt 0.009446 a 31900.56 em 2021-07-15 08:08:04: resultado 0.
    215. Registrar SELL BTCUSDT qtt 0.001567 a 31900.56 em 2021-07-15 08:08:04: resultado 0.
    216. Registrar SELL BTCUSDT qtt 0.002753 a 31000 em 2021-07-19 18:16:28: resultado 0.
    217. Registrar SELL USDTBRL qtt 40 a 5.209 em 2021-07-31 13:48:30: resultado 0.
    218. Registrar SELL USDTBRL qtt 58.07 a 5.209 em 2021-07-31 13:48:33: resultado 0.
    219. Registrar SELL USDTBRL qtt 2 a 5.209 em 2021-07-31 13:48:33: resultado 0.
    220. Registrar SELL USDTBRL qtt 52.06 a 5.209 em 2021-07-31 13:48:36: resultado 0.
    221. Registrar SEND BRL qtt 784.94 a 1 em 2021-07-31 16:49:58: resultado -92.53.
    222. Registrar SELL USDTBRL qtt 11.9 a 5.213 em 2021-08-01 15:05:36: resultado 0.
    223. Registrar SEND BRL qtt 69.5 a 1 em 2021-08-01 18:06:21: resultado -8.19.
    224. Registrar SELL USDTBRL qtt 40.69 a 5.213 em 2021-08-02 11:33:25: resultado 0.
    225. Registrar SEND BRL qtt 210 a 1 em 2021-08-02 14:34:22: resultado -24.59.
    226. Registrar BUY BTCUSDT qtt 0.00303 a 48164.37 em 2021-08-29 03:39:53: resultado 0.
    227. Registrar BUY BTCUSDT qtt 0.00127 a 46764.37 em 2021-08-31 00:27:46: resultado 0.
    228. Voltar a RegistrosCripto: cada linha da tabela da UI é a operação correspondente.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    esperado_ui = []
    restaurar = crud.preparar_sequencia_especifica(harness, ['BRL', 'USDT', 'EUR', 'BTC', 'ETH', 'AAVE', 'ADA', 'ATOM', 'BAND', 'BNB', 'CHZ', 'DOT', 'LINK', 'LTC', 'UNFI', 'XEM', 'ALICE', 'TLM'])
    # <ACTION> Registrar RECEIVE BRL qtt 50.55 a 1, taxa 0 BRL, em 2021-02-07 16:14:16 (linha 3 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1, volume 50.55; BRL estoque 50.55, custo 50.55, preço médio 1 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-07 16:14:16', 'BRL', 'RECEIVE',
        '1', '50.55', '0',
        'BRL', '1', 'Depósito')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(50.55, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(50.55, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(50.55, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 3 da planilha registrada e conferida: RECEIVE BRL.')
    # <ACTION> Registrar RECEIVE BRL qtt 49.45 a 1, taxa 0 BRL, em 2021-02-07 16:35:09 (linha 4 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1, volume 49.45; BRL estoque 100, custo 100, preço médio 1 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-07 16:35:09', 'BRL', 'RECEIVE',
        '1', '49.45', '0',
        'BRL', '1', 'Depósito')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(49.45, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(100.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(100.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 4 da planilha registrada e conferida: RECEIVE BRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000477 a 209292, taxa 0 BTC, em 2021-02-07 16:47:58 (linha 5 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 209292, volume 99.832284; BRL estoque 0.16771599, custo 0.16771599000000492, preço médio 1.0000000000000293, BTC estoque 0.000477, custo 99.83228401, preço médio 209292.00002096436 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-07 16:47:58', 'BTCBRL', 'BUY',
        '209292', '0.000477', '0',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(209292.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(99.832284, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.16771599, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.16771599000000492, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0000000000000293, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.000477, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(99.83228401, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(209292.00002096436, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 5 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.0002 a 300000, taxa 0 BRL, em 2021-02-19 15:51:36 (linha 6 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 300000, volume -60; BRL estoque 60.16771599, custo 42.02611599419287, preço médio 0.6984828209396831, BTC estoque 0.000277, custo 57.97388400580713, preço médio 209292.00002096436 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-19 15:51:36', 'BTCBRL', 'SELL',
        '300000', '0.0002', '0',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(300000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(60.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(60.16771599, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(42.02611599419287, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6984828209396831, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.000277, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(57.97388400580713, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(209292.00002096436, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 6 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 9.8e-05 a 306573, taxa 0 BTC, em 2021-02-22 01:00:20 (linha 7 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 306573, volume 30.044154; BRL estoque 30.12356199, custo 21.04079055552661, preço médio 0.698482820939683, BTC estoque 0.000375, custo 78.95920944447339, preço médio 210557.89185192902 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-22 01:00:20', 'BTCBRL', 'BUY',
        '306573', '9.8e-05', '0',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(306573.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(30.044154, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(30.12356199, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(21.04079055552661, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.698482820939683, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.000375, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(78.95920944447339, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(210557.89185192902, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 7 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000102 a 295000, taxa 0 BTC, em 2021-02-22 09:20:54 (linha 8 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 295000, volume 30.09; BRL estoque 0.03356198, custo 0.023442466466722323, preço médio 0.6984828209397158, BTC estoque 0.000477, custo 99.97655753353328, preço médio 209594.46023801528 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-22 09:20:54', 'BTCBRL', 'BUY',
        '295000', '0.000102', '0',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(295000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(30.09, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.03356198, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.023442466466722323, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6984828209397158, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.000477, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(99.97655753353328, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(209594.46023801528, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 8 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.000334 a 302000, taxa 0 BRL, em 2021-02-22 12:02:39 (linha 9 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 302000, volume -100.868; BRL estoque 100.90156198, custo 70.02799218596381, preço médio 0.6940228754817915, BTC estoque 0.000143, custo 29.97200781403619, preço médio 209594.4602380153 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-22 12:02:39', 'BTCBRL', 'SELL',
        '302000', '0.000334', '0',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(302000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(100.868, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(100.90156198, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(70.02799218596381, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6940228754817915, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.000143, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(29.97200781403619, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(209594.4602380153, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 9 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.000143 a 300000, taxa 0 BRL, em 2021-02-22 17:02:57 (linha 10 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 300000, volume -42.9; BRL estoque 143.80156198, custo 100, preço médio 0.6954027384897812, BTC estoque 0, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-22 17:02:57', 'BTCBRL', 'SELL',
        '300000', '0.000143', '0',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(300000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(42.9, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(143.80156198, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(100.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6954027384897812, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 10 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000476 a 302099, taxa 4.8e-07 BTC, em 2021-02-22 18:08:28 (linha 11 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 302099, volume 143.799124; BRL estoque 0.00243797, custo 0.0016953710143496892, preço médio 0.6954027384872207, BTC estoque 0.00047552, custo 99.99830462898565, preço médio 210292.53160537023 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-22 18:08:28', 'BTCBRL', 'BUY',
        '302099', '0.000476', '4.8e-07',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(302099.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(143.799124, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.00243797, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.0016953710143496892, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6954027384872207, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00047552, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(99.99830462898565, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(210292.53160537023, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 11 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar SELL BTCEUR qtt 0.000475 a 44722.35, taxa 0.02124312 EUR, em 2021-02-22 18:08:52 (linha 12 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 296688.06, volume -140.9268285; EUR estoque 21.22187313, custo 99.88895251255086, preço médio 4.706886706025222, BTC estoque 5.2e-07, custo 0.10935211643479192, preço médio 210292.5316053691 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-22 18:08:52', 'BTCEUR', 'SELL',
        '44722.35', '0.000475', '0.02124312',
        'EUR', '6.634', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(296688.06, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(140.9268285, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(21.22187313, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(99.88895251255086, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(4.706886706025222, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(5.2e-07, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(0.10935211643479192, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(210292.5316053691, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 12 da planilha registrada e conferida: SELL BTCEUR.')
    # <ACTION> Registrar BUY BTCEUR qtt 0.000276 a 39200, taxa 0 BTC, em 2021-02-23 11:38:27 (linha 13 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 259072.8, volume 71.5040928; EUR estoque 10.40267313, custo 48.96420386272279, preço médio 4.706886706025222, BTC estoque 0.00027652, custo 51.03410076626286, preço médio 184558.4433902172 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-23 11:38:27', 'BTCEUR', 'BUY',
        '39200', '0.000276', '0',
        'BTC', '6.609', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(259072.8, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(71.5040928, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(10.40267313, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(48.96420386272279, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(4.706886706025222, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00027652, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(51.03410076626286, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(184558.4433902172, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 13 da planilha registrada e conferida: BUY BTCEUR.')
    # <ACTION> Registrar BUY BTCEUR qtt 0.000273 a 38000, taxa 0 BTC, em 2021-02-23 11:51:57 (linha 14 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 251142, volume 68.561766; EUR estoque 0.02867312, custo 0.13496112734826937, preço médio 4.706886706025343, BTC estoque 0.00054952, custo 99.86334350163739, preço médio 181728.3147140002 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-23 11:51:57', 'BTCEUR', 'BUY',
        '38000', '0.000273', '0',
        'BTC', '6.609', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(251142.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(68.561766, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(0.02867312, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(0.13496112734826937, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(4.706886706025343, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00054952, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(99.86334350163739, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(181728.3147140002, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 14 da planilha registrada e conferida: BUY BTCEUR.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.000549 a 260696, taxa 0.1431221 BRL, em 2021-02-23 16:24:27 (linha 15 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 260696, volume -143.122104; BRL estoque 142.98141987, custo 99.7723574321476, preço médio 0.6977994589986695, BTC estoque 5.1e-07, custo 0.09268144050413696, preço médio 181728.31471399404 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-23 16:24:27', 'BTCBRL', 'SELL',
        '260696', '0.000549', '0.1431221',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(260696.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(143.122104, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(142.98141987, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(99.7723574321476, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6977994589986695, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(5.1e-07, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(0.09268144050413696, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(181728.31471399404, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 15 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000189 a 265000, taxa 0 BTC, em 2021-02-23 18:11:53 (linha 16 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 265000, volume 50.085; BRL estoque 92.89641987, custo 64.82307152819925, preço médio 0.6977994589986695, BTC estoque 0.00018951, custo 35.041967344452495, preço médio 184908.27578730672 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-23 18:11:53', 'BTCBRL', 'BUY',
        '265000', '0.000189', '0',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(265000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(50.085, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(92.89641987, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(64.82307152819925, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6977994589986695, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00018951, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(35.041967344452495, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(184908.27578730672, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 16 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.000189 a 270000, taxa 0 BRL, em 2021-02-23 18:24:04 (linha 17 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 270000, volume -51.03; BRL estoque 143.92641987, custo 99.77258473475808, preço médio 0.6932193882462762, BTC estoque 5e-07, custo 0.09245413789365386, preço médio 184908.27578730774 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-23 18:24:04', 'BTCBRL', 'SELL',
        '270000', '0.000189', '0',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(270000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(51.03, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(143.92641987, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(99.77258473475808, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6932193882462762, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(5e-07, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(0.09245413789365386, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(184908.27578730774, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 17 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000163 a 265074, taxa 0 BTC, em 2021-02-23 21:21:02 (linha 18 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 265074, volume 43.207062; BRL estoque 100.71935787, custo 69.82061164719917, preço médio 0.6932193882462763, BTC estoque 0.0001635, custo 30.044427225452573, preço médio 183757.96468166713 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-23 21:21:02', 'BTCBRL', 'BUY',
        '265074', '0.000163', '0',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(265074.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(43.207062, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(100.71935787, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(69.82061164719917, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6932193882462763, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.0001635, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(30.044427225452573, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(183757.96468166713, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 18 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000115 a 262715, taxa 1.2e-07 BTC, em 2021-02-23 21:24:15 (linha 19 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 262715, volume 30.212225; BRL estoque 70.50713287, custo 48.87691151514032, preço médio 0.6932193882462763, BTC estoque 0.00027838, custo 50.98812735751142, preço médio 183160.1672444551 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-23 21:24:15', 'BTCBRL', 'BUY',
        '262715', '0.000115', '1.2e-07',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(262715.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(30.212225, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(70.50713287, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(48.87691151514032, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6932193882462763, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00027838, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(50.98812735751142, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(183160.1672444551, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 19 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000114 a 263009, taxa 1.1e-07 BTC, em 2021-02-23 21:24:57 (linha 20 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 263009, volume 29.983026000000002; BRL estoque 40.52410687, custo 28.092096573648117, preço médio 0.6932193882462763, BTC estoque 0.00039227, custo 71.77294229900362, preço médio 182968.21653198975 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-23 21:24:57', 'BTCBRL', 'BUY',
        '263009', '0.000114', '1.1e-07',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(263009.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(29.983026000000002, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(40.52410687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(28.092096573648117, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6932193882462763, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00039227, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(71.77294229900362, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(182968.21653198975, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 20 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.000188 a 270000, taxa 0 BRL, em 2021-02-23 22:00:27 (linha 21 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 270000, volume -50.76; BRL estoque 91.28410687, custo 62.490121281662184, preço médio 0.6845673734931311, BTC estoque 0.00020427, custo 37.37491759098955, preço médio 182968.21653198975 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-23 22:00:27', 'BTCBRL', 'SELL',
        '270000', '0.000188', '0',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(270000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(50.76, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(91.28410687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(62.490121281662184, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6845673734931311, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00020427, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(37.37491759098955, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(182968.21653198975, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 21 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.000114 a 279000, taxa 0 BRL, em 2021-02-23 23:03:03 (linha 22 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 279000, volume -31.806; BRL estoque 123.09010687, custo 83.34849796630901, preço médio 0.6771340125192712, BTC estoque 9.027e-05, custo 16.516540906342716, preço médio 182968.21653198975 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-23 23:03:03', 'BTCBRL', 'SELL',
        '279000', '0.000114', '0',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(279000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(31.806, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(123.09010687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(83.34849796630901, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6771340125192712, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(9.027e-05, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(16.516540906342716, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(182968.21653198975, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 22 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 9e-05 a 280000, taxa 0 BRL, em 2021-02-23 23:07:31 (linha 23 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 280000, volume -25.200000000000003; BRL estoque 148.29010687, custo 99.81746713635341, preço médio 0.6731229024189685, BTC estoque 2.6e-07, custo 0.047571736298316125, preço médio 182968.2165319851 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-23 23:07:31', 'BTCBRL', 'SELL',
        '280000', '9e-05', '0',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(280000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(25.200000000000003, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(148.29010687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(99.81746713635341, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6731229024189685, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(2.6e-07, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(0.047571736298316125, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(182968.2165319851, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 23 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar BUY USDTBRL qtt 7.15 a 5.6, taxa 0.00715 USDT, em 2021-02-25 19:09:43 (linha 24 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.6, volume 40.04; BRL estoque 108.25010687, custo 72.86562612349792, preço médio 0.6731229024189684, USDT estoque 7.14285, custo 26.951841012855493, preço médio 3.773261515061284 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-25 19:09:43', 'USDTBRL', 'BUY',
        '5.6', '7.15', '0.00715',
        'USDT', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.6, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(40.04, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(108.25010687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(72.86562612349792, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6731229024189684, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(7.14285, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(26.951841012855493, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(3.773261515061284, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 24 da planilha registrada e conferida: BUY USDTBRL.')
    # <ACTION> Registrar BUY USDTBRL qtt 2.7 a 5.601, taxa 0.0027 USDT, em 2021-02-25 19:10:13 (linha 25 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.6, volume 15.12; BRL estoque 93.12740687, custo 62.686190407086585, preço médio 0.6731229024189684, USDT estoque 9.84015, custo 37.13127672926682, preço médio 3.7734462106031743 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-25 19:10:13', 'USDTBRL', 'BUY',
        '5.601', '2.7', '0.0027',
        'USDT', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.6, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(15.12, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(93.12740687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(62.686190407086585, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6731229024189684, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(9.84015, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(37.13127672926682, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(3.7734462106031743, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 25 da planilha registrada e conferida: BUY USDTBRL.')
    # <ACTION> Registrar BUY USDTBRL qtt 1.82 a 5.601, taxa 0.00182 USDT, em 2021-02-25 19:10:27 (linha 26 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.6, volume 10.192; BRL estoque 82.93358687, custo 55.82449670195005, preço médio 0.6731229024189684, USDT estoque 11.65833, custo 43.992970434403354, preço médio 3.7735224885899914 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-25 19:10:27', 'USDTBRL', 'BUY',
        '5.601', '1.82', '0.00182',
        'USDT', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.6, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(10.192, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(82.93358687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(55.82449670195005, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6731229024189684, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(11.65833, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(43.992970434403354, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(3.7735224885899914, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 26 da planilha registrada e conferida: BUY USDTBRL.')
    # <ACTION> Registrar BUY UNFIUSDT qtt 0.38 a 29.95, taxa 0.00038 UNFI, em 2021-02-25 19:10:37 (linha 27 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 166.22, volume 63.1636; USDT estoque 0.27732999, custo 1.046510954025436, preço médio 3.773522488589986, UNFI estoque 0.37962, custo 42.94645948037792, preço médio 113.1301287613348 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-25 19:10:37', 'UNFIUSDT', 'BUY',
        '29.95', '0.38', '0.00038',
        'UNFI', '5.55', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(166.22, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(63.1636, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.27732999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(1.046510954025436, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(3.773522488589986, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('UNFI', 0.0) == pytest.approx(0.37962, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨UNFI'] == pytest.approx(42.94645948037792, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨UNFI'] == pytest.approx(113.1301287613348, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 27 da planilha registrada e conferida: BUY UNFIUSDT.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000167 a 248000, taxa 0 BTC, em 2021-02-28 13:01:10 (linha 28 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 248000, volume 41.416; BRL estoque 41.51758687, custo 27.946438575366056, preço médio 0.6731229024189684, BTC estoque 0.00016726, custo 27.925629862882314, preço médio 166959.40370012145 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-28 13:01:10', 'BTCBRL', 'BUY',
        '248000', '0.000167', '0',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(248000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(41.416, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(41.51758687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(27.946438575366056, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.6731229024189684, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00016726, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(27.925629862882314, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(166959.40370012145, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 28 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar RECEIVE BRL qtt 154.58 a 1, taxa 0 BRL, em 2021-03-01 11:19:43 (linha 29 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1, volume 154.58; BRL estoque 196.09758687, custo 182.52643857536606, preço médio 0.9307939046510005 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-01 11:19:43', 'BRL', 'RECEIVE',
        '1', '154.58', '0',
        'BRL', '1', 'Depósito')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(154.58, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(196.09758687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(182.52643857536606, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9307939046510005, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 29 da planilha registrada e conferida: RECEIVE BRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000321 a 273000, taxa 0 BTC, em 2021-03-01 14:58:00 (linha 30 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 273000, volume 87.633; BRL estoque 108.46458687, custo 100.95817632908495, preço médio 0.9307939046510005, BTC estoque 0.00048826, custo 109.49389210916343, preço médio 224253.25054103023 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-01 14:58:00', 'BTCBRL', 'BUY',
        '273000', '0.000321', '0',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(273000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(87.633, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(108.46458687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(100.95817632908495, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9307939046510005, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00048826, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(109.49389210916343, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(224253.25054103023, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 30 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY DOTBTC qtt 0.1 a 0.00070682, taxa 0.0001 DOT, em 2021-03-01 15:07:07 (linha 31 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 193.66, volume 19.366; BTC estoque 0.00041757, custo 93.64142982841798, preço médio 224253.25054103023, DOT estoque 0.0999, custo 15.852462280745439, preço médio 158.68330611356794 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-01 15:07:07', 'DOTBTC', 'BUY',
        '0.00070682', '0.1', '0.0001',
        'DOT', '274000', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(193.66, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(19.366, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00041757, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(93.64142982841798, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(224253.25054103023, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('DOT', 0.0) == pytest.approx(0.0999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨DOT'] == pytest.approx(15.852462280745439, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨DOT'] == pytest.approx(158.68330611356794, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 31 da planilha registrada e conferida: BUY DOTBTC.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.00016 a 274015, taxa 0 BTC, em 2021-03-01 15:10:16 (linha 32 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 274015, volume 43.842400000000005; BRL estoque 64.62218687, custo 60.149937643813914, preço médio 0.9307939046510005, BTC estoque 0.00057757, custo 134.449668513689, preço médio 232785.0624403778 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-01 15:10:16', 'BTCBRL', 'BUY',
        '274015', '0.00016', '0',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(274015.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(43.842400000000005, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(64.62218687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(60.149937643813914, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9307939046510005, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00057757, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(134.449668513689, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(232785.0624403778, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 32 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000174 a 277000, taxa 0 BTC, em 2021-03-01 22:15:31 (linha 33 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 277000, volume 48.198; BRL estoque 16.42418687, custo 15.287533027444994, preço médio 0.9307939046510004, BTC estoque 0.00075157, custo 179.3120731300579, preço médio 238583.32973649548 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-01 22:15:31', 'BTCBRL', 'BUY',
        '277000', '0.000174', '0',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(277000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(48.198, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(16.42418687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(15.287533027444994, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9307939046510004, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00075157, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(179.3120731300579, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(238583.32973649548, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 33 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 5.9e-05 a 276000, taxa 0 BTC, em 2021-03-02 03:01:28 (linha 34 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 276000, volume 16.284; BRL estoque 0.14018687, custo 0.130485084108102, preço médio 0.9307939046509991, BTC estoque 0.00081057, custo 194.4691210733948, preço médio 239916.5045256977 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-02 03:01:28', 'BTCBRL', 'BUY',
        '276000', '5.9e-05', '0',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(276000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(16.284, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.14018687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.130485084108102, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9307939046509991, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00081057, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(194.4691210733948, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(239916.5045256977, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 34 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar RECEIVE EUR qtt 100 a 1, taxa 0 EUR, em 2021-03-06 19:07:38 (linha 35 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 6.65, volume 665; EUR estoque 100.02867312, custo 665.1349611273482, preço médio 6.649443008500324 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-06 19:07:38', 'EUR', 'RECEIVE',
        '1', '100', '0',
        'EUR', '6.65', 'Depósito pelo BPOC')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(6.65, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(665.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(100.02867312, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(665.1349611273482, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(6.649443008500324, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 35 da planilha registrada e conferida: RECEIVE EUR.')
    # <ACTION> Registrar BUY BTCEUR qtt 0.002399 a 40850.354, taxa 0.4 EUR, em 2021-03-06 19:10:46 (linha 36 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 273697.37, volume 656.59999063; EUR estoque 1.62867387, custo 10.82977407799865, preço médio 6.649443008500314, BTC estoque 0.00320957, custo 848.7743081227444, preço médio 264451.097225717 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-06 19:10:46', 'BTCEUR', 'BUY',
        '40850.354', '0.002399', '0.4',
        'EUR', '6.7', 'Compra com cartão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(273697.37, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(656.59999063, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(1.62867387, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(10.82977407799865, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(6.649443008500314, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00320957, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(848.7743081227444, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(264451.097225717, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 36 da planilha registrada e conferida: BUY BTCEUR.')
    # <ACTION> Registrar RECEIVE EUR qtt 166.28 a 1, taxa 0 EUR, em 2021-03-06 19:14:31 (linha 37 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 6.65, volume 1105.7620000000002; EUR estoque 167.90867387, custo 1116.5917740779987, preço médio 6.649994597316026 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-06 19:14:31', 'EUR', 'RECEIVE',
        '1', '166.28', '0',
        'EUR', '6.65', 'Depósito pelo BPOC')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(6.65, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1105.7620000000002, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(167.90867387, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(1116.5917740779987, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(6.649994597316026, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 37 da planilha registrada e conferida: RECEIVE EUR.')
    # <ACTION> Registrar BUY BTCEUR qtt 0.003988 a 40860.08, taxa 3.33 EUR, em 2021-03-06 19:14:31 (linha 38 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 273762.53, volume 1091.7649696400001; EUR estoque 1.62867482, custo 10.830678753784468, preço médio 6.649994597315914, BTC estoque 0.00719757, custo 1954.5354034469588, preço médio 271554.9002575812 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-06 19:14:31', 'BTCEUR', 'BUY',
        '40860.08', '0.003988', '3.33',
        'EUR', '6.7', 'Compra com cartão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(273762.53, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1091.7649696400001, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(1.62867482, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(10.830678753784468, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(6.649994597315914, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00719757, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1954.5354034469588, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(271554.9002575812, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 38 da planilha registrada e conferida: BUY BTCEUR.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.005162 a 279000, taxa 0 BRL, em 2021-03-06 19:30:25 (linha 39 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 279000, volume -1440.1979999999999; BRL estoque 1440.33818687, custo 1401.8968802137422, preço médio 0.9733109161399138, BTC estoque 0.00203557, custo 552.7690083173247, preço médio 271554.90025758126 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-06 19:30:25', 'BTCBRL', 'SELL',
        '279000', '0.005162', '0',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(279000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1440.1979999999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(1440.33818687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(1401.8968802137422, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9733109161399138, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00203557, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(552.7690083173247, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(271554.90025758126, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 39 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.000114 a 279990, taxa 0 BRL, em 2021-03-06 19:33:32 (linha 40 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 279990, volume -31.918860000000002; BRL estoque 1472.25704687, custo 1432.8541388431065, preço médio 0.9732363936646364, BTC estoque 0.00192157, custo 521.8117496879605, preço médio 271554.9002575813 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-06 19:33:32', 'BTCBRL', 'SELL',
        '279990', '0.000114', '0',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(279990.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(31.918860000000002, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(1472.25704687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(1432.8541388431065, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9732363936646364, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00192157, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(521.8117496879605, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(271554.9002575813, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 40 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SEND BRL qtt 1472.25 a 1, taxa 0 BRL, em 2021-03-07 13:43:09 (linha 41 da planilha) </ACTION>
    # <RESULT> resultado 39.29, cotação BRL 1, volume -1472.25; BRL estoque 0.00704687, custo 0.006858270345446726, preço médio 0.97323639366793 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-07 13:43:09', 'BRL', 'SEND',
        '1', '1472.25', '0',
        'BRL', '1', 'Saque')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(39.29, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1472.25, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.00704687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.006858270345446726, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.97323639366793, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 41 da planilha registrada e conferida: SEND BRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.000405 a 291000, taxa 0 BRL, em 2021-03-07 20:52:30 (linha 42 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 291000, volume -117.85499999999999; BRL estoque 117.86204687, custo 109.98659287466587, preço médio 0.9331807464363772, BTC estoque 0.00151657, custo 411.8320150836401, preço médio 271554.9002575813 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-07 20:52:30', 'BTCBRL', 'SELL',
        '291000', '0.000405', '0',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(291000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(117.85499999999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(117.86204687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(109.98659287466587, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9331807464363772, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00151657, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(411.8320150836401, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(271554.9002575813, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 42 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000343 a 292000, taxa 0 BTC, em 2021-03-07 21:34:35 (linha 43 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 292000, volume 100.15599999999999; BRL estoque 17.70604687, custo 16.522942034584062, preço médio 0.9331807464363762, BTC estoque 0.00185957, custo 505.2956659237219, preço médio 271727.1551615276 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-07 21:34:35', 'BTCBRL', 'BUY',
        '292000', '0.000343', '0',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(292000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(100.15599999999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(17.70604687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(16.522942034584062, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9331807464363762, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00185957, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(505.2956659237219, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(271727.1551615276, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 43 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.000343 a 292502, taxa 0 BRL, em 2021-03-07 22:06:57 (linha 44 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 292502, volume -100.328186; BRL estoque 118.03423287, custo 109.72535625498803, preço médio 0.9296062132740494, BTC estoque 0.00151657, custo 412.09325170331795, preço médio 271727.1551615276 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-07 22:06:57', 'BTCBRL', 'SELL',
        '292502', '0.000343', '0',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(292502.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(100.328186, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(118.03423287, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(109.72535625498803, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9296062132740494, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00151657, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(412.09325170331795, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(271727.1551615276, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 44 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar BUY ADABTC qtt 10 a 2.17e-05, taxa 0.01 ADA, em 2021-03-08 17:28:35 (linha 45 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 6.58, volume 65.8; BTC estoque 0.00129957, custo 353.1284590332664, preço médio 271727.15516152757, ADA estoque 9.99, custo 58.964792670051544, preço médio 5.902381648653808 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-08 17:28:35', 'ADABTC', 'BUY',
        '2.17e-05', '10', '0.01',
        'ADA', '303373', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(6.58, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(65.8, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00129957, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(353.1284590332664, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(271727.15516152757, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ADA', 0.0) == pytest.approx(9.99, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ADA'] == pytest.approx(58.964792670051544, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨ADA'] == pytest.approx(5.902381648653808, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 45 da planilha registrada e conferida: BUY ADABTC.')
    # <ACTION> Registrar BUY ADABTC qtt 5 a 2.165e-05, taxa 0.005 ADA, em 2021-03-08 17:33:51 (linha 46 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 6.56, volume 32.8; BTC estoque 0.00119132, custo 323.7139944870311, preço médio 271727.1551615276, ADA estoque 14.985, custo 88.37925721628686, preço médio 5.897848329415206 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-08 17:33:51', 'ADABTC', 'BUY',
        '2.165e-05', '5', '0.005',
        'ADA', '303373', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(6.56, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(32.8, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00119132, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(323.7139944870311, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(271727.1551615276, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ADA', 0.0) == pytest.approx(14.985, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ADA'] == pytest.approx(88.37925721628686, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨ADA'] == pytest.approx(5.897848329415206, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 46 da planilha registrada e conferida: BUY ADABTC.')
    # <ACTION> Registrar BUY BNBUSDT qtt 0.00117532 a 235.96127012, taxa 2.351e-05 BNB, em 2021-03-08 18:14:16 (linha 47 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1353.47, volume 1.5907603604000002; USDT estoque 0, custo 0, preço médio 0, BNB estoque 0.00115181, custo 1.046510954025436, preço médio 908.5795001132443 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-08 18:14:16', 'BNBUSDT', 'BUY',
        '235.96127012', '0.00117532', '2.351e-05',
        'BNB', '5.736', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1353.47, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1.5907603604000002, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.00115181, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(1.046510954025436, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(908.5795001132443, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 47 da planilha registrada e conferida: BUY BNBUSDT.')
    # <ACTION> Registrar BUY BNBEUR qtt 0.00014381 a 199.38203184, taxa 2.88e-06 BNB, em 2021-03-08 18:14:16 (linha 48 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1365.76, volume 0.1964099456; EUR estoque 1.60000169, custo 10.640002594196332, preço médio 6.649994597315914, BNB estoque 0.00129274, custo 1.2371871136135733, preço médio 957.027022923073 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-08 18:14:16', 'BNBEUR', 'BUY',
        '199.38203184', '0.00014381', '2.88e-06',
        'BNB', '6.85', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1365.76, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.1964099456, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(1.60000169, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(10.640002594196332, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(6.649994597315914, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.00129274, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(1.2371871136135733, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(957.027022923073, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 48 da planilha registrada e conferida: BUY BNBEUR.')
    # <ACTION> Registrar BUY ATOMBTC qtt 0.3 a 0.0003656, taxa 1.8e-05 BNB, em 2021-03-08 18:17:40 (linha 49 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 110.3, volume 33.089999999999996; BTC estoque 0.00108164, custo 293.9109601089147, preço médio 271727.15516152757, ATOM estoque 0.3, custo 29.803034378116354, preço médio 99.34344792705451, BNB estoque 0.00127474, custo 1.2371871136135733, preço médio 970.5407483985545 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-08 18:17:40', 'ATOMBTC', 'BUY',
        '0.0003656', '0.3', '1.8e-05',
        'BNB', '301700', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(110.3, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(33.089999999999996, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00108164, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(293.9109601089147, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(271727.15516152757, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ATOM', 0.0) == pytest.approx(0.3, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ATOM'] == pytest.approx(29.803034378116354, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨ATOM'] == pytest.approx(99.34344792705451, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.00127474, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(1.2371871136135733, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(970.5407483985545, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 49 da planilha registrada e conferida: BUY ATOMBTC.')
    # <ACTION> Registrar SEND ADA qtt 14.985 a 5.897848329415206, taxa 0 ADA, em 2021-03-08 18:22:00 (linha 50 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.89, volume -88.26164999999999; ADA estoque 0, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-08 18:22:00', 'ADA', 'SEND',
        '5.897848329415206', '14.985', '0',
        'ADA', '1', 'Transf pra Exodus')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.89, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(88.26164999999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ADA', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ADA'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 50 da planilha registrada e conferida: SEND ADA.')
    # <ACTION> Registrar SEND ATOM qtt 0.3 a 99.34344792705451, taxa 0 ATOM, em 2021-03-08 18:22:00 (linha 51 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 99.34, volume -29.802; ATOM estoque 0, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-08 18:22:00', 'ATOM', 'SEND',
        '99.34344792705451', '0.3', '0',
        'ATOM', '1', 'Transf pra Exodus')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(99.34, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(29.802, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ATOM', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ATOM'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 51 da planilha registrada e conferida: SEND ATOM.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.00027 a 302000, taxa 0 BNB, em 2021-03-08 18:59:14 (linha 52 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 302000, volume -81.54; BRL estoque 199.57423287, custo 183.0916881486005, preço médio 0.9174114589625605, BTC estoque 0.00081164, custo 220.54462821530223, preço médio 271727.15516152757 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-08 18:59:14', 'BTCBRL', 'SELL',
        '302000', '0.00027', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(302000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(81.54, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(199.57423287, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(183.0916881486005, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9174114589625605, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00081164, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(220.54462821530223, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(271727.15516152757, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 52 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 6.9e-05 a 304300, taxa 0 BNB, em 2021-03-08 21:01:51 (linha 53 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 304300, volume -20.9967; BRL estoque 220.57093287, custo 201.8408618547459, preço médio 0.9150836840940723, BTC estoque 0.00074264, custo 201.79545450915683, preço médio 271727.15516152757 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-08 21:01:51', 'BTCBRL', 'SELL',
        '304300', '6.9e-05', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(304300.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(20.9967, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(220.57093287, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(201.8408618547459, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9150836840940723, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00074264, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(201.79545450915683, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(271727.15516152757, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 53 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.000178 a 304300, taxa 0 BNB, em 2021-03-08 21:01:51 (linha 54 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 304300, volume -54.1654; BRL estoque 274.73633287, custo 250.2082954734978, preço médio 0.9107215374818721, BTC estoque 0.00056464, custo 153.42802089040492, preço médio 271727.15516152757 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-08 21:01:51', 'BTCBRL', 'SELL',
        '304300', '0.000178', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(304300.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(54.1654, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(274.73633287, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(250.2082954734978, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9107215374818721, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00056464, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(153.42802089040492, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(271727.15516152757, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 54 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.00012 a 304300, taxa 0 BNB, em 2021-03-08 21:01:52 (linha 55 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 304300, volume -36.516; BRL estoque 311.25233287, custo 282.81555409288114, preço médio 0.9086375401112384, BTC estoque 0.00044464, custo 120.82076227102161, preço médio 271727.15516152757 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-08 21:01:52', 'BTCBRL', 'SELL',
        '304300', '0.00012', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(304300.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(36.516, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(311.25233287, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(282.81555409288114, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9086375401112384, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00044464, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(120.82076227102161, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(271727.15516152757, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 55 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 3.9e-05 a 304300, taxa 0 BNB, em 2021-03-08 21:01:53 (linha 56 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 304300, volume -11.8677; BRL estoque 323.12003287, custo 293.4129131441807, preço médio 0.9080616591241458, BTC estoque 0.00040564, custo 110.22340321972204, preço médio 271727.15516152757 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-08 21:01:53', 'BTCBRL', 'SELL',
        '304300', '3.9e-05', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(304300.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(11.8677, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(323.12003287, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(293.4129131441807, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9080616591241458, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00040564, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(110.22340321972204, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(271727.15516152757, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 56 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000129 a 310500, taxa 0 BNB, em 2021-03-09 01:23:43 (linha 57 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 310500, volume 40.0545; BRL estoque 283.06553287, custo 257.0409574187927, preço médio 0.9080616591241459, BTC estoque 0.00053464, custo 146.5953589451101, preço médio 274194.52144454233 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-09 01:23:43', 'BTCBRL', 'BUY',
        '310500', '0.000129', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(310500.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(40.0545, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(283.06553287, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(257.0409574187927, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9080616591241459, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00053464, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(146.5953589451101, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(274194.52144454233, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 57 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000254 a 310000, taxa 0 BNB, em 2021-03-09 04:05:29 (linha 58 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 310000, volume 78.74; BRL estoque 204.32553287, custo 185.5401823793574, preço médio 0.9080616591241458, BTC estoque 0.00078864, custo 218.0961339845454, preço médio 276547.1368235765 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-09 04:05:29', 'BTCBRL', 'BUY',
        '310000', '0.000254', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(310000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(78.74, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(204.32553287, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(185.5401823793574, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9080616591241458, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00078864, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(218.0961339845454, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(276547.1368235765, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 58 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000195 a 313816, taxa 3.027e-05 BNB, em 2021-03-09 09:03:06 (linha 59 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 313816, volume 61.19412; BRL estoque 143.13141287, custo 129.9721482435153, preço médio 0.9080616591241458, BTC estoque 0.00098364, custo 273.66416812038744, preço médio 278215.7782526, BNB estoque 0.00124447, custo 1.2371871136135733, preço médio 994.1478007614272 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-09 09:03:06', 'BTCBRL', 'BUY',
        '313816', '0.000195', '3.027e-05',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(313816.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(61.19412, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(143.13141287, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(129.9721482435153, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9080616591241458, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00098364, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(273.66416812038744, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(278215.7782526, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.00124447, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(1.2371871136135733, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(994.1478007614272, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 59 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000196 a 313583, taxa 0 BNB, em 2021-03-09 09:05:10 (linha 60 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 313583, volume 61.462267999999995; BRL estoque 81.66914487, custo 74.16061918990242, preço médio 0.9080616591241458, BTC estoque 0.00117964, custo 329.47569717400035, preço médio 279301.9032704896 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-09 09:05:10', 'BTCBRL', 'BUY',
        '313583', '0.000196', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(313583.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(61.462267999999995, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(81.66914487, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(74.16061918990242, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9080616591241458, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00117964, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(329.47569717400035, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(279301.9032704896, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 60 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar SEND BTC qtt 0.00020191 a 279301.9032704896, taxa 0.00051091 BNB, em 2021-03-09 15:11:51 (linha 61 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 279301.9, volume -56.393846629; BTC estoque 0.00097773, custo 273.0823607946558, preço médio 279302.4258176141, BNB estoque 0.00073356, custo 1.2371871136135733, preço médio 1686.5520388428668 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-09 15:11:51', 'BTC', 'SEND',
        '279301.9032704896', '0.00020191', '0.00051091',
        'BNB', '1', 'Transf pra BSC')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(279301.9, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(56.393846629, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00097773, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(273.0823607946558, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(279302.4258176141, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.00073356, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(1.2371871136135733, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1686.5520388428668, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 61 da planilha registrada e conferida: SEND BTC.')
    # <ACTION> Registrar BUY LINKBRL qtt 0.22637 a 180.3, taxa 1.878e-05 BNB, em 2021-03-09 17:37:18 (linha 62 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 180.3, volume 40.814511; BRL estoque 40.85463387, custo 37.09852661490172, preço médio 0.9080616591241458, BNB estoque 0.00071478, custo 1.2371871136135733, preço médio 1730.8642010318883, LINK estoque 0.22637, custo 37.0620925750007, preço médio 163.7235171400835 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-09 17:37:18', 'LINKBRL', 'BUY',
        '180.3', '0.22637', '1.878e-05',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(180.3, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(40.814511, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(40.85463387, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(37.09852661490172, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9080616591241458, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.00071478, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(1.2371871136135733, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1730.8642010318883, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('LINK', 0.0) == pytest.approx(0.22637, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨LINK'] == pytest.approx(37.0620925750007, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨LINK'] == pytest.approx(163.7235171400835, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 62 da planilha registrada e conferida: BUY LINKBRL.')
    # <ACTION> Registrar BUY DOTBRL qtt 0.17 a 220.32, taxa 1.713e-05 BNB, em 2021-03-09 17:38:54 (linha 63 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 220.32, volume 37.4544; BRL estoque 3.40023387, custo 3.087622009402317, preço médio 0.9080616591241463, BNB estoque 0.00069765, custo 1.2371871136135733, preço médio 1773.3635972386917, DOT estoque 0.2699, custo 49.86336688624485, preço médio 184.74756163855076 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-09 17:38:54', 'DOTBRL', 'BUY',
        '220.32', '0.17', '1.713e-05',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(220.32, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(37.4544, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(3.40023387, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(3.087622009402317, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9080616591241463, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.00069765, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(1.2371871136135733, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1773.3635972386917, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('DOT', 0.0) == pytest.approx(0.2699, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨DOT'] == pytest.approx(49.86336688624485, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨DOT'] == pytest.approx(184.74756163855076, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 63 da planilha registrada e conferida: BUY DOTBRL.')
    # <ACTION> Registrar BUY BNBBRL qtt 0.00203473 a 1671.09832754, taxa 4.069e-05 BNB, em 2021-03-09 18:14:10 (linha 64 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1671.09, volume 3.4002169556999995; BRL estoque 0, custo 0, preço médio 0, BNB estoque 0.00269169, custo 4.32480912301589, preço médio 1606.726303183461 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-09 18:14:10', 'BNBBRL', 'BUY',
        '1671.09832754', '0.00203473', '4.069e-05',
        'BNB', '1', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1671.09, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(3.4002169556999995, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.00269169, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(4.32480912301589, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1606.726303183461, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 64 da planilha registrada e conferida: BUY BNBBRL.')
    # <ACTION> Registrar SELL BTCUSDT qtt 0.000487 a 54700.01, taxa 0.0266389 USDT, em 2021-03-09 20:39:06 (linha 65 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 317095.95, volume -154.42572765; USDT estoque 26.61226597, custo 136.02028137317808, preço médio 5.111187507539332, BTC estoque 0.00049073, custo 137.06207942147773, preço médio 279302.425817614 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-09 20:39:06', 'BTCUSDT', 'SELL',
        '54700.01', '0.000487', '0.0266389',
        'USDT', '5.797', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(317095.95, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(154.42572765, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(26.61226597, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(136.02028137317808, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.111187507539332, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00049073, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(137.06207942147773, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(279302.425817614, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 65 da planilha registrada e conferida: SELL BTCUSDT.')
    # <ACTION> Registrar BUY BANDUSDT qtt 1.76 a 14.9558, taxa 0.00176 BAND, em 2021-03-09 21:28:06 (linha 66 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 84.54, volume 148.7904; USDT estoque 0.29005796, custo 1.4825406216143335, preço médio 5.111187507539299, BAND estoque 1.75824, custo 134.53774075156375, preço médio 76.51841657086845 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-09 21:28:06', 'BANDUSDT', 'BUY',
        '14.9558', '1.76', '0.00176',
        'BAND', '5.653', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(84.54, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(148.7904, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.29005796, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(1.4825406216143335, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.111187507539299, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BAND', 0.0) == pytest.approx(1.75824, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BAND'] == pytest.approx(134.53774075156375, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BAND'] == pytest.approx(76.51841657086845, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 66 da planilha registrada e conferida: BUY BANDUSDT.')
    # <ACTION> Registrar RECEIVE BRL qtt 1000 a 1, taxa 0 BRL, em 2021-03-09 21:36:45 (linha 67 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1, volume 1000; BRL estoque 1000, custo 1000, preço médio 1 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-09 21:36:45', 'BRL', 'RECEIVE',
        '1', '1000', '0',
        'BRL', '1', 'Depósito')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(1000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(1000.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 67 da planilha registrada e conferida: RECEIVE BRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.001546 a 323434, taxa 1.55e-06 BTC, em 2021-03-09 21:42:44 (linha 68 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 323434, volume 500.02896400000003; BRL estoque 499.971036, custo 499.971036, preço médio 1, BTC estoque 0.00203518, custo 637.0910434214777, preço médio 313039.1628364457 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-09 21:42:44', 'BTCBRL', 'BUY',
        '323434', '0.001546', '1.55e-06',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(323434.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(500.02896400000003, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(499.971036, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(499.971036, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00203518, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(637.0910434214777, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(313039.1628364457, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 68 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.00153 a 322881, taxa 1.53e-06 BTC, em 2021-03-09 21:47:03 (linha 69 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 322881, volume 494.00793; BRL estoque 5.963106, custo 5.963105999999982, preço médio 0.999999999999997, BTC estoque 0.00356365, custo 1131.0989734214777, preço médio 317399.00759655907 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-09 21:47:03', 'BTCBRL', 'BUY',
        '322881', '0.00153', '1.53e-06',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(322881.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(494.00793, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(5.963106, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(5.963105999999982, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.999999999999997, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00356365, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1131.0989734214777, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(317399.00759655907, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 69 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 1.8e-05 a 322880, taxa 2e-08 BTC, em 2021-03-09 21:47:03 (linha 70 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 322880, volume 5.81184; BRL estoque 0.151266, custo 0.15126599999999968, preço médio 0.9999999999999978, BTC estoque 0.00358163, custo 1136.9108134214778, preço médio 317428.32548908674 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-09 21:47:03', 'BTCBRL', 'BUY',
        '322880', '1.8e-05', '2e-08',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(322880.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(5.81184, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.151266, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.15126599999999968, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9999999999999978, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00358163, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1136.9108134214778, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(317428.32548908674, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 70 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar RECEIVE BRL qtt 400 a 1, taxa 0 BRL, em 2021-03-10 10:44:16 (linha 71 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1, volume 400; BRL estoque 400.151266, custo 400.151266, preço médio 1 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-10 10:44:16', 'BRL', 'RECEIVE',
        '1', '400', '0',
        'BRL', '1', 'Depósito')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(400.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(400.151266, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(400.151266, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 71 da planilha registrada e conferida: RECEIVE BRL.')
    # <ACTION> Registrar BUY USDTBRL qtt 69.26 a 5.776, taxa 0.06926 USDT, em 2021-03-10 10:50:04 (linha 72 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.77, volume 399.6302; BRL estoque 0.10550599, custo 0.10550598999998329, preço médio 0.9999999999998417, USDT estoque 69.48079796, custo 401.52830063161434, preço médio 5.778982286052236 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-10 10:50:04', 'USDTBRL', 'BUY',
        '5.776', '69.26', '0.06926',
        'USDT', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.77, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(399.6302, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.10550599, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.10550598999998329, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9999999999998417, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(69.48079796, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(401.52830063161434, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.778982286052236, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 72 da planilha registrada e conferida: BUY USDTBRL.')
    # <ACTION> Registrar BUY XEMUSDT qtt 111.83 a 0.6213, taxa 0.11183 XEM, em 2021-03-10 10:51:34 (linha 73 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 3.51, volume 392.52329999999995; USDT estoque 0.00081896, custo 0.004732755333009209, preço médio 5.778982286081383, XEM estoque 111.71817, custo 401.52356787628133, preço médio 3.5940757700943484 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-10 10:51:34', 'XEMUSDT', 'BUY',
        '0.6213', '111.83', '0.11183',
        'XEM', '5.653', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(3.51, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(392.52329999999995, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.00081896, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(0.004732755333009209, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.778982286081383, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('XEM', 0.0) == pytest.approx(111.71817, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨XEM'] == pytest.approx(401.52356787628133, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨XEM'] == pytest.approx(3.5940757700943484, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 73 da planilha registrada e conferida: BUY XEMUSDT.')
    # <ACTION> Registrar SELL BTCUSDT qtt 0.000389 a 57600, taxa 5.727e-05 BNB, em 2021-03-11 15:47:47 (linha 74 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 319276.8, volume -124.1986752; USDT estoque 22.40721896, custo 123.48435137058776, preço médio 5.5109182264440975, BTC estoque 0.00319263, custo 1013.4311948062231, preço médio 317428.32548908674, BNB estoque 0.00263442, custo 4.32480912301589, preço médio 1641.6551358613622 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-11 15:47:47', 'BTCUSDT', 'SELL',
        '57600', '0.000389', '5.727e-05',
        'BNB', '5.543', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(319276.8, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(124.1986752, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(22.40721896, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(123.48435137058776, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.5109182264440975, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00319263, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1013.4311948062231, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(317428.32548908674, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.00263442, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(4.32480912301589, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1641.6551358613622, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 74 da planilha registrada e conferida: SELL BTCUSDT.')
    # <ACTION> Registrar BUY ADAUSDT qtt 20 a 1.11618, taxa 0.02 ADA, em 2021-03-11 16:27:22 (linha 75 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 6.18, volume 123.6; USDT estoque 0.08361896, custo 0.46081725074029123, preço médio 5.510918226443993, ADA estoque 19.98, custo 123.02353411984747, preço médio 6.1573340400324055 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-11 16:27:22', 'ADAUSDT', 'BUY',
        '1.11618', '20', '0.02',
        'ADA', '5.543', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(6.18, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(123.6, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.08361896, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(0.46081725074029123, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.510918226443993, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ADA', 0.0) == pytest.approx(19.98, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ADA'] == pytest.approx(123.02353411984747, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨ADA'] == pytest.approx(6.1573340400324055, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 75 da planilha registrada e conferida: BUY ADAUSDT.')
    # <ACTION> Registrar BUY BNBUSDT qtt 2.81e-06 a 291.44839857, taxa 6e-08 BNB, em 2021-03-11 17:26:21 (linha 76 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1632.11, volume 0.0045862291; USDT estoque 0.08279999, custo 0.45630397404038037, preço médio 5.510918226443993, BNB estoque 0.00263717, custo 4.329322399715801, preço médio 1641.6546524174785 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-11 17:26:21', 'BNBUSDT', 'BUY',
        '291.44839857', '2.81e-06', '6e-08',
        'BNB', '5.6', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1632.11, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.0045862291, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.08279999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(0.45630397404038037, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.510918226443993, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.00263717, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(4.329322399715801, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1641.6546524174785, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 76 da planilha registrada e conferida: BUY BNBUSDT.')
    # <ACTION> Registrar BUY BNBBRL qtt 6.466e-05 a 1631.70429941, taxa 1.29e-06 BNB, em 2021-03-11 17:26:21 (linha 77 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1631.7, volume 0.105505722; BRL estoque 0, custo 0, preço médio 0, BNB estoque 0.00270054, custo 4.4348283897157845, preço médio 1642.2005931094466 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-11 17:26:21', 'BNBBRL', 'BUY',
        '1631.70429941', '6.466e-05', '1.29e-06',
        'BNB', '1', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1631.7, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.105505722, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.00270054, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(4.4348283897157845, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1642.2005931094466, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 77 da planilha registrada e conferida: BUY BNBBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.003124 a 322000, taxa 0 BNB, em 2021-03-11 18:00:32 (linha 78 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 322000, volume -1005.928; BRL estoque 1005.928, custo 991.646088827907, preço médio 0.9858022530716979, BTC estoque 6.863e-05, custo 21.785105978316096, preço médio 317428.3254890878 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-11 18:00:32', 'BTCBRL', 'SELL',
        '322000', '0.003124', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(322000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1005.928, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(1005.928, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(991.646088827907, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9858022530716979, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(6.863e-05, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(21.785105978316096, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(317428.3254890878, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 78 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.003124 a 322000, taxa 0 BNB, em 2021-03-11 18:34:07 (linha 79 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 322000, volume 1005.928; BRL estoque 0, custo 0, preço médio 0, BTC estoque 0.00319263, custo 1013.4311948062231, preço médio 317428.32548908674 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-11 18:34:07', 'BTCBRL', 'BUY',
        '322000', '0.003124', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(322000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1005.928, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00319263, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1013.4311948062231, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(317428.32548908674, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 79 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.003188 a 323000, taxa 0 BNB, em 2021-03-11 19:21:14 (linha 80 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 323000, volume -1029.724; BRL estoque 1029.724, custo 1011.9615016592087, preço médio 0.982750233712343, BTC estoque 4.63e-06, custo 1.4696931470143682, preço médio 317428.3254890644 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-11 19:21:14', 'BTCBRL', 'SELL',
        '323000', '0.003188', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(323000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1029.724, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(1029.724, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(1011.9615016592087, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.982750233712343, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(4.63e-06, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1.4696931470143682, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(317428.3254890644, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 80 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.003207 a 321000, taxa 0 BNB, em 2021-03-11 21:09:04 (linha 81 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 321000, volume 1029.4470000000001; BRL estoque 0.27699999, custo 0.2722218049107141, preço médio 0.9827502337119729, BTC estoque 0.00321163, custo 1013.1589730013123, preço médio 315465.6585600808 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-11 21:09:04', 'BTCBRL', 'BUY',
        '321000', '0.003207', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(321000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1029.4470000000001, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.27699999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.2722218049107141, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9827502337119729, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00321163, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1013.1589730013123, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(315465.6585600808, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 81 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar SELL XEMUSDT qtt 111.71 a 0.551, taxa 0.06155221 USDT, em 2021-03-11 22:22:28 (linha 82 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 3.06, volume -341.8326; USDT estoque 61.57345778, custo 401.95050825128004, preço médio 6.527983367239767, XEM estoque 0.00817, custo 0.029363599041687394, preço médio 3.594075770096376 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-11 22:22:28', 'XEMUSDT', 'SELL',
        '0.551', '111.71', '0.06155221',
        'USDT', '5.56', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(3.06, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(341.8326, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(61.57345778, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(401.95050825128004, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(6.527983367239767, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('XEM', 0.0) == pytest.approx(0.00817, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨XEM'] == pytest.approx(0.029363599041687394, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨XEM'] == pytest.approx(3.594075770096376, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 82 da planilha registrada e conferida: SELL XEMUSDT.')
    # <ACTION> Registrar BUY BTCUSDT qtt 0.001079 a 57054.16, taxa 1.08e-06 BTC, em 2021-03-11 22:35:30 (linha 83 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 317221.12, volume 342.28158848000004; USDT estoque 0.01201913, custo 0.07846068072871049, preço médio 6.527983367241264, BTC estoque 0.00428955, custo 1415.0310205718638, preço médio 329878.66339636187 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-11 22:35:30', 'BTCUSDT', 'BUY',
        '57054.16', '0.001079', '1.08e-06',
        'BTC', '5.56', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(317221.12, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(342.28158848000004, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.01201913, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(0.07846068072871049, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(6.527983367241264, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00428955, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1415.0310205718638, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(329878.66339636187, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 83 da planilha registrada e conferida: BUY BTCUSDT.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.004285 a 312926, taxa 1.34088791 BRL, em 2021-03-12 10:57:11 (linha 84 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 312926, volume -1340.88791; BRL estoque 1339.82402208, custo 1413.805593244955, preço médio 1.055217379257093, BTC estoque 4.54e-06, custo 1.4976491318195713, preço médio 329878.66339638137 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-12 10:57:11', 'BTCBRL', 'SELL',
        '312926', '0.004285', '1.34088791',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(312926.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1340.88791, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(1339.82402208, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(1413.805593244955, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.055217379257093, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(4.54e-06, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1.4976491318195713, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(329878.66339638137, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 84 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL XEMBNB qtt 0.00817 a 0.00133782, taxa 2.2e-07 BNB, em 2021-03-12 11:10:27 (linha 85 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1.99, volume -0.0162583; BNB estoque 0.00271124, custo 4.464191988757472, preço médio 1646.5499139720098, XEM estoque 0, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-12 11:10:27', 'XEMBNB', 'SELL',
        '0.00133782', '0.00817', '2.2e-07',
        'BNB', '1490', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.99, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.0162583, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.00271124, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(4.464191988757472, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1646.5499139720098, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('XEM', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨XEM'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 85 da planilha registrada e conferida: SELL XEMBNB.')
    # <ACTION> Registrar SELL DOTBNB qtt 0.0099 a 0.1345202, taxa 2.663e-05 BNB, em 2021-03-12 11:10:27 (linha 86 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 200.43, volume -1.9842570000000002; BNB estoque 0.00401635, custo 6.293192848979118, preço médio 1566.8935349207907, DOT estoque 0.26, custo 48.0343660260232, preço médio 184.74756163855076 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-12 11:10:27', 'DOTBNB', 'SELL',
        '0.1345202', '0.0099', '2.663e-05',
        'BNB', '1490', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(200.43, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1.9842570000000002, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.00401635, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(6.293192848979118, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1566.8935349207907, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('DOT', 0.0) == pytest.approx(0.26, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨DOT'] == pytest.approx(48.0343660260232, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨DOT'] == pytest.approx(184.74756163855076, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 86 da planilha registrada e conferida: SELL DOTBNB.')
    # <ACTION> Registrar SELL UNFIUSDT qtt 0.37 a 32.97, taxa 0.0121989 USDT, em 2021-03-12 12:01:04 (linha 87 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 183.31, volume -67.8247; USDT estoque 12.19872023, custo 41.936608322422586, preço médio 3.4377875327683114, UNFI estoque 0.00962, custo 1.0883118386840422, preço médio 113.13012876133496 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-12 12:01:04', 'UNFIUSDT', 'SELL',
        '32.97', '0.37', '0.0121989',
        'USDT', '5.56', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(183.31, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(67.8247, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(12.19872023, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(41.936608322422586, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(3.4377875327683114, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('UNFI', 0.0) == pytest.approx(0.00962, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨UNFI'] == pytest.approx(1.0883118386840422, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨UNFI'] == pytest.approx(113.13012876133496, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 87 da planilha registrada e conferida: SELL UNFIUSDT.')
    # <ACTION> Registrar SELL DOTBRL qtt 0.26 a 200, taxa 2.562e-05 BNB, em 2021-03-12 12:53:29 (linha 88 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 200, volume -52; BRL estoque 1391.82402208, custo 1461.8399592709782, preço médio 1.0503051650785158, BNB estoque 0.00399073, custo 6.293192848979118, preço médio 1576.9528003596129, DOT estoque 0, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-12 12:53:29', 'DOTBRL', 'SELL',
        '200', '0.26', '2.562e-05',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(200.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(52.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(1391.82402208, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(1461.8399592709782, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0503051650785158, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.00399073, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(6.293192848979118, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1576.9528003596129, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('DOT', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨DOT'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 88 da planilha registrada e conferida: SELL DOTBRL.')
    # <ACTION> Registrar BUY AAVEUSDT qtt 0.03 a 394.1, taxa 3e-05 AAVE, em 2021-03-13 09:50:51 (linha 89 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 2206.96, volume 66.2088; USDT estoque 0.37572022, custo 1.2916462881249657, preço médio 3.437787532768308, AAVE estoque 0.02997, custo 40.64496203429762, preço médio 1356.1882560659867 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-13 09:50:51', 'AAVEUSDT', 'BUY',
        '394.1', '0.03', '3e-05',
        'AAVE', '5.6', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(2206.96, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(66.2088, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.37572022, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(1.2916462881249657, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(3.437787532768308, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('AAVE', 0.0) == pytest.approx(0.02997, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨AAVE'] == pytest.approx(40.64496203429762, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨AAVE'] == pytest.approx(1356.1882560659867, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 89 da planilha registrada e conferida: BUY AAVEUSDT.')
    # <ACTION> Registrar BUY USDTBRL qtt 18.41 a 5.593, taxa 0.01841 USDT, em 2021-03-13 10:43:43 (linha 90 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.59, volume 102.9119; BRL estoque 1288.85689208, custo 1353.6930507986672, preço médio 1.0503051650785158, USDT estoque 18.76731022, custo 109.43855476043595, preço médio 5.831339359638718 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-13 10:43:43', 'USDTBRL', 'BUY',
        '5.593', '18.41', '0.01841',
        'USDT', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.59, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(102.9119, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(1288.85689208, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(1353.6930507986672, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0503051650785158, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(18.76731022, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(109.43855476043595, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.831339359638718, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 90 da planilha registrada e conferida: BUY USDTBRL.')
    # <ACTION> Registrar BUY UNFIUSDT qtt 0.56 a 33.3, taxa 0.00056 UNFI, em 2021-03-13 11:01:33 (linha 91 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 186.48, volume 104.42880000000001; USDT estoque 0.11931021, custo 0.6957383235797607, preço médio 5.831339359638716, UNFI estoque 0.56906, custo 109.83112827554024, preço médio 193.0044780436865 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-13 11:01:33', 'UNFIUSDT', 'BUY',
        '33.3', '0.56', '0.00056',
        'UNFI', '5.6', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(186.48, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(104.42880000000001, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.11931021, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(0.6957383235797607, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.831339359638716, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('UNFI', 0.0) == pytest.approx(0.56906, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨UNFI'] == pytest.approx(109.83112827554024, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨UNFI'] == pytest.approx(193.0044780436865, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 91 da planilha registrada e conferida: BUY UNFIUSDT.')
    # <ACTION> Registrar BUY CHZBRL qtt 12.5 a 4, taxa 0 BNB, em 2021-03-13 11:07:35 (linha 92 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 4, volume 50; BRL estoque 1238.85689208, custo 1301.1777925447414, preço médio 1.0503051650785156, CHZ estoque 12.5, custo 52.515258253925786, preço médio 4.201220660314063 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-13 11:07:35', 'CHZBRL', 'BUY',
        '4', '12.5', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(4.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(50.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(1238.85689208, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(1301.1777925447414, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0503051650785156, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('CHZ', 0.0) == pytest.approx(12.5, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨CHZ'] == pytest.approx(52.515258253925786, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨CHZ'] == pytest.approx(4.201220660314063, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 92 da planilha registrada e conferida: BUY CHZBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.00012 a 333000, taxa 0 BNB, em 2021-03-13 13:30:39 (linha 93 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 333000, volume 39.96; BRL estoque 1198.89689208, custo 1259.207598148204, preço médio 1.0503051650785158, BTC estoque 0.00012454, custo 43.46784352835709, preço médio 349027.1682058543 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-13 13:30:39', 'BTCBRL', 'BUY',
        '333000', '0.00012', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(333000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(39.96, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(1198.89689208, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(1259.207598148204, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0503051650785158, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00012454, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(43.46784352835709, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(349027.1682058543, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 93 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.00063 a 333000, taxa 0 BNB, em 2021-03-13 13:30:39 (linha 94 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 333000, volume 209.79000000000002; BRL estoque 989.10689208, custo 1038.864077566382, preço médio 1.0503051650785158, BTC estoque 0.00075454, custo 263.811364110179, preço médio 349632.04616081185 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-13 13:30:39', 'BTCBRL', 'BUY',
        '333000', '0.00063', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(333000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(209.79000000000002, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(989.10689208, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(1038.864077566382, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0503051650785158, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00075454, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(263.811364110179, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(349632.04616081185, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 94 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY USDTBRL qtt 77.13 a 5.588, taxa 0 BNB, em 2021-03-13 14:54:48 (linha 95 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.58, volume 430.3854; BRL estoque 558.10445208, custo 586.1799886729391, preço médio 1.050305165078516, USDT estoque 77.24931021, custo 453.3798272170228, preço médio 5.869046933681646 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-13 14:54:48', 'USDTBRL', 'BUY',
        '5.588', '77.13', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.58, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(430.3854, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(558.10445208, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(586.1799886729391, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.050305165078516, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(77.24931021, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(453.3798272170228, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.869046933681646, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 95 da planilha registrada e conferida: BUY USDTBRL.')
    # <ACTION> Registrar BUY USDTBRL qtt 46.2 a 5.588, taxa 0 BNB, em 2021-03-13 14:55:12 (linha 96 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.58, volume 257.796; BRL estoque 299.93885208, custo 315.027325547345, preço médio 1.050305165078516, USDT estoque 123.44931021, custo 724.5324903426169, preço médio 5.869068762799181 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-13 14:55:12', 'USDTBRL', 'BUY',
        '5.588', '46.2', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.58, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(257.796, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(299.93885208, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(315.027325547345, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.050305165078516, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(123.44931021, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(724.5324903426169, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.869068762799181, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 96 da planilha registrada e conferida: BUY USDTBRL.')
    # <ACTION> Registrar BUY BTCUSDT qtt 0.000842 a 60078.3, taxa 8.4e-07 BTC, em 2021-03-13 15:13:51 (linha 97 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 336438.48, volume 283.28120015999997; USDT estoque 72.86338161, custo 427.6401969591673, preço médio 5.869068762799181, BTC estoque 0.0015957, custo 560.7036574936286, preço médio 351384.13078500255 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-13 15:13:51', 'BTCUSDT', 'BUY',
        '60078.3', '0.000842', '8.4e-07',
        'BTC', '5.6', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(336438.48, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(283.28120015999997, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(72.86338161, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(427.6401969591673, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.869068762799181, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.0015957, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(560.7036574936286, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(351384.13078500255, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 97 da planilha registrada e conferida: BUY BTCUSDT.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000885 a 338597, taxa 0 BNB, em 2021-03-13 16:10:51 (linha 98 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 338597, volume 299.658345; BRL estoque 0.28050708, custo 0.2946180349650831, preço médio 1.0503051650784825, BTC estoque 0.0024807, custo 875.4363650060086, preço médio 352898.92570887593 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-13 16:10:51', 'BTCBRL', 'BUY',
        '338597', '0.000885', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(338597.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(299.658345, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.28050708, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.2946180349650831, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0503051650784825, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.0024807, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(875.4363650060086, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(352898.92570887593, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 98 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY CHZUSDT qtt 29.9 a 0.68147, taxa 0.0299 CHZ, em 2021-03-13 16:28:08 (linha 99 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 3.81, volume 113.919; USDT estoque 52.48742861, custo 308.05232769460304, preço médio 5.869068762799181, CHZ estoque 42.3701, custo 172.10312751849006, preço médio 4.06190043258076 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-13 16:28:08', 'CHZUSDT', 'BUY',
        '0.68147', '29.9', '0.0299',
        'CHZ', '5.6', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(3.81, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(113.919, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(52.48742861, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(308.05232769460304, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.869068762799181, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('CHZ', 0.0) == pytest.approx(42.3701, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨CHZ'] == pytest.approx(172.10312751849006, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨CHZ'] == pytest.approx(4.06190043258076, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 99 da planilha registrada e conferida: BUY CHZUSDT.')
    # <ACTION> Registrar BUY CHZUSDT qtt 18.9 a 0.63441, taxa 0.0189 CHZ, em 2021-03-13 17:02:08 (linha 100 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 3.55, volume 67.09499999999998; USDT estoque 40.49707961, custo 237.68014492364262, preço médio 5.869068762799181, CHZ estoque 61.2512, custo 242.47531028945048, preço médio 3.958703017891086 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-13 17:02:08', 'CHZUSDT', 'BUY',
        '0.63441', '18.9', '0.0189',
        'CHZ', '5.6', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(3.55, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(67.09499999999998, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(40.49707961, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(237.68014492364262, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.869068762799181, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('CHZ', 0.0) == pytest.approx(61.2512, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨CHZ'] == pytest.approx(242.47531028945048, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨CHZ'] == pytest.approx(3.958703017891086, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 100 da planilha registrada e conferida: BUY CHZUSDT.')
    # <ACTION> Registrar BUY BTCUSDT qtt 0.000335 a 59550, taxa 3.4e-07 BTC, em 2021-03-14 21:22:52 (linha 101 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 335862, volume 112.51377000000001; USDT estoque 20.54782961, custo 120.59662490737107, preço médio 5.86906876279918, BTC estoque 0.00281536, custo 992.5198850222802, preço médio 352537.4676852268 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-14 21:22:52', 'BTCUSDT', 'BUY',
        '59550', '0.000335', '3.4e-07',
        'BTC', '5.64', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(335862.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(112.51377000000001, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(20.54782961, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(120.59662490737107, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.86906876279918, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00281536, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(992.5198850222802, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(352537.4676852268, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 101 da planilha registrada e conferida: BUY BTCUSDT.')
    # <ACTION> Registrar SELL BTCUSDT qtt 0.000335 a 56285.71, taxa 0.01885571 USDT, em 2021-03-15 06:23:57 (linha 102 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 317451.4, volume -106.346219; USDT estoque 39.38468675, custo 238.69667658192196, preço médio 6.060646821874798, BTC estoque 0.00248036, custo 874.4198333477293, preço médio 352537.4676852269 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-15 06:23:57', 'BTCUSDT', 'SELL',
        '56285.71', '0.000335', '0.01885571',
        'USDT', '5.64', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(317451.4, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(106.346219, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(39.38468675, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(238.69667658192196, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(6.060646821874798, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00248036, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(874.4198333477293, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(352537.4676852269, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 102 da planilha registrada e conferida: SELL BTCUSDT.')
    # <ACTION> Registrar SELL AAVEUSDT qtt 0.029 a 351.58, taxa 0.01019582 USDT, em 2021-03-15 22:03:39 (linha 103 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1975.52, volume -57.29008; USDT estoque 49.57031093, custo 278.02614956971814, preço médio 5.6087231319232345, AAVE estoque 0.00096999, custo 1.3154890465014475, preço médio 1356.1882560659878 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-15 22:03:39', 'AAVEUSDT', 'SELL',
        '351.58', '0.029', '0.01019582',
        'USDT', '5.619', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1975.52, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(57.29008, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(49.57031093, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(278.02614956971814, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.6087231319232345, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('AAVE', 0.0) == pytest.approx(0.00096999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨AAVE'] == pytest.approx(1.3154890465014475, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨AAVE'] == pytest.approx(1356.1882560659878, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 103 da planilha registrada e conferida: SELL AAVEUSDT.')
    # <ACTION> Registrar SELL BANDUSDT qtt 1.75 a 13.427, taxa 0.02349725 USDT, em 2021-03-16 22:28:56 (linha 104 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 75, volume -131.25; USDT estoque 73.04406368, custo 411.9333785687379, preço médio 5.639518912493478, BAND estoque 0.00824, custo 0.6305117525439528, preço médio 76.51841657086804 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-16 22:28:56', 'BANDUSDT', 'SELL',
        '13.427', '1.75', '0.02349725',
        'USDT', '5.586', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(75.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(131.25, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(73.04406368, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(411.9333785687379, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.639518912493478, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BAND', 0.0) == pytest.approx(0.00824, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BAND'] == pytest.approx(0.6305117525439528, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BAND'] == pytest.approx(76.51841657086804, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 104 da planilha registrada e conferida: SELL BANDUSDT.')
    # <ACTION> Registrar BUY ETHUSDT qtt 0.02065 a 1768, taxa 2.065e-05 ETH, em 2021-03-17 00:26:32 (linha 105 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 9876.04, volume 203.94022600000002; USDT estoque 36.53486368, custo 206.03905468873106, preço médio 5.639518912493478, ETH estoque 0.02062935, custo 205.89432388000685, preço médio 9980.650087375843 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-17 00:26:32', 'ETHUSDT', 'BUY',
        '1768', '0.02065', '2.065e-05',
        'ETH', '5.586', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(9876.04, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(203.94022600000002, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(36.53486368, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(206.03905468873106, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.639518912493478, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ETH', 0.0) == pytest.approx(0.02062935, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ETH'] == pytest.approx(205.89432388000685, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨ETH'] == pytest.approx(9980.650087375843, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 105 da planilha registrada e conferida: BUY ETHUSDT.')
    # <ACTION> Registrar BUY BNBUSDT qtt 0.071 a 255.2644, taxa 5.325e-05 BNB, em 2021-03-17 00:30:53 (linha 106 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1425.9, volume 101.2389; USDT estoque 18.41109128, custo 103.82969747320375, preço médio 5.639518912493478, BNB estoque 0.07493748, custo 108.50255006450642, preço médio 1447.907643338239 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-17 00:30:53', 'BNBUSDT', 'BUY',
        '255.2644', '0.071', '5.325e-05',
        'BNB', '5.586', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1425.9, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(101.2389, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(18.41109128, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(103.82969747320375, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.639518912493478, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.07493748, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(108.50255006450642, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1447.907643338239, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 106 da planilha registrada e conferida: BUY BNBUSDT.')
    # <ACTION> Registrar SELL ADAUSDT qtt 19.9 a 1.42, taxa 8.094e-05 BNB, em 2021-03-17 18:19:31 (linha 107 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 7.93, volume -157.807; USDT estoque 46.66909128, custo 226.36064486984864, preço médio 4.850333243297054, ADA estoque 0.08, custo 0.492586723202578, preço médio 6.157334040032225, BNB estoque 0.07485654, custo 108.50255006450642, preço médio 1449.4732199017803 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-17 18:19:31', 'ADAUSDT', 'SELL',
        '1.42', '19.9', '8.094e-05',
        'BNB', '5.586', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(7.93, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(157.807, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(46.66909128, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(226.36064486984864, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(4.850333243297054, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ADA', 0.0) == pytest.approx(0.08, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ADA'] == pytest.approx(0.492586723202578, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨ADA'] == pytest.approx(6.157334040032225, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.07485654, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(108.50255006450642, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1449.4732199017803, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 107 da planilha registrada e conferida: SELL ADAUSDT.')
    # <ACTION> Registrar BUY LINKUSDT qtt 0.63 a 29.1, taxa 5.325e-05 BNB, em 2021-03-18 16:54:04 (linha 108 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 162.08, volume 102.11040000000001; USDT estoque 28.33609128, custo 137.43948552048374, preço médio 4.850333243297053, BNB estoque 0.07480329, custo 108.50255006450642, preço médio 1450.5050521776038, LINK estoque 0.85637, custo 125.98325192436559, preço médio 147.1131075637465 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-18 16:54:04', 'LINKUSDT', 'BUY',
        '29.1', '0.63', '5.325e-05',
        'BNB', '5.57', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(162.08, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(102.11040000000001, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(28.33609128, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(137.43948552048374, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(4.850333243297053, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.07480329, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(108.50255006450642, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1450.5050521776038, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('LINK', 0.0) == pytest.approx(0.85637, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨LINK'] == pytest.approx(125.98325192436559, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨LINK'] == pytest.approx(147.1131075637465, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 108 da planilha registrada e conferida: BUY LINKUSDT.')
    # <ACTION> Registrar SELL UNFIUSDT qtt 0.56 a 29, taxa 4.768e-05 BNB, em 2021-03-18 21:20:48 (linha 109 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 159.06, volume -89.07360000000001; USDT estoque 44.57609128, custo 245.52199515499296, preço médio 5.507930105687655, BNB estoque 0.07475561, custo 108.50255006450642, preço médio 1451.4302012184291, UNFI estoque 0.00905999, custo 1.7486186410310154, preço médio 193.00447804368608 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-18 21:20:48', 'UNFIUSDT', 'SELL',
        '29', '0.56', '4.768e-05',
        'BNB', '5.485', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(159.06, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(89.07360000000001, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(44.57609128, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(245.52199515499296, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.507930105687655, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.07475561, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(108.50255006450642, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1451.4302012184291, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('UNFI', 0.0) == pytest.approx(0.00905999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨UNFI'] == pytest.approx(1.7486186410310154, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨UNFI'] == pytest.approx(193.00447804368608, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 109 da planilha registrada e conferida: SELL UNFIUSDT.')
    # <ACTION> Registrar BUY BTCUSDT qtt 0.000205 a 58752.07, taxa 3.475e-05 BNB, em 2021-03-19 12:24:12 (linha 110 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 322255.1, volume 66.06229549999999; USDT estoque 32.53191693, custo 179.1835246544769, preço médio 5.507930105687655, BTC estoque 0.00268536, custo 940.7583038482453, preço médio 350328.5607323582, BNB estoque 0.07472086, custo 108.50255006450642, preço médio 1452.1052095024927 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-19 12:24:12', 'BTCUSDT', 'BUY',
        '58752.07', '0.000205', '3.475e-05',
        'BNB', '5.485', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(322255.1, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(66.06229549999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(32.53191693, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(179.1835246544769, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.507930105687655, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00268536, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(940.7583038482453, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(350328.5607323582, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.07472086, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(108.50255006450642, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1452.1052095024927, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 110 da planilha registrada e conferida: BUY BTCUSDT.')
    # <ACTION> Registrar BUY BTCUSDT qtt 0.000216 a 58652.07, taxa 3.635e-05 BNB, em 2021-03-19 12:25:36 (linha 111 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 321706.6, volume 69.48862559999999; USDT estoque 19.86306981, custo 109.40440019787455, preço médio 5.507930105687654, BTC estoque 0.00290136, custo 1010.5374283048477, preço médio 348297.84249622514, BNB estoque 0.07468451, custo 108.50255006450642, preço médio 1452.8119695035346 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-19 12:25:36', 'BTCUSDT', 'BUY',
        '58652.07', '0.000216', '3.635e-05',
        'BNB', '5.485', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(321706.6, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(69.48862559999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(19.86306981, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(109.40440019787455, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.507930105687654, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00290136, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1010.5374283048477, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(348297.84249622514, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.07468451, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(108.50255006450642, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1452.8119695035346, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 111 da planilha registrada e conferida: BUY BTCUSDT.')
    # <ACTION> Registrar SELL ETHUSDT qtt 0.01031 a 1838, taxa 5.321e-05 BNB, em 2021-03-19 17:12:00 (linha 112 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 10081.43, volume -103.9395433; USDT estoque 38.81284981, custo 212.30490259871948, preço médio 5.469964293732944, ETH estoque 0.01031935, custo 102.99382147916191, preço médio 9980.650087375843, BNB estoque 0.0746313, custo 108.50255006450642, preço médio 1453.8477832291067 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-19 17:12:00', 'ETHUSDT', 'SELL',
        '1838', '0.01031', '5.321e-05',
        'BNB', '5.485', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(10081.43, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(103.9395433, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(38.81284981, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(212.30490259871948, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.469964293732944, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ETH', 0.0) == pytest.approx(0.01031935, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ETH'] == pytest.approx(102.99382147916191, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨ETH'] == pytest.approx(9980.650087375843, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.0746313, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(108.50255006450642, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1453.8477832291067, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 112 da planilha registrada e conferida: SELL ETHUSDT.')
    # <ACTION> Registrar SELL USDTBRL qtt 37.26 a 5.558, taxa 0 BNB, em 2021-03-20 15:54:29 (linha 113 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.55, volume -206.79299999999998; BRL estoque 207.37158708, custo 204.1054876194546, preço médio 0.9842500146402149, USDT estoque 1.55284981, custo 8.494033014229956, preço médio 5.469964293732924 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-20 15:54:29', 'USDTBRL', 'SELL',
        '5.558', '37.26', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.55, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(206.79299999999998, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(207.37158708, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(204.1054876194546, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9842500146402149, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(1.55284981, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(8.494033014229956, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.469964293732924, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 113 da planilha registrada e conferida: SELL USDTBRL.')
    # <ACTION> Registrar BUY USDTBRL qtt 11.21 a 5.556, taxa 0 BNB, em 2021-03-20 15:57:51 (linha 114 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.55, volume 62.215500000000006; BRL estoque 145.08882708, custo 142.8036801776216, preço médio 0.9842500146402149, USDT estoque 12.76284981, custo 69.79584045606296, preço médio 5.46867208304655 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-20 15:57:51', 'USDTBRL', 'BUY',
        '5.556', '11.21', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.55, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(62.215500000000006, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(145.08882708, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(142.8036801776216, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9842500146402149, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(12.76284981, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(69.79584045606296, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.46867208304655, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 114 da planilha registrada e conferida: BUY USDTBRL.')
    # <ACTION> Registrar SELL USDTBRL qtt 12.76 a 5.558, taxa 0 BNB, em 2021-03-20 15:58:59 (linha 115 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.55, volume -70.818; BRL estoque 216.00890708, custo 212.58393595729558, preço médio 0.984144306042732, USDT estoque 0.00284981, custo 0.015584676388982643, preço médio 5.46867208304506 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-20 15:58:59', 'USDTBRL', 'SELL',
        '5.558', '12.76', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.55, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(70.818, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(216.00890708, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(212.58393595729558, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.984144306042732, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.00284981, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(0.015584676388982643, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.46867208304506, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 115 da planilha registrada e conferida: SELL USDTBRL.')
    # <ACTION> Registrar SEND BRL qtt 215 a 1, taxa 0 BRL, em 2021-03-20 16:01:48 (linha 116 da planilha) </ACTION>
    # <RESULT> resultado 3.38, cotação BRL 1, volume -215; BRL estoque 1.00890708, custo 0.9929101581082023, preço médio 0.9841443060427352 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-20 16:01:48', 'BRL', 'SEND',
        '1', '215', '0',
        'BRL', '1', 'Saque')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(3.38, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(215.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(1.00890708, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.9929101581082023, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9841443060427352, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 116 da planilha registrada e conferida: SEND BRL.')
    # <ACTION> Registrar SELL BTCUSDT qtt 0.000182 a 57299.68, taxa 2.961e-05 BNB, em 2021-03-21 11:16:36 (linha 117 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 315148.24, volume -57.35697968; USDT estoque 10.43139157, custo 63.405792010701916, preço médio 6.078363714487799, BTC estoque 0.00271936, custo 947.1472209705348, preço médio 348297.84249622514, BNB estoque 0.07460169, custo 108.50255006450642, preço médio 1454.4248268974393 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-21 11:16:36', 'BTCUSDT', 'SELL',
        '57299.68', '0.000182', '2.961e-05',
        'BNB', '5.5', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(315148.24, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(57.35697968, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(10.43139157, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(63.405792010701916, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(6.078363714487799, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00271936, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(947.1472209705348, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(348297.84249622514, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.07460169, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(108.50255006450642, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1454.4248268974393, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 117 da planilha registrada e conferida: SELL BTCUSDT.')
    # <ACTION> Registrar BUY LTCUSDT qtt 0.05324 a 195.9, taxa 2.968e-05 BNB, em 2021-03-21 11:54:24 (linha 118 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1077.45, volume 57.363438; USDT estoque 0.00167556, custo 0.010184663105455627, preço médio 6.078363714492842, BNB estoque 0.07457201, custo 108.50255006450642, preço médio 1455.0036946101684, LTC estoque 0.05324, custo 63.39560734759646, preço médio 1190.751452809851 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-21 11:54:24', 'LTCUSDT', 'BUY',
        '195.9', '0.05324', '2.968e-05',
        'BNB', '5.5', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1077.45, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(57.363438, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.00167556, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(0.010184663105455627, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(6.078363714492842, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.07457201, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(108.50255006450642, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1455.0036946101684, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('LTC', 0.0) == pytest.approx(0.05324, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨LTC'] == pytest.approx(63.39560734759646, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨LTC'] == pytest.approx(1190.751452809851, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 118 da planilha registrada e conferida: BUY LTCUSDT.')
    # <ACTION> Registrar SELL BTCUSDT qtt 0.00018 a 57272.68, taxa 2.932e-05 BNB, em 2021-03-21 12:04:09 (linha 119 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 314999.74, volume -56.6999532; USDT estoque 10.31075796, custo 62.703796312426, preço médio 6.081395427541003, BTC estoque 0.00253936, custo 884.4536093212142, preço médio 348297.84249622514, BNB estoque 0.07454269, custo 108.50255006450642, preço médio 1455.5759936287036 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-21 12:04:09', 'BTCUSDT', 'SELL',
        '57272.68', '0.00018', '2.932e-05',
        'BNB', '5.5', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(314999.74, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(56.6999532, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(10.31075796, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(62.703796312426, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(6.081395427541003, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00253936, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(884.4536093212142, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(348297.84249622514, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.07454269, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(108.50255006450642, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1455.5759936287036, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 119 da planilha registrada e conferida: SELL BTCUSDT.')
    # <ACTION> Registrar BUY LTCUSDT qtt 0.05247 a 196.5, taxa 2.929e-05 BNB, em 2021-03-21 12:13:37 (linha 120 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1080.75, volume 56.7069525; USDT estoque 0.00040295, custo 0.002450498287522862, preço médio 6.081395427529127, BNB estoque 0.0745134, custo 108.50255006450642, preço médio 1456.1481567678622, LTC estoque 0.10571, custo 126.09695316173494, preço médio 1192.8573754775796 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-21 12:13:37', 'LTCUSDT', 'BUY',
        '196.5', '0.05247', '2.929e-05',
        'BNB', '5.5', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1080.75, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(56.7069525, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.00040295, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(0.002450498287522862, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(6.081395427529127, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.0745134, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(108.50255006450642, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1456.1481567678622, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('LTC', 0.0) == pytest.approx(0.10571, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨LTC'] == pytest.approx(126.09695316173494, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨LTC'] == pytest.approx(1192.8573754775796, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 120 da planilha registrada e conferida: BUY LTCUSDT.')
    # <ACTION> Registrar SELL ETHBRL qtt 0.01 a 10056.41, taxa 0 BNB, em 2021-03-21 16:52:13 (linha 121 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 10056.41, volume -100.5641; BRL estoque 101.57300708, custo 100.79951083836751, preço médio 0.9923848248282807, ETH estoque 0.00031934, custo 3.187220798902601, preço médio 9980.650087375841 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-21 16:52:13', 'ETHBRL', 'SELL',
        '10056.41', '0.01', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(10056.41, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(100.5641, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(101.57300708, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(100.79951083836751, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9923848248282807, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ETH', 0.0) == pytest.approx(0.00031934, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ETH'] == pytest.approx(3.187220798902601, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨ETH'] == pytest.approx(9980.650087375841, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 121 da planilha registrada e conferida: SELL ETHBRL.')
    # <ACTION> Registrar SELL ETHBRL qtt 0.00031 a 10056.41, taxa 0 BNB, em 2021-03-21 16:52:14 (linha 122 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 10056.41, volume -3.1174871; BRL estoque 104.69049418, custo 103.8936121719549, preço médio 0.9923882104646963, ETH estoque 9.33e-06, custo 0.09311946531521675, preço médio 9980.650087375858 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-21 16:52:14', 'ETHBRL', 'SELL',
        '10056.41', '0.00031', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(10056.41, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(3.1174871, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(104.69049418, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(103.8936121719549, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9923882104646963, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ETH', 0.0) == pytest.approx(9.33e-06, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ETH'] == pytest.approx(0.09311946531521675, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨ETH'] == pytest.approx(9980.650087375858, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 122 da planilha registrada e conferida: SELL ETHBRL.')
    # <ACTION> Registrar BUY BNBUSDT qtt 1.51e-06 a 266.89403973, taxa 3e-08 BNB, em 2021-03-21 18:14:55 (linha 123 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1492.73, volume 0.0022540222999999997; USDT estoque 0, custo 0, preço médio 0, BNB estoque 0.07451488, custo 108.50500056279395, preço médio 1456.1521210635237 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-21 18:14:55', 'BNBUSDT', 'BUY',
        '266.89403973', '1.51e-06', '3e-08',
        'BNB', '5.593', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1492.73, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.0022540222999999997, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.07451488, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(108.50500056279395, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1456.1521210635237, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 123 da planilha registrada e conferida: BUY BNBUSDT.')
    # <ACTION> Registrar SELL UNFIBNB qtt 0.00906 a 0.10578035, taxa 1.917e-05 BNB, em 2021-03-21 18:14:55 (linha 124 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 157.9, volume -1.430574; BNB estoque 0.07545407, custo 110.25361920382497, preço médio 1461.2017509966656, UNFI estoque 0, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-21 18:14:55', 'UNFIBNB', 'SELL',
        '0.10578035', '0.00906', '1.917e-05',
        'BNB', '1492.73', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(157.9, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1.430574, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.07545407, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(110.25361920382497, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1461.2017509966656, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('UNFI', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨UNFI'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 124 da planilha registrada e conferida: SELL UNFIBNB.')
    # <ACTION> Registrar SELL AAVEBNB qtt 0.00097 a 1.3828969, taxa 2.683e-05 BNB, em 2021-03-21 18:14:55 (linha 125 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 2064.29, volume -2.0023613; AAVE estoque 0, custo 0, preço médio 0, BNB estoque 0.07676864, custo 111.56910825032642, preço médio 1453.316201124918 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-21 18:14:55', 'AAVEBNB', 'SELL',
        '1.3828969', '0.00097', '2.683e-05',
        'BNB', '1492.73', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(2064.29, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(2.0023613, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('AAVE', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨AAVE'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.07676864, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(111.56910825032642, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1453.316201124918, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 125 da planilha registrada e conferida: SELL AAVEBNB.')
    # <ACTION> Registrar SELL BANDBNB qtt 0.00824 a 0.05316019, taxa 8.76e-06 BNB, em 2021-03-21 18:14:55 (linha 126 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 79.35, volume -0.653844; BAND estoque 0, custo 0, preço médio 0, BNB estoque 0.07719791, custo 112.19962000287038, preço médio 1453.4023006953216 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-21 18:14:55', 'BANDBNB', 'SELL',
        '0.05316019', '0.00824', '8.76e-06',
        'BNB', '1492.73', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(79.35, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.653844, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BAND', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BAND'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.07719791, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(112.19962000287038, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1453.4023006953216, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 126 da planilha registrada e conferida: SELL BANDBNB.')
    # <ACTION> Registrar SELL ADABNB qtt 0.08 a 0.004488, taxa 7.18e-06 BNB, em 2021-03-21 18:14:55 (linha 127 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 6.69, volume -0.5352; ADA estoque 0, custo 0, preço médio 0, BNB estoque 0.07754977, custo 112.69220672607295, preço médio 1453.1597801782384 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-21 18:14:55', 'ADABNB', 'SELL',
        '0.004488', '0.08', '7.18e-06',
        'BNB', '1492.73', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(6.69, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.5352, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ADA', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ADA'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.07754977, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(112.69220672607295, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1453.1597801782384, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 127 da planilha registrada e conferida: SELL ADABNB.')
    # <ACTION> Registrar DROP ALICE qtt 0.00265135 a 0, taxa 0 BNB, em 2021-03-21 18:14:55 (linha 128 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 0, volume 0; ALICE estoque 0.00265135, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-21 18:14:55', 'ALICE', 'DROP',
        '0', '0.00265135', '0',
        'BNB', '1', 'Binance Vault')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ALICE', 0.0) == pytest.approx(0.00265135, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ALICE'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 128 da planilha registrada e conferida: DROP ALICE.')
    # <ACTION> Registrar SELL ALICEBNB qtt 0.00040332 a 0.05313398, taxa 4.3e-07 BNB, em 2021-03-21 18:14:55 (linha 129 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 79.31, volume -0.0319873092; BNB estoque 0.07757076, custo 112.69220672607295, preço médio 1452.7665672744852, ALICE estoque 0.00224803, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-21 18:14:55', 'ALICEBNB', 'SELL',
        '0.05313398', '0.00040332', '4.3e-07',
        'BNB', '1492.73', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(79.31, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.0319873092, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.07757076, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(112.69220672607295, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1452.7665672744852, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ALICE', 0.0) == pytest.approx(0.00224803, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ALICE'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 129 da planilha registrada e conferida: SELL ALICEBNB.')
    # <ACTION> Registrar SELL BNBBRL qtt 0.04047 a 1516, taxa 0 BNB, em 2021-03-22 11:28:05 (linha 130 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1516, volume -61.35252; BRL estoque 166.04301418, custo 162.68707514955332, preço médio 0.9797887369907134, BNB estoque 0.03710076, custo 53.89874374847454, preço médio 1452.7665672744852 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-22 11:28:05', 'BNBBRL', 'SELL',
        '1516', '0.04047', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1516.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(61.35252, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(166.04301418, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(162.68707514955332, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9797887369907134, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03710076, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(53.89874374847454, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1452.7665672744852, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 130 da planilha registrada e conferida: SELL BNBBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.002155 a 310000, taxa 0.66805 BRL, em 2021-03-22 16:59:44 (linha 131 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 310000, volume -668.05; BRL estoque 833.42496418, custo 913.2689257289185, preço médio 1.0958022197324944, BTC estoque 0.00038436, custo 133.87175874184902, preço médio 348297.84249622497 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-22 16:59:44', 'BTCBRL', 'SELL',
        '310000', '0.002155', '0.66805',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(310000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(668.05, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(833.42496418, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(913.2689257289185, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0958022197324944, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00038436, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(133.87175874184902, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(348297.84249622497, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 131 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL ALICEBNB qtt 7.988e-05 a 0.0470706, taxa 8e-08 BNB, em 2021-03-22 23:34:48 (linha 132 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 68.25, volume -0.00545181; BNB estoque 0.03710443, custo 53.89874374847454, preço médio 1452.6228741008697, ALICE estoque 0.00216815, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-22 23:34:48', 'ALICEBNB', 'SELL',
        '0.0470706', '7.988e-05', '8e-08',
        'BNB', '1450', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(68.25, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.00545181, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03710443, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(53.89874374847454, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1452.6228741008697, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ALICE', 0.0) == pytest.approx(0.00216815, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ALICE'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 132 da planilha registrada e conferida: SELL ALICEBNB.')
    # <ACTION> Registrar SELL ETHBNB qtt 9.35e-06 a 6.5604278, taxa 1.23e-06 BNB, em 2021-03-22 23:34:48 (linha 133 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 9512.62, volume -0.08894299700000001; ETH estoque 0, custo 0, preço médio 0, BNB estoque 0.03716453, custo 53.991863213789756, preço médio 1452.779389751189 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-22 23:34:48', 'ETHBNB', 'SELL',
        '6.5604278', '9.35e-06', '1.23e-06',
        'BNB', '1450', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(9512.62, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.08894299700000001, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ETH', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ETH'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03716453, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(53.991863213789756, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1452.779389751189, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 133 da planilha registrada e conferida: SELL ETHBNB.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.000162 a 308300, taxa 0 BNB, em 2021-03-23 10:50:14 (linha 134 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 308300, volume -49.9446; BRL estoque 883.36956418, custo 969.6931762133069, preço médio 1.0977208356883317, BTC estoque 0.00022236, custo 77.44750825746058, preço médio 348297.84249622497 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-23 10:50:14', 'BTCBRL', 'SELL',
        '308300', '0.000162', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(308300.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(49.9446, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(883.36956418, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(969.6931762133069, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0977208356883317, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00022236, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(77.44750825746058, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(348297.84249622497, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 134 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar RECEIVE EUR qtt 20 a 1, taxa 0 EUR, em 2021-03-27 11:55:22 (linha 135 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 6.65, volume 133; EUR estoque 21.60000169, custo 143.64000259419635, preço médio 6.649999599800788 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-27 11:55:22', 'EUR', 'RECEIVE',
        '1', '20', '0',
        'EUR', '6.65', 'Depósito pelo BPOC')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(6.65, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(133.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(21.60000169, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(143.64000259419635, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(6.649999599800788, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 135 da planilha registrada e conferida: RECEIVE EUR.')
    # <ACTION> Registrar BUY BTCEUR qtt 0.000421 a 46555.819, taxa 2 EUR, em 2021-03-27 11:55:22 (linha 136 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 315415.67, volume 132.78999707; EUR estoque 1.89e-06, custo 1.2568499244025588e-05, preço médio 6.6499996000135395, BTC estoque 0.00064336, custo 221.0874982831577, preço médio 343645.0794005808 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-27 11:55:22', 'BTCEUR', 'BUY',
        '46555.819', '0.000421', '2',
        'EUR', '6.775', 'Compra com cartão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(315415.67, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(132.78999707, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(1.89e-06, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(1.2568499244025588e-05, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(6.6499996000135395, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00064336, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(221.0874982831577, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(343645.0794005808, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 136 da planilha registrada e conferida: BUY BTCEUR.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.00032 a 318000, taxa 0 BNB, em 2021-03-27 12:18:38 (linha 137 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 318000, volume -101.76; BRL estoque 985.12956418, custo 1079.6596016214928, preço médio 1.0959569592454343, BTC estoque 0.00032336, custo 111.12107287497182, preço médio 343645.0794005808 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-27 12:18:38', 'BTCBRL', 'SELL',
        '318000', '0.00032', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(318000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(101.76, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(985.12956418, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(1079.6596016214928, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0959569592454343, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00032336, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(111.12107287497182, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(343645.0794005808, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 137 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SEND BRL qtt 985.12 a 1, taxa 0 BRL, em 2021-03-27 12:21:21 (linha 138 da planilha) </ACTION>
    # <RESULT> resultado não conferido (incoerência da planilha), cotação BRL 1, volume -985.12; BRL estoque 0.00956417, custo 0.010481918670848245, preço médio 1.0959569592393532 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-27 12:21:21', 'BRL', 'SEND',
        '1', '985.12', '0',
        'BRL', '1', 'Saque')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(985.12, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.00956417, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.010481918670848245, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0959569592393532, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 138 da planilha registrada e conferida: SEND BRL.')
    # <ACTION> Registrar SELL CHZUSDT qtt 61.2 a 0.528, taxa 0.0323136 USDT, em 2021-03-29 22:14:15 (linha 139 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 3.04, volume -186.048; USDT estoque 32.2812864, custo 242.2726247345215, preço médio 7.5050486443601425, CHZ estoque 0.05119999, custo 0.20268555492899054, preço médio 3.9587030178910294 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-29 22:14:15', 'CHZUSDT', 'SELL',
        '0.528', '61.2', '0.0323136',
        'USDT', '5.762', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(3.04, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(186.048, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(32.2812864, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(242.2726247345215, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(7.5050486443601425, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('CHZ', 0.0) == pytest.approx(0.05119999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨CHZ'] == pytest.approx(0.20268555492899054, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨CHZ'] == pytest.approx(3.9587030178910294, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 139 da planilha registrada e conferida: SELL CHZUSDT.')
    # <ACTION> Registrar SELL CHZBNB qtt 0.0512 a 0.0019205, taxa 1.97e-06 BNB, em 2021-03-29 22:15:38 (linha 140 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 3.03, volume -0.155136; BNB estoque 0.03726088, custo 54.19454876871875, preço médio 1454.462395110334, CHZ estoque 0, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-29 22:15:38', 'CHZBNB', 'SELL',
        '0.0019205', '0.0512', '1.97e-06',
        'BNB', '1582', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(3.03, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.155136, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03726088, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(54.19454876871875, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1454.462395110334, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('CHZ', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨CHZ'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 140 da planilha registrada e conferida: SELL CHZBNB.')
    # <ACTION> Registrar BUY BNBUSDT qtt 4.69e-06 a 274.28571428, taxa 9e-08 BNB, em 2021-03-29 22:15:38 (linha 141 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1481.14, volume 0.006946546600000001; USDT estoque 32.28, custo 242.2629702399454, preço médio 7.505048644360142, BNB estoque 0.03726548, custo 54.204203263294836, preço médio 1454.5419316561827 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-29 22:15:38', 'BNBUSDT', 'BUY',
        '274.28571428', '4.69e-06', '9e-08',
        'BNB', '5.4', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1481.14, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.006946546600000001, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(32.28, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(242.2629702399454, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(7.505048644360142, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03726548, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(54.204203263294836, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1454.5419316561827, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 141 da planilha registrada e conferida: BUY BNBUSDT.')
    # <ACTION> Registrar SELL ALICEBNB qtt 0.00080158 a 0.05793557, taxa 9.3e-07 BNB, em 2021-03-29 22:15:38 (linha 142 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 91.65, volume -0.07346480700000001; BNB estoque 0.03731098, custo 54.204203263294836, preço médio 1452.768146623188, ALICE estoque 0.00136657, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-29 22:15:38', 'ALICEBNB', 'SELL',
        '0.05793557', '0.00080158', '9.3e-07',
        'BNB', '1582', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(91.65, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.07346480700000001, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03731098, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(54.204203263294836, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1452.768146623188, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ALICE', 0.0) == pytest.approx(0.00136657, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ALICE'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 142 da planilha registrada e conferida: SELL ALICEBNB.')
    # <ACTION> Registrar SELL USDTBRL qtt 32.28 a 5.783, taxa 0 BNB, em 2021-03-29 22:37:15 (linha 143 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.78, volume -186.57840000000002; BRL estoque 186.68480417, custo 242.27345215861624, preço médio 1.297767395882933, USDT estoque 0, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-29 22:37:15', 'USDTBRL', 'SELL',
        '5.783', '32.28', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.78, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(186.57840000000002, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(186.68480417, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(242.27345215861624, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.297767395882933, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 143 da planilha registrada e conferida: SELL USDTBRL.')
    # <ACTION> Registrar SEND BRL qtt 186.68 a 1, taxa 0 BRL, em 2021-03-29 23:38:23 (linha 144 da planilha) </ACTION>
    # <RESULT> resultado não conferido (incoerência da planilha), cotação BRL 1, volume -186.68; BRL estoque 0.00480416, custo 0.0062346822126073675, preço médio 1.297767395883436 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-29 23:38:23', 'BRL', 'SEND',
        '1', '186.68', '0',
        'BRL', '1', 'Saque')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(186.68, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.00480416, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.0062346822126073675, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.297767395883436, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 144 da planilha registrada e conferida: SEND BRL.')
    # <ACTION> Registrar SELL LTCUSDT qtt 0.06554 a 231.48, taxa 2.865e-05 BNB, em 2021-04-06 08:42:33 (linha 145 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1296.28, volume -84.9581912; USDT estoque 15.1711992, custo 78.17987238880056, preço médio 5.1531768423949345, BNB estoque 0.03728233, custo 54.204203263294836, preço médio 1453.8845416392921, LTC estoque 0.04017, custo 47.91708077293438, preço médio 1192.85737547758 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-06 08:42:33', 'LTCUSDT', 'SELL',
        '231.48', '0.06554', '2.865e-05',
        'BNB', '5.6', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1296.28, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(84.9581912, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(15.1711992, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(78.17987238880056, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.1531768423949345, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03728233, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(54.204203263294836, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1453.8845416392921, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('LTC', 0.0) == pytest.approx(0.04017, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨LTC'] == pytest.approx(47.91708077293438, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨LTC'] == pytest.approx(1192.85737547758, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 145 da planilha registrada e conferida: SELL LTCUSDT.')
    # <ACTION> Registrar SELL BTCBRL qtt 4.9e-05 a 340300, taxa 4.68e-06 BNB, em 2021-04-10 01:16:30 (linha 146 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 340300, volume -16.674699999999998; BRL estoque 16.67950416, custo 16.844843572841064, preço médio 1.0099127294945358, BTC estoque 0.00027436, custo 94.28246398434337, preço médio 343645.07940058084, BNB estoque 0.03727765, custo 54.204203263294836, preço médio 1454.0670686938374 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-10 01:16:30', 'BTCBRL', 'SELL',
        '340300', '4.9e-05', '4.68e-06',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(340300.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(16.674699999999998, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(16.67950416, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(16.844843572841064, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0099127294945358, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00027436, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(94.28246398434337, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(343645.07940058084, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03727765, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(54.204203263294836, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1454.0670686938374, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 146 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.00011 a 340300, taxa 1.05e-05 BNB, em 2021-04-10 01:16:31 (linha 147 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 340300, volume -37.433; BRL estoque 54.11250416, custo 54.64580230690496, preço médio 1.009855358852514, BTC estoque 0.00016436, custo 56.48150525027947, preço médio 343645.07940058084, BNB estoque 0.03726715, custo 54.204203263294836, preço médio 1454.4767513291154 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-10 01:16:31', 'BTCBRL', 'SELL',
        '340300', '0.00011', '1.05e-05',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(340300.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(37.433, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(54.11250416, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(54.64580230690496, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.009855358852514, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00016436, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(56.48150525027947, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(343645.07940058084, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03726715, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(54.204203263294836, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1454.4767513291154, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 147 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL LTCUSDT qtt 0.04017 a 253.55, taxa 1.621e-05 BNB, em 2021-04-10 20:52:52 (linha 148 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1419.88, volume -57.0365796; USDT estoque 25.3563027, custo 126.09695316173494, preço médio 4.97300235975393, BNB estoque 0.03725094, custo 54.204203263294836, preço médio 1455.1096767838565, LTC estoque 0, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-10 20:52:52', 'LTCUSDT', 'SELL',
        '253.55', '0.04017', '1.621e-05',
        'BNB', '5.6', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1419.88, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(57.0365796, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(25.3563027, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(126.09695316173494, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(4.97300235975393, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03725094, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(54.204203263294836, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1455.1096767838565, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('LTC', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨LTC'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 148 da planilha registrada e conferida: SELL LTCUSDT.')
    # <ACTION> Registrar SELL LINKBRL qtt 0.6174 a 202, taxa 2.913e-05 BNB, em 2021-04-13 13:53:55 (linha 149 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 202, volume -124.7148; BRL estoque 178.82730416, custo 145.47343491676205, preço médio 0.813485589351637, BNB estoque 0.03722181, custo 54.204203263294836, preço médio 1456.2484538848282, LINK estoque 0.23897, custo 35.1556193145085, preço médio 147.1131075637465 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-13 13:53:55', 'LINKBRL', 'SELL',
        '202', '0.6174', '2.913e-05',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(202.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(124.7148, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(178.82730416, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(145.47343491676205, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.813485589351637, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03722181, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(54.204203263294836, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1456.2484538848282, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('LINK', 0.0) == pytest.approx(0.23897, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨LINK'] == pytest.approx(35.1556193145085, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨LINK'] == pytest.approx(147.1131075637465, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 149 da planilha registrada e conferida: SELL LINKBRL.')
    # <ACTION> Registrar SELL LINKBRL qtt 0.11398 a 211, taxa 5.46e-06 BNB, em 2021-04-13 21:55:12 (linha 150 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 211, volume -24.04978; BRL estoque 202.87708416, custo 162.24138691687787, preço médio 0.7997028722520746, BNB estoque 0.03721635, custo 54.204203263294836, preço médio 1456.4620996764818, LINK estoque 0.12499, custo 18.387667314392676, preço médio 147.1131075637465 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-13 21:55:12', 'LINKBRL', 'SELL',
        '211', '0.11398', '5.46e-06',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(211.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(24.04978, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(202.87708416, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(162.24138691687787, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.7997028722520746, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03721635, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(54.204203263294836, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1456.4620996764818, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('LINK', 0.0) == pytest.approx(0.12499, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨LINK'] == pytest.approx(18.387667314392676, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨LINK'] == pytest.approx(147.1131075637465, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 150 da planilha registrada e conferida: SELL LINKBRL.')
    # <ACTION> Registrar SELL LINKBRL qtt 0.12499 a 211, taxa 6e-06 BNB, em 2021-04-13 21:55:21 (linha 151 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 211, volume -26.37289; BRL estoque 229.24997416, custo 180.62905423127054, preço médio 0.7879130843661708, BNB estoque 0.03721035, custo 54.204203263294836, preço médio 1456.6969475776184, LINK estoque 0, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-13 21:55:21', 'LINKBRL', 'SELL',
        '211', '0.12499', '6e-06',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(211.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(26.37289, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(229.24997416, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(180.62905423127054, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.7879130843661708, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03721035, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(54.204203263294836, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1456.6969475776184, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('LINK', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨LINK'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 151 da planilha registrada e conferida: SELL LINKBRL.')
    # <ACTION> Registrar DROP TLM qtt 0.33723384 a 0, taxa 0 BNB, em 2021-04-15 10:41:27 (linha 152 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 0, volume 0; TLM estoque 0.33723384, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-15 10:41:27', 'TLM', 'DROP',
        '0', '0.33723384', '0',
        'BNB', '1', 'Binance Vault')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('TLM', 0.0) == pytest.approx(0.33723384, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨TLM'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 152 da planilha registrada e conferida: DROP TLM.')
    # <ACTION> Registrar SELL TLMBNB qtt 0.16384729 a 0.00097877, taxa 3.21e-06 BNB, em 2021-04-15 10:41:27 (linha 153 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 3.06, volume -0.5013727074000001; BNB estoque 0.0373675, custo 54.204203263294836, preço médio 1450.5707704099777, TLM estoque 0.17338655, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-15 10:41:27', 'TLMBNB', 'SELL',
        '0.00097877', '0.16384729', '3.21e-06',
        'BNB', '3128', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(3.06, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.5013727074000001, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.0373675, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(54.204203263294836, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1450.5707704099777, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('TLM', 0.0) == pytest.approx(0.17338655, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨TLM'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 153 da planilha registrada e conferida: SELL TLMBNB.')
    # <ACTION> Registrar SELL ALICEBNB qtt 0.00136657 a 0.02336506, taxa 6.4e-07 BNB, em 2021-04-15 10:41:27 (linha 154 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 73.08, volume -0.09986893559999999; BNB estoque 0.03739878, custo 54.204203263294836, preço médio 1449.357526189219, ALICE estoque 0, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-15 10:41:27', 'ALICEBNB', 'SELL',
        '0.02336506', '0.00136657', '6.4e-07',
        'BNB', '3128', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(73.08, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.09986893559999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03739878, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(54.204203263294836, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1449.357526189219, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ALICE', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ALICE'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 154 da planilha registrada e conferida: SELL ALICEBNB.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000428 a 353000, taxa 3.84e-05 BNB, em 2021-04-16 01:37:53 (linha 155 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 353000, volume 151.084; BRL estoque 78.16597416, custo 61.58799379289199, preço médio 0.7879130843661706, BTC estoque 0.00059236, custo 175.522565688658, preço médio 296310.63152248296, BNB estoque 0.03736038, custo 54.204203263294836, preço médio 1450.8472147043162 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-16 01:37:53', 'BTCBRL', 'BUY',
        '353000', '0.000428', '3.84e-05',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(353000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(151.084, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(78.16597416, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(61.58799379289199, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.7879130843661706, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00059236, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(175.522565688658, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(296310.63152248296, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03736038, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(54.204203263294836, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1450.8472147043162, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 155 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY DOTUSDT qtt 0.3 a 41.65, taxa 1.841e-05 BNB, em 2021-04-16 02:01:33 (linha 156 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 232.61, volume 69.783; USDT estoque 12.8613027, custo 63.95928867660959, preço médio 4.97300235975393, BNB estoque 0.03734197, custo 54.204203263294836, preço médio 1451.5624982638792, DOT estoque 0.3, custo 62.137664485125356, preço médio 207.1255482837512 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-16 02:01:33', 'DOTUSDT', 'BUY',
        '41.65', '0.3', '1.841e-05',
        'BNB', '5.585', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(232.61, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(69.783, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(12.8613027, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(63.95928867660959, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(4.97300235975393, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03734197, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(54.204203263294836, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1451.5624982638792, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('DOT', 0.0) == pytest.approx(0.3, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨DOT'] == pytest.approx(62.137664485125356, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨DOT'] == pytest.approx(207.1255482837512, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 156 da planilha registrada e conferida: BUY DOTUSDT.')
    # <ACTION> Registrar BUY LINKUSDT qtt 0.33 a 38, taxa 1.873e-05 BNB, em 2021-04-17 23:51:33 (linha 157 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 210.93, volume 69.60690000000001; USDT estoque 0.32130269, custo 1.5978390355652792, preço médio 4.97300235975391, BNB estoque 0.03732324, custo 54.204203263294836, preço médio 1452.2909389242423, LINK estoque 0.33, custo 62.36144964104431, preço médio 188.97408982134638 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-17 23:51:33', 'LINKUSDT', 'BUY',
        '38', '0.33', '1.873e-05',
        'BNB', '5.551', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(210.93, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(69.60690000000001, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.32130269, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(1.5978390355652792, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(4.97300235975391, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03732324, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(54.204203263294836, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1452.2909389242423, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('LINK', 0.0) == pytest.approx(0.33, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨LINK'] == pytest.approx(62.36144964104431, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨LINK'] == pytest.approx(188.97408982134638, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 157 da planilha registrada e conferida: BUY LINKUSDT.')
    # <ACTION> Registrar BUY LINKBRL qtt 0.20738 a 196, taxa 1.129e-05 BNB, em 2021-04-22 18:03:26 (linha 158 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 196, volume 40.646480000000004; BRL estoque 37.51949416, custo 29.562100367464126, preço médio 0.7879130843661706, BNB estoque 0.03731195, custo 54.204203263294836, preço médio 1452.7303789615614, LINK estoque 0.53738, custo 94.38734306647217, preço médio 175.64357264221255 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-22 18:03:26', 'LINKBRL', 'BUY',
        '196', '0.20738', '1.129e-05',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(196.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(40.646480000000004, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(37.51949416, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(29.562100367464126, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.7879130843661706, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03731195, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(54.204203263294836, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1452.7303789615614, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('LINK', 0.0) == pytest.approx(0.53738, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨LINK'] == pytest.approx(94.38734306647217, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨LINK'] == pytest.approx(175.64357264221255, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 158 da planilha registrada e conferida: BUY LINKBRL.')
    # <ACTION> Registrar BUY DOTBRL qtt 0.21 a 171, taxa 1.029e-05 BNB, em 2021-04-22 22:49:15 (linha 159 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 171, volume 35.91; BRL estoque 1.60949416, custo 1.2681415078749367, preço médio 0.7879130843661694, BNB estoque 0.03730166, custo 54.204203263294836, preço médio 1453.1311277646848, DOT estoque 0.51, custo 90.43162334471455, preço médio 177.31690851904813 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-22 22:49:15', 'DOTBRL', 'BUY',
        '171', '0.21', '1.029e-05',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(171.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(35.91, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(1.60949416, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(1.2681415078749367, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.7879130843661694, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03730166, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(54.204203263294836, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1453.1311277646848, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('DOT', 0.0) == pytest.approx(0.51, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨DOT'] == pytest.approx(90.43162334471455, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨DOT'] == pytest.approx(177.31690851904813, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 159 da planilha registrada e conferida: BUY DOTBRL.')
    # <ACTION> Registrar BUY BNBBRL qtt 0.00050986 a 3156.73751618, taxa 1.02e-05 BNB, em 2021-04-27 21:42:26 (linha 160 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 3156.73, volume 1.6094903578; BRL estoque 0, custo 0, preço médio 0, BNB estoque 0.03780132, custo 55.47234477116977, preço médio 1467.4711034209856 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-27 21:42:26', 'BNBBRL', 'BUY',
        '3156.73751618', '0.00050986', '1.02e-05',
        'BNB', '1', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(3156.73, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1.6094903578, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03780132, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(55.47234477116977, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1467.4711034209856, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 160 da planilha registrada e conferida: BUY BNBBRL.')
    # <ACTION> Registrar SELL TLMBNB qtt 0.09125366 a 0.00057762, taxa 1.05e-06 BNB, em 2021-04-27 21:42:26 (linha 161 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1.81, volume -0.1651691246; BNB estoque 0.03785297, custo 55.47234477116977, preço médio 1465.4687537376797, TLM estoque 0.08213289, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-27 21:42:26', 'TLMBNB', 'SELL',
        '0.00057762', '0.09125366', '1.05e-06',
        'BNB', '3145', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.81, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.1651691246, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03785297, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(55.47234477116977, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1465.4687537376797, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('TLM', 0.0) == pytest.approx(0.08213289, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨TLM'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 161 da planilha registrada e conferida: SELL TLMBNB.')
    # <ACTION> Registrar BUY BNBUSDT qtt 0.0005588 a 574.98693629, taxa 1.118e-05 BNB, em 2021-04-27 21:42:26 (linha 162 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 3160.7, volume 1.76619916; USDT estoque 0, custo 0, preço médio 0, BNB estoque 0.03840059, custo 57.07018380673505, preço médio 1486.17986876595 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-27 21:42:26', 'BNBUSDT', 'BUY',
        '574.98693629', '0.0005588', '1.118e-05',
        'BNB', '5.497', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(3160.7, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1.76619916, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03840059, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.07018380673505, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1486.17986876595, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 162 da planilha registrada e conferida: BUY BNBUSDT.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.000294 a 310813, taxa 2.077e-05 BNB, em 2021-04-30 12:54:53 (linha 163 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 310813, volume -91.37902199999999; BRL estoque 91.379022, custo 87.11532566760998, preço médio 0.95334053441292, BTC estoque 0.00029836, custo 88.40724002104803, preço médio 296310.63152248296, BNB estoque 0.03837982, custo 57.07018380673505, preço médio 1486.9841444471351 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-30 12:54:53', 'BTCBRL', 'SELL',
        '310813', '0.000294', '2.077e-05',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(310813.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(91.37902199999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(91.379022, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(87.11532566760998, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.95334053441292, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00029836, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(88.40724002104803, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(296310.63152248296, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03837982, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.07018380673505, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1486.9841444471351, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 163 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.000151 a 303000, taxa 9.65e-06 BNB, em 2021-05-03 21:57:06 (linha 164 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 303000, volume 45.753; BRL estoque 45.626022, custo 43.49713619661565, preço médio 0.9533405344129201, BTC estoque 0.00044936, custo 132.02542949204235, preço médio 293807.7031601441, BNB estoque 0.03837017, custo 57.07018380673505, preço médio 1487.3581171711005 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-03 21:57:06', 'BTCBRL', 'BUY',
        '303000', '0.000151', '9.65e-06',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(303000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(45.753, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(45.626022, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(43.49713619661565, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9533405344129201, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00044936, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(132.02542949204235, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(293807.7031601441, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03837017, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.07018380673505, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1487.3581171711005, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 164 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 4e-06 a 295343, taxa 6.5e-07 BNB, em 2021-05-04 20:48:42 (linha 165 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 295343, volume 1.1813719999999999; BRL estoque 44.44465, custo 42.37088638279519, preço médio 0.9533405344129201, BTC estoque 0.00045336, custo 133.1516793058628, preço médio 293699.66319450946, BNB estoque 0.03836952, custo 57.07018380673505, preço médio 1487.3833138057255 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-04 20:48:42', 'BTCBRL', 'BUY',
        '295343', '4e-06', '6.5e-07',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(295343.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1.1813719999999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(44.44465, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(42.37088638279519, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9533405344129201, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00045336, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(133.1516793058628, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(293699.66319450946, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03836952, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.07018380673505, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1487.3833138057255, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 165 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.00015 a 295343, taxa 9.84e-06 BNB, em 2021-05-04 20:48:42 (linha 166 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 295343, volume 44.301449999999996; BRL estoque 0.1432, custo 0.1365183645279302, preço médio 0.9533405344129204, BTC estoque 0.00060336, custo 175.38604732413006, preço médio 290682.2582274762, BNB estoque 0.03835968, custo 57.07018380673505, preço médio 1487.7648563996115 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-04 20:48:42', 'BTCBRL', 'BUY',
        '295343', '0.00015', '9.84e-06',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(295343.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(44.301449999999996, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.1432, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.1365183645279302, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9533405344129204, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00060336, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(175.38604732413006, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(290682.2582274762, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03835968, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.07018380673505, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1487.7648563996115, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 166 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar SELL LINKUSDT qtt 0.209 a 51, taxa 0.010659 USDT, em 2021-05-05 04:20:26 (linha 167 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 273.61, volume -57.184490000000004; USDT estoque 10.648341, custo 36.70950668222241, preço médio 3.447439059495034, LINK estoque 0.32838, custo 57.67783638424976, preço médio 175.64357264221255 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-05 04:20:26', 'LINKUSDT', 'SELL',
        '51', '0.209', '0.010659',
        'USDT', '5.365', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(273.61, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(57.184490000000004, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(10.648341, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(36.70950668222241, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(3.447439059495034, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('LINK', 0.0) == pytest.approx(0.32838, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨LINK'] == pytest.approx(57.67783638424976, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨LINK'] == pytest.approx(175.64357264221255, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 167 da planilha registrada e conferida: SELL LINKUSDT.')
    # <ACTION> Registrar SELL TLMBNB qtt 0.08213289 a 0.00075316, taxa 1.24e-06 BNB, em 2021-05-11 17:58:02 (linha 168 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 2.65, volume -0.2176521585; BNB estoque 0.03842029, custo 57.07018380673505, preço médio 1485.4178301812674, TLM estoque 0, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-11 17:58:02', 'TLMBNB', 'SELL',
        '0.00075316', '0.08213289', '1.24e-06',
        'BNB', '3521', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(2.65, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.2176521585, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03842029, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.07018380673505, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1485.4178301812674, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('TLM', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨TLM'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 168 da planilha registrada e conferida: SELL TLMBNB.')
    # <ACTION> Registrar BUY BNBBRL qtt 4.058e-05 a 3528.83193691, taxa 8.1e-07 BNB, em 2021-05-11 17:58:02 (linha 169 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 3528.83, volume 0.1431999214; BRL estoque 0, custo 0, preço médio 0, BNB estoque 0.03846006, custo 57.20670217126298, preço médio 1487.4314333171344 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-11 17:58:02', 'BNBBRL', 'BUY',
        '3528.83193691', '4.058e-05', '8.1e-07',
        'BNB', '1', 'Conversão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(3528.83, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.1431999214, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03846006, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.20670217126298, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1487.4314333171344, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 169 da planilha registrada e conferida: BUY BNBBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.000175 a 270428, taxa 1.08e-05 BNB, em 2021-05-12 21:51:09 (linha 170 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 270428, volume -47.3249; BRL estoque 47.3249, custo 50.869395189808344, preço médio 1.0748970455258933, BTC estoque 0.00042836, custo 124.51665213432172, preço médio 290682.2582274762, BNB estoque 0.03844926, custo 57.20670217126298, preço médio 1487.849237443399 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-12 21:51:09', 'BTCBRL', 'SELL',
        '270428', '0.000175', '1.08e-05',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(270428.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(47.3249, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(47.3249, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(50.869395189808344, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0748970455258933, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00042836, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(124.51665213432172, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(290682.2582274762, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03844926, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.20670217126298, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1487.849237443399, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 170 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 5.5e-05 a 270434, taxa 3.39e-06 BNB, em 2021-05-12 21:51:09 (linha 171 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 270434, volume -14.87387; BRL estoque 62.19877, custo 66.85691939231954, preço médio 1.0748913425831337, BTC estoque 0.00037336, custo 108.52912793181052, preço médio 290682.2582274762, BNB estoque 0.03844587, custo 57.20670217126298, preço médio 1487.9804299203786 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-12 21:51:09', 'BTCBRL', 'SELL',
        '270434', '5.5e-05', '3.39e-06',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(270434.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(14.87387, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(62.19877, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(66.85691939231954, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0748913425831337, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00037336, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(108.52912793181052, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(290682.2582274762, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03844587, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.20670217126298, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1487.9804299203786, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 171 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.000369 a 269624, taxa 2.282e-05 BNB, em 2021-05-12 21:51:48 (linha 172 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 269624, volume -99.491256; BRL estoque 161.690026, custo 174.12157950084054, preço médio 1.0768850980383944, BTC estoque 4.35e-06, custo 1.2644678232895217, preço médio 290682.25822747627, BNB estoque 0.03842305, custo 57.20670217126298, preço médio 1488.8641628205721 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-12 21:51:48', 'BTCBRL', 'SELL',
        '269624', '0.000369', '2.282e-05',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(269624.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(99.491256, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(161.690026, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(174.12157950084054, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0768850980383944, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(4.35e-06, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1.2644678232895217, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(290682.25822747627, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03842305, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.20670217126298, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1488.8641628205721, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 172 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar BUY USDTBRL qtt 0.03 a 5.399, taxa 3e-08 BNB, em 2021-05-12 21:53:07 (linha 173 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.39, volume 0.16169999999999998; BRL estoque 161.528056, custo 173.94715642151127, preço médio 1.0768850980383944, USDT estoque 10.678341, custo 36.883929761551684, preço médio 3.4540880237437337, BNB estoque 0.03842302, custo 57.20670217126298, preço médio 1488.8653252988177 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-12 21:53:07', 'USDTBRL', 'BUY',
        '5.399', '0.03', '3e-08',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.39, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.16169999999999998, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(161.528056, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(173.94715642151127, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0768850980383944, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(10.678341, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(36.883929761551684, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(3.4540880237437337, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03842302, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.20670217126298, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1488.8653252988177, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 173 da planilha registrada e conferida: BUY USDTBRL.')
    # <ACTION> Registrar BUY USDTBRL qtt 9.26 a 5.399, taxa 1.142e-05 BNB, em 2021-05-12 21:53:09 (linha 174 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.39, volume 49.91139999999999; BRL estoque 111.533316, custo 120.10856593520722, preço médio 1.0768850980383944, USDT estoque 19.938341, custo 90.72252024785573, preço médio 4.550153909387733, BNB estoque 0.0384116, custo 57.20670217126298, preço médio 1489.3079739261834 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-12 21:53:09', 'USDTBRL', 'BUY',
        '5.399', '9.26', '1.142e-05',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.39, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(49.91139999999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(111.533316, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(120.10856593520722, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0768850980383944, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(19.938341, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(90.72252024785573, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(4.550153909387733, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.0384116, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.20670217126298, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1489.3079739261834, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 174 da planilha registrada e conferida: BUY USDTBRL.')
    # <ACTION> Registrar BUY USDTBRL qtt 5.68 a 5.399, taxa 7e-06 BNB, em 2021-05-12 21:53:18 (linha 175 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.39, volume 30.615199999999998; BRL estoque 80.866996, custo 87.08446291553045, preço médio 1.0768850980383944, USDT estoque 25.618341, custo 123.7466232675325, preço médio 4.830391759854102, BNB estoque 0.0384046, custo 57.20670217126298, preço médio 1489.5794298407739 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-12 21:53:18', 'USDTBRL', 'BUY',
        '5.399', '5.68', '7e-06',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.39, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(30.615199999999998, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(80.866996, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(87.08446291553045, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0768850980383944, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(25.618341, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(123.7466232675325, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(4.830391759854102, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.0384046, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.20670217126298, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1489.5794298407739, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 175 da planilha registrada e conferida: BUY USDTBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 7.8e-05 a 255500, taxa 4.98e-06 BNB, em 2021-05-15 14:01:04 (linha 176 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 255500, volume 19.929; BRL estoque 60.937996, custo 65.62321979672329, preço médio 1.0768850980383946, BTC estoque 8.235e-05, custo 22.725710942096686, preço médio 275964.91732965014, BNB estoque 0.03839962, custo 57.20670217126298, preço médio 1489.7726115847756 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-15 14:01:04', 'BTCBRL', 'BUY',
        '255500', '7.8e-05', '4.98e-06',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(255500.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(19.929, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(60.937996, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(65.62321979672329, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0768850980383946, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(8.235e-05, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(22.725710942096686, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(275964.91732965014, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03839962, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.20670217126298, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1489.7726115847756, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 176 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 8e-05 a 250000, taxa 4.98e-06 BNB, em 2021-05-15 20:41:38 (linha 177 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 250000, volume 20; BRL estoque 40.937996, custo 44.0855178359554, preço médio 1.0768850980383946, BTC estoque 0.00016235, custo 44.26341290286457, preço médio 272641.9026970408, BNB estoque 0.03839464, custo 57.20670217126298, preço médio 1489.9658434422872 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-15 20:41:38', 'BTCBRL', 'BUY',
        '250000', '8e-05', '4.98e-06',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(250000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(20.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(40.937996, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(44.0855178359554, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0768850980383946, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00016235, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(44.26341290286457, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(272641.9026970408, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03839464, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.20670217126298, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1489.9658434422872, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 177 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 8.3e-05 a 240290, taxa 4.98e-06 BNB, em 2021-05-16 22:14:36 (linha 178 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 240290, volume 19.94407; BRL estoque 20.993926, custo 22.608046058720795, preço médio 1.0768850980383944, BTC estoque 0.00024535, custo 65.74088468009919, preço médio 267947.3596091265, BNB estoque 0.03838966, custo 57.20670217126298, preço médio 1490.1591254328114 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-16 22:14:36', 'BTCBRL', 'BUY',
        '240290', '8.3e-05', '4.98e-06',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(240290.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(19.94407, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(20.993926, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(22.608046058720795, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0768850980383944, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00024535, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(65.74088468009919, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(267947.3596091265, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03838966, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.20670217126298, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1490.1591254328114, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 178 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCUSDT qtt 0.000301 a 42555.13, taxa 1.917e-05 BNB, em 2021-05-17 01:03:41 (linha 179 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 226393.29, volume 68.14438029; USDT estoque 12.80924687, custo 61.87368053078495, preço médio 4.830391759854102, BTC estoque 0.00054635, custo 127.61382741684673, preço médio 233575.23092678087, BNB estoque 0.03837049, custo 57.20670217126298, preço médio 1490.903612939605 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-17 01:03:41', 'BTCUSDT', 'BUY',
        '42555.13', '0.000301', '1.917e-05',
        'BNB', '5.32', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(226393.29, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(68.14438029, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(12.80924687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(61.87368053078495, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(4.830391759854102, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00054635, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(127.61382741684673, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(233575.23092678087, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03837049, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.20670217126298, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1490.903612939605, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 179 da planilha registrada e conferida: BUY BTCUSDT.')
    # <ACTION> Registrar BUY BTCBRL qtt 4.6e-05 a 225543, taxa 3.16e-06 BNB, em 2021-05-18 20:09:11 (linha 180 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 225543, volume 10.374978; BRL estoque 10.618948, custo 11.43538685804461, preço médio 1.0768850980383944, BTC estoque 0.00059235, custo 138.7864866175229, preço médio 234298.1119566522, BNB estoque 0.03836733, custo 57.20670217126298, preço médio 1491.026406353087 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-18 20:09:11', 'BTCBRL', 'BUY',
        '225543', '4.6e-05', '3.16e-06',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(225543.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(10.374978, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(10.618948, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(11.43538685804461, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0768850980383944, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00059235, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(138.7864866175229, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(234298.1119566522, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03836733, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.20670217126298, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1491.026406353087, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 180 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCBRL qtt 5e-05 a 209018, taxa 3.5e-06 BNB, em 2021-05-19 01:41:34 (linha 181 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 209018, volume 10.4509; BRL estoque 0.16804799, custo 0.18096837618630524, preço médio 1.076885098038395, BTC estoque 0.00064235, custo 150.0409050993812, preço médio 233581.2331273935, BNB estoque 0.03836383, custo 57.20670217126298, preço médio 1491.1624353267903 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-19 01:41:34', 'BTCBRL', 'BUY',
        '209018', '5e-05', '3.5e-06',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(209018.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(10.4509, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.16804799, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.18096837618630524, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.076885098038395, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00064235, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(150.0409050993812, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(233581.2331273935, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03836383, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.20670217126298, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1491.1624353267903, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 181 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCUSDT qtt 0.000357 a 35800.13, taxa 3.6e-07 BTC, em 2021-05-19 09:49:04 (linha 182 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 190313.49, volume 67.94191593; USDT estoque 0.02860046, custo 0.13815142631203514, preço médio 4.8303917598540425, BTC estoque 0.00099899, custo 211.77643420385414, preço médio 211990.54465395465 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-19 09:49:04', 'BTCUSDT', 'BUY',
        '35800.13', '0.000357', '3.6e-07',
        'BTC', '5.316', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(190313.49, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(67.94191593, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.02860046, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(0.13815142631203514, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(4.8303917598540425, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00099899, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(211.77643420385414, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(211990.54465395465, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 182 da planilha registrada e conferida: BUY BTCUSDT.')
    # <ACTION> Registrar RECEIVE EUR qtt 200 a 1, taxa 0 EUR, em 2021-06-05 21:55:49 (linha 183 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 6.1, volume 1220; EUR estoque 200.00000189, custo 1220.0000125684992, preço médio 6.100000005197496 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-05 21:55:49', 'EUR', 'RECEIVE',
        '1', '200', '0',
        'EUR', '6.1', 'Depósito pelo BPOC')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(6.1, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1220.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(200.00000189, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(1220.0000125684992, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(6.100000005197496, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 183 da planilha registrada e conferida: RECEIVE EUR.')
    # <ACTION> Registrar BUY BTCEUR qtt 0.006776 a 28925.619, taxa 4 EUR, em 2021-06-05 21:55:49 (linha 184 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 176446.27, volume 1195.59992552; EUR estoque 7.54e-06, custo 4.5994000174687244e-05, preço médio 6.10000002316807, BTC estoque 0.00777499, custo 1431.776400778353, preço médio 184151.54241720607 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-05 21:55:49', 'BTCEUR', 'BUY',
        '28925.619', '0.006776', '4',
        'EUR', '6.1', 'Compra com cartão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(176446.27, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1195.59992552, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(7.54e-06, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(4.5994000174687244e-05, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(6.10000002316807, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00777499, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1431.776400778353, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(184151.54241720607, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 184 da planilha registrada e conferida: BUY BTCEUR.')
    # <ACTION> Registrar RECEIVE EUR qtt 200 a 1, taxa 0 EUR, em 2021-06-06 14:53:38 (linha 185 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 6.1, volume 1220; EUR estoque 200.00000754, custo 1220.0000459940002, preço médio 6.1000000000000005 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-06 14:53:38', 'EUR', 'RECEIVE',
        '1', '200', '0',
        'EUR', '6.1', 'Depósito pelo BPOC')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(6.1, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1220.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(200.00000754, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(1220.0000459940002, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(6.1000000000000005, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 185 da planilha registrada e conferida: RECEIVE EUR.')
    # <ACTION> Registrar BUY BTCEUR qtt 0.006579 a 29791.761, taxa 4 EUR, em 2021-06-06 14:53:38 (linha 186 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 181729.74, volume 1195.5999594599998; EUR estoque 1.192e-05, custo 7.271200001923717e-05, preço médio 6.100000001613856, BTC estoque 0.01435399, custo 2651.776374060353, preço médio 184741.41155597524 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-06 14:53:38', 'BTCEUR', 'BUY',
        '29791.761', '0.006579', '4',
        'EUR', '6.1', 'Compra com cartão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(181729.74, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1195.5999594599998, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(1.192e-05, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(7.271200001923717e-05, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(6.100000001613856, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.01435399, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(2651.776374060353, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(184741.41155597524, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 186 da planilha registrada e conferida: BUY BTCEUR.')
    # <ACTION> Registrar RECEIVE EUR qtt 200 a 1, taxa 0 EUR, em 2021-06-06 15:30:25 (linha 187 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 6.1, volume 1220; EUR estoque 200.00001192, custo 1220.000072712, preço médio 6.1000000000000005 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-06 15:30:25', 'EUR', 'RECEIVE',
        '1', '200', '0',
        'EUR', '6.1', 'Depósito pelo BPOC')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(6.1, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1220.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(200.00001192, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(1220.000072712, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(6.1000000000000005, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 187 da planilha registrada e conferida: RECEIVE EUR.')
    # <ACTION> Registrar BUY BTCEUR qtt 0.006561 a 29873.495, taxa 4 EUR, em 2021-06-06 15:30:25 (linha 188 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 182228.31, volume 1195.5999419099999; EUR estoque 1.122e-05, custo 6.84419999288366e-05, preço médio 6.099999993657451, BTC estoque 0.02091499, custo 3871.7763783303535, preço médio 185119.68584877896 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-06 15:30:25', 'BTCEUR', 'BUY',
        '29873.495', '0.006561', '4',
        'EUR', '6.1', 'Compra com cartão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(182228.31, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1195.5999419099999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(1.122e-05, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(6.84419999288366e-05, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(6.099999993657451, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.02091499, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(3871.7763783303535, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(185119.68584877896, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 188 da planilha registrada e conferida: BUY BTCEUR.')
    # <ACTION> Registrar RECEIVE EUR qtt 200 a 1, taxa 0 EUR, em 2021-06-06 15:32:50 (linha 189 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 6.1, volume 1220; EUR estoque 200.00001122, custo 1220.000068442, preço médio 6.1 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-06 15:32:50', 'EUR', 'RECEIVE',
        '1', '200', '0',
        'EUR', '6.1', 'Depósito pelo BPOC')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(6.1, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1220.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(200.00001122, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(1220.000068442, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(6.1, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 189 da planilha registrada e conferida: RECEIVE EUR.')
    # <ACTION> Registrar BUY BTCEUR qtt 0.006569 a 29837.114, taxa 4 EUR, em 2021-06-06 15:32:50 (linha 190 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 182006.39, volume 1195.59997591; EUR estoque 9.35e-06, custo 5.7034999827010324e-05, preço médio 6.0999999814984305, BTC estoque 0.02748399, custo 5091.776389737353, preço médio 185263.36204231458 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-06 15:32:50', 'BTCEUR', 'BUY',
        '29837.114', '0.006569', '4',
        'EUR', '6.1', 'Compra com cartão')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(182006.39, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1195.59997591, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('EUR', 0.0) == pytest.approx(9.35e-06, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨EUR'] == pytest.approx(5.7034999827010324e-05, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨EUR'] == pytest.approx(6.0999999814984305, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.02748399, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(5091.776389737353, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(185263.36204231458, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 190 da planilha registrada e conferida: BUY BTCEUR.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.012643 a 159741, taxa 2.01960546 BRL, em 2021-06-08 15:16:02 (linha 191 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 159741, volume -2019.6054629999999; BRL estoque 2017.75390553, custo 2342.4656546771694, preço médio 1.1609273302642316, BTC estoque 0.01484099, custo 2749.4917034363702, preço médio 185263.36204231458 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-08 15:16:02', 'BTCBRL', 'SELL',
        '159741', '0.012643', '2.01960546',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(159741.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(2019.6054629999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(2017.75390553, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(2342.4656546771694, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.1609273302642316, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.01484099, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(2749.4917034363702, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(185263.36204231458, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 191 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.006258 a 159791, taxa 0.99997208 BRL, em 2021-06-08 15:16:02 (linha 192 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 159791, volume -999.9720779999999; BRL estoque 3016.72601145, custo 3501.8437743379736, preço médio 1.1608093545939229, BTC estoque 0.00858299, custo 1590.1135837755658, preço médio 185263.36204231458 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-08 15:16:02', 'BTCBRL', 'SELL',
        '159791', '0.006258', '0.99997208',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(159791.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(999.9720779999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(3016.72601145, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(3501.8437743379736, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.1608093545939229, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00858299, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1590.1135837755658, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(185263.36204231458, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 192 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 2e-05 a 159800, taxa 1.44e-06 BNB, em 2021-06-08 15:16:02 (linha 193 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 159800, volume -3.196; BRL estoque 3019.92201145, custo 3505.54904157882, preço médio 1.1608078050650217, BTC estoque 0.00856299, custo 1586.4083165347192, preço médio 185263.36204231458, BNB estoque 0.03836239, custo 57.20670217126298, preço médio 1491.218408739992 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-08 15:16:02', 'BTCBRL', 'SELL',
        '159800', '2e-05', '1.44e-06',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(159800.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(3.196, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(3019.92201145, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(3505.54904157882, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.1608078050650217, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00856299, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1586.4083165347192, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(185263.36204231458, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.03836239, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.20670217126298, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1491.218408739992, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 193 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.000788 a 159780, taxa 0.12590664 BRL, em 2021-06-08 15:16:02 (linha 194 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 159780, volume -125.90664; BRL estoque 3145.70274481, custo 3651.536570868164, preço médio 1.1608015337408228, BTC estoque 0.00777499, custo 1440.4207872453753, preço médio 185263.36204231458 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-08 15:16:02', 'BTCBRL', 'SELL',
        '159780', '0.000788', '0.12590664',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(159780.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(125.90664, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(3145.70274481, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(3651.536570868164, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.1608015337408228, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00777499, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1440.4207872453753, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(185263.36204231458, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 194 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL BTCUSDT qtt 0.006776 a 37100, taxa 0.2513896 USDT, em 2021-06-09 22:36:09 (linha 195 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 188059.9, volume -1274.2938824; USDT estoque 251.16681086, custo 1255.4826926250355, preço médio 4.998601082389184, BTC estoque 0.00099899, custo 185.07624604665193, preço médio 185263.3620423147 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-09 22:36:09', 'BTCUSDT', 'SELL',
        '37100', '0.006776', '0.2513896',
        'USDT', '5.069', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(188059.9, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1274.2938824, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(251.16681086, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(1255.4826926250355, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(4.998601082389184, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00099899, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(185.07624604665193, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(185263.3620423147, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 195 da planilha registrada e conferida: SELL BTCUSDT.')
    # <ACTION> Registrar SELL BTCBRL qtt 0.000507 a 194000, taxa 0.098358 BRL, em 2021-06-10 10:03:17 (linha 196 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 194000, volume -98.35799999999999; BRL estoque 3243.96238681, custo 3745.465095423617, preço médio 1.1545957223957757, BTC estoque 0.00049199, custo 91.14772149119838, preço médio 185263.36204231466 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-10 10:03:17', 'BTCBRL', 'SELL',
        '194000', '0.000507', '0.098358',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(194000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(98.35799999999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(3243.96238681, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(3745.465095423617, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.1545957223957757, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00049199, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(91.14772149119838, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(185263.36204231466, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 196 da planilha registrada e conferida: SELL BTCBRL.')
    # <ACTION> Registrar SELL BTCUSDT qtt 0.000268 a 39863.18, taxa 2.189e-05 BNB, em 2021-06-14 20:06:27 (linha 197 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 202465.09, volume -54.26064412; USDT estoque 261.8501431, custo 1305.133273652376, preço médio 4.984275579158069, BTC estoque 0.00022399, custo 41.49714046385805, preço médio 185263.36204231463, BNB estoque 0.0383405, custo 57.20670217126298, preço médio 1492.0698001137957 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-14 20:06:27', 'BTCUSDT', 'SELL',
        '39863.18', '0.000268', '2.189e-05',
        'BNB', '5.079', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(202465.09, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(54.26064412, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(261.8501431, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(1305.133273652376, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(4.984275579158069, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00022399, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(41.49714046385805, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(185263.36204231463, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.0383405, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(57.20670217126298, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1492.0698001137957, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 197 da planilha registrada e conferida: SELL BTCUSDT.')
    # <ACTION> Registrar SEND BRL qtt 2000 a 1, taxa 0 BRL, em 2021-06-15 16:40:37 (linha 198 da planilha) </ACTION>
    # <RESULT> resultado -309.19, cotação BRL 1, volume -2000; BRL estoque 1243.96238681, custo 1436.2736506320657, preço médio 1.1545957223957761 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-15 16:40:37', 'BRL', 'SEND',
        '1', '2000', '0',
        'BRL', '1', 'Saque pro banco Inter')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(-309.19, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(2000.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(1243.96238681, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(1436.2736506320657, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.1545957223957761, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 198 da planilha registrada e conferida: SEND BRL.')
    # <ACTION> Registrar BUY BTCUSDT qtt 0.001243 a 36200, taxa 1.24e-06 BTC, em 2021-06-18 18:00:00 (linha 199 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 183497.8, volume 228.08776539999997; USDT estoque 216.8535431, custo 1080.8578191272318, preço médio 4.984275579158069, BTC estoque 0.00146575, custo 265.7725949890022, preço médio 181321.91368855684 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-18 18:00:00', 'BTCUSDT', 'BUY',
        '36200', '0.001243', '1.24e-06',
        'BTC', '5.069', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(183497.8, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(228.08776539999997, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(216.8535431, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(1080.8578191272318, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(4.984275579158069, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00146575, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(265.7725949890022, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(181321.91368855684, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 199 da planilha registrada e conferida: BUY BTCUSDT.')
    # <ACTION> Registrar SELL BTCUSDT qtt 0.001096 a 35207.95, taxa 0.03858791 USDT, em 2021-06-18 18:55:55 (linha 200 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 178469.09, volume -195.60212264; USDT estoque 255.40286839, custo 1279.58663652989, preço médio 5.010071517975131, BTC estoque 0.00036975, custo 67.04377758634391, preço médio 181321.91368855687 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-18 18:55:55', 'BTCUSDT', 'SELL',
        '35207.95', '0.001096', '0.03858791',
        'USDT', '5.069', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(178469.09, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(195.60212264, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(255.40286839, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(1279.58663652989, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.010071517975131, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00036975, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(67.04377758634391, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(181321.91368855687, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 200 da planilha registrada e conferida: SELL BTCUSDT.')
    # <ACTION> Registrar BUY BTCUSDT qtt 0.001261 a 35103.26, taxa 1.26e-06 BTC, em 2021-06-19 03:28:56 (linha 201 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 177938.42, volume 224.38034762; USDT estoque 211.13765753, custo 1057.8147643630405, preço médio 5.010071517975131, BTC estoque 0.00162949, custo 288.8156497531934, preço médio 177242.9715758878 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-19 03:28:56', 'BTCUSDT', 'BUY',
        '35103.26', '0.001261', '1.26e-06',
        'BTC', '5.069', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(177938.42, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(224.38034762, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(211.13765753, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(1057.8147643630405, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.010071517975131, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00162949, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(288.8156497531934, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(177242.9715758878, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 201 da planilha registrada e conferida: BUY BTCUSDT.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.001737 a 179037, taxa 1.74e-06 BTC, em 2021-06-20 10:05:07 (linha 202 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 179037, volume 310.987269; BRL estoque 932.97511781, custo 1077.209080125121, preço médio 1.154595722395776, BTC estoque 0.00336475, custo 647.8802202601379, preço médio 192549.28902894357 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-20 10:05:07', 'BTCBRL', 'BUY',
        '179037', '0.001737', '1.74e-06',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(179037.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(310.987269, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(932.97511781, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(1077.209080125121, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.154595722395776, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00336475, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(647.8802202601379, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(192549.28902894357, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 202 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCUSDT qtt 0.000956 a 34563.18, taxa 9.6e-07 BTC, em 2021-06-20 10:05:14 (linha 203 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 173610.85, volume 165.97197260000002; USDT estoque 178.09525745, custo 892.2699768366932, preço médio 5.010071517975131, BTC estoque 0.00431979, custo 813.4250077864851, preço médio 188301.97944494645 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-20 10:05:14', 'BTCUSDT', 'BUY',
        '34563.18', '0.000956', '9.6e-07',
        'BTC', '5.023', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(173610.85, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(165.97197260000002, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(178.09525745, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(892.2699768366932, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.010071517975131, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00431979, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(813.4250077864851, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(188301.97944494645, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 203 da planilha registrada e conferida: BUY BTCUSDT.')
    # <ACTION> Registrar BUY BTCUSDT qtt 0.003908 a 34169.01, taxa 3.91e-06 BTC, em 2021-06-20 10:11:28 (linha 204 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 171630.93, volume 670.73367444; USDT estoque 44.56276637, custo 223.26264655251703, preço médio 5.010071517975131, BTC estoque 0.00822388, custo 1482.4323380706614, preço médio 180259.48069167614 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-20 10:11:28', 'BTCUSDT', 'BUY',
        '34169.01', '0.003908', '3.91e-06',
        'BTC', '5.023', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(171630.93, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(670.73367444, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(44.56276637, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(223.26264655251703, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.010071517975131, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00822388, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1482.4323380706614, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(180259.48069167614, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 204 da planilha registrada e conferida: BUY BTCUSDT.')
    # <ACTION> Registrar SELL BTCUSDT qtt 0.000366 a 30210, taxa 0.01105686 USDT, em 2021-06-22 12:14:58 (linha 205 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 150022.86, volume -54.90836675999999; USDT estoque 55.60856951, custo 289.2376164856705, preço médio 5.201313736971014, BTC estoque 0.00785788, custo 1416.457368137508, preço médio 180259.48069167614 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-22 12:14:58', 'BTCUSDT', 'SELL',
        '30210', '0.000366', '0.01105686',
        'USDT', '4.966', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(150022.86, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(54.90836675999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(55.60856951, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(289.2376164856705, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.201313736971014, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00785788, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1416.457368137508, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(180259.48069167614, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 205 da planilha registrada e conferida: SELL BTCUSDT.')
    # <ACTION> Registrar SELL BTCUSDT qtt 0.00589 a 29862.13, taxa 0.17588795 USDT, em 2021-06-22 12:25:37 (linha 206 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 148295.33, volume -873.4594936999999; USDT estoque 231.32062726, custo 1350.9659577596428, preço médio 5.840231257202941, BTC estoque 0.00196788, custo 354.72902686353564, preço médio 180259.48069167614 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-22 12:25:37', 'BTCUSDT', 'SELL',
        '29862.13', '0.00589', '0.17588795',
        'USDT', '4.966', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(148295.33, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(873.4594936999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(231.32062726, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(1350.9659577596428, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.840231257202941, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00196788, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(354.72902686353564, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(180259.48069167614, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 206 da planilha registrada e conferida: SELL BTCUSDT.')
    # <ACTION> Registrar BUY BTCUSDT qtt 0.003518 a 32079.52, taxa 3.52e-06 BTC, em 2021-06-23 00:09:24 (linha 207 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 159210.65, volume 560.1030667; USDT estoque 118.4648759, custo 691.8622711118475, preço médio 5.840231257202942, BTC estoque 0.00548236, custo 1013.832713511331, preço médio 184926.32981258637 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-23 00:09:24', 'BTCUSDT', 'BUY',
        '32079.52', '0.003518', '3.52e-06',
        'BTC', '4.963', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(159210.65, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(560.1030667, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(118.4648759, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(691.8622711118475, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.840231257202942, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00548236, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1013.832713511331, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(184926.32981258637, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 207 da planilha registrada e conferida: BUY BTCUSDT.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.00582 a 160300, taxa 5.82e-06 BTC, em 2021-06-25 16:22:08 (linha 208 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 160300, volume 932.9459999999999; BRL estoque 0.02911781, custo 0.03361929887159931, preço médio 1.154595722398055, BTC estoque 0.01129654, custo 2091.0081743375804, preço médio 185101.6483221925 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-25 16:22:08', 'BTCBRL', 'BUY',
        '160300', '0.00582', '5.82e-06',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(160300.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(932.9459999999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.02911781, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.03361929887159931, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.154595722398055, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.01129654, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(2091.0081743375804, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(185101.6483221925, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 208 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY BTCUSDT qtt 0.002733 a 31500, taxa 2.73e-06 BTC, em 2021-06-25 18:03:36 (linha 209 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 155547, volume 425.109951; USDT estoque 32.3753759, custo 189.07968229487483, preço médio 5.840231257202942, BTC estoque 0.01402681, custo 2593.790763154553, preço médio 184916.6534054823 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-25 18:03:36', 'BTCUSDT', 'BUY',
        '31500', '0.002733', '2.73e-06',
        'BTC', '4.938', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(155547.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(425.109951, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(32.3753759, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(189.07968229487483, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.840231257202942, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.01402681, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(2593.790763154553, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(184916.6534054823, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 209 da planilha registrada e conferida: BUY BTCUSDT.')
    # <ACTION> Registrar BUY BNBBTC qtt 0.06 a 0.00831, taxa 4.5e-05 BNB, em 2021-06-27 10:25:00 (linha 210 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1246.5, volume 74.78999999999999; BTC estoque 0.01352821, custo 2501.5913197665795, preço médio 184916.65340548227, BNB estoque 0.0982955, custo 149.40614555923648, preço médio 1519.9693328711537 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-27 10:25:00', 'BNBBTC', 'BUY',
        '0.00831', '0.06', '4.5e-05',
        'BNB', '150000', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1246.5, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(74.78999999999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.01352821, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(2501.5913197665795, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(184916.65340548227, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.0982955, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(149.40614555923648, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1519.9693328711537, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 210 da planilha registrada e conferida: BUY BNBBTC.')
    # <ACTION> Registrar SELL BTCUSDT qtt 0.000342 a 34293.18, taxa 3.089e-05 BNB, em 2021-06-27 17:15:19 (linha 211 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 169408.3, volume -57.9376386; USDT estoque 44.10364346, custo 252.3211777595498, preço médio 5.721095990366275, BTC estoque 0.01318621, custo 2438.3498243019044, preço médio 184916.65340548227, BNB estoque 0.09826461, custo 149.40614555923648, preço médio 1520.4471432719927 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-27 17:15:19', 'BTCUSDT', 'SELL',
        '34293.18', '0.000342', '3.089e-05',
        'BNB', '4.94', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(169408.3, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(57.9376386, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(44.10364346, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(252.3211777595498, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.721095990366275, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.01318621, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(2438.3498243019044, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(184916.65340548227, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.09826461, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(149.40614555923648, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1520.4471432719927, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 211 da planilha registrada e conferida: SELL BTCUSDT.')
    # <ACTION> Registrar SELL BNBBTC qtt 0.03 a 0.008626, taxa 2.264e-05 BNB, em 2021-06-29 04:55:22 (linha 212 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1493.79, volume -44.8137; BTC estoque 0.01344499, custo 2483.9976615233877, preço médio 184752.65965414533, BNB estoque 0.06824197, custo 103.75830833775302, preço médio 1520.4471432719927 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-29 04:55:22', 'BNBBTC', 'SELL',
        '0.008626', '0.03', '2.264e-05',
        'BNB', '173174', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1493.79, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(44.8137, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.01344499, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(2483.9976615233877, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(184752.65965414533, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.06824197, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(103.75830833775302, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1520.4471432719927, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 212 da planilha registrada e conferida: SELL BNBBTC.')
    # <ACTION> Registrar BUY BTCUSDT qtt 0.000346 a 33162.02, taxa 3.065e-05 BNB, em 2021-07-01 03:45:24 (linha 213 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 166639.15, volume 57.657145899999996; USDT estoque 32.62958454, custo 186.67698527911142, preço médio 5.721095990366275, BTC estoque 0.01379099, custo 2549.641854003826, preço médio 184877.36224910803, BNB estoque 0.06821132, custo 103.75830833775302, preço médio 1521.130339330085 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-07-01 03:45:24', 'BTCUSDT', 'BUY',
        '33162.02', '0.000346', '3.065e-05',
        'BNB', '5.025', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(166639.15, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(57.657145899999996, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(32.62958454, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(186.67698527911142, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.721095990366275, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.01379099, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(2549.641854003826, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(184877.36224910803, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.06821132, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(103.75830833775302, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1521.130339330085, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 213 da planilha registrada e conferida: BUY BTCUSDT.')
    # <ACTION> Registrar BUY BTCUSDT qtt 0.000324 a 32562.02, taxa 2.495e-05 BNB, em 2021-07-08 01:41:18 (linha 214 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 172155.39, volume 55.77834636000001; USDT estoque 22.07949006, custo 126.31888205159802, preço médio 5.721095990366274, BTC estoque 0.01411499, custo 2609.9999572313395, preço médio 184909.7985355526, BNB estoque 0.06818637, custo 103.75830833775302, preço médio 1521.6869344672994 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-07-08 01:41:18', 'BTCUSDT', 'BUY',
        '32562.02', '0.000324', '2.495e-05',
        'BNB', '5.287', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(172155.39, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(55.77834636000001, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(22.07949006, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(126.31888205159802, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.721095990366274, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.01411499, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(2609.9999572313395, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(184909.7985355526, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.06818637, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(103.75830833775302, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1521.6869344672994, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 214 da planilha registrada e conferida: BUY BTCUSDT.')
    # <ACTION> Registrar SELL BTCUSDT qtt 0.000345 a 32000, taxa 2.802e-05 BNB, em 2021-07-13 21:24:21 (linha 215 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 167040, volume -57.6288; USDT estoque 33.11949006, custo 190.11276254636363, preço médio 5.74020802258583, BTC estoque 0.01376999, custo 2546.206076736574, preço médio 184909.7985355526, BNB estoque 0.06815835, custo 103.75830833775302, preço médio 1522.3125022503186 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-07-13 21:24:21', 'BTCUSDT', 'SELL',
        '32000', '0.000345', '2.802e-05',
        'BNB', '5.22', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(167040.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(57.6288, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(33.11949006, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(190.11276254636363, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.74020802258583, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.01376999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(2546.206076736574, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(184909.7985355526, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.06815835, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(103.75830833775302, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1522.3125022503186, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 215 da planilha registrada e conferida: SELL BTCUSDT.')
    # <ACTION> Registrar SELL BTCUSDT qtt 0.009446 a 31900.56, taxa 0.00072218 BNB, em 2021-07-15 08:08:04 (linha 216 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 163841.27, volume -1547.6446364199999; USDT estoque 334.45217982, custo 1936.7707195131934, preço médio 5.790874858568872, BTC estoque 0.00432399, custo 799.5481197697441, preço médio 184909.7985355526, BNB estoque 0.06743617, custo 103.75830833775302, preço médio 1538.6150835338515 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-07-15 08:08:04', 'BTCUSDT', 'SELL',
        '31900.56', '0.009446', '0.00072218',
        'BNB', '5.136', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(163841.27, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1547.6446364199999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(334.45217982, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(1936.7707195131934, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.790874858568872, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00432399, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(799.5481197697441, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(184909.7985355526, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.06743617, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(103.75830833775302, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1538.6150835338515, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 216 da planilha registrada e conferida: SELL BTCUSDT.')
    # <ACTION> Registrar SELL BTCUSDT qtt 0.001567 a 31900.56, taxa 0.00011979 BNB, em 2021-07-15 08:08:04 (linha 217 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 163841.27, volume -256.73927009; USDT estoque 384.44035734, custo 2226.5243738184045, preço médio 5.791598960171762, BTC estoque 0.00275699, custo 509.7944654645332, preço médio 184909.7985355526, BNB estoque 0.06731638, custo 103.75830833775302, preço médio 1541.3530605441504 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-07-15 08:08:04', 'BTCUSDT', 'SELL',
        '31900.56', '0.001567', '0.00011979',
        'BNB', '5.136', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(163841.27, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(256.73927009, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(384.44035734, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(2226.5243738184045, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.791598960171762, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00275699, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(509.7944654645332, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(184909.7985355526, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.06731638, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(103.75830833775302, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1541.3530605441504, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 217 da planilha registrada e conferida: SELL BTCUSDT.')
    # <ACTION> Registrar SELL BTCUSDT qtt 0.002753 a 31000, taxa 0.00022698 BNB, em 2021-07-19 18:16:28 (linha 218 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 161200, volume -443.7836; USDT estoque 469.78335734, custo 2735.5810491867805, preço médio 5.823069307257168, BTC estoque 3.99e-06, custo 0.7377900961568571, preço médio 184909.79853555316, BNB estoque 0.0670894, custo 103.75830833775302, preço médio 1546.5678384029823 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-07-19 18:16:28', 'BTCUSDT', 'SELL',
        '31000', '0.002753', '0.00022698',
        'BNB', '5.2', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(161200.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(443.7836, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(469.78335734, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(2735.5810491867805, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.823069307257168, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(3.99e-06, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(0.7377900961568571, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(184909.79853555316, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.0670894, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(103.75830833775302, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1546.5678384029823, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 218 da planilha registrada e conferida: SELL BTCUSDT.')
    # <ACTION> Registrar SELL USDTBRL qtt 40 a 5.209, taxa 9.05e-05 BNB, em 2021-07-31 13:48:30 (linha 219 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.2, volume -208; BRL estoque 208.38911781, custo 232.95639158915833, preço médio 1.1178913469059248, USDT estoque 429.78335734, custo 2502.6582768964936, preço médio 5.8230693072571675, BNB estoque 0.0669989, custo 103.75830833775302, preço médio 1548.6568934378479 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-07-31 13:48:30', 'USDTBRL', 'SELL',
        '5.209', '40', '9.05e-05',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.2, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(208.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(208.38911781, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(232.95639158915833, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.1178913469059248, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(429.78335734, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(2502.6582768964936, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.8230693072571675, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.0669989, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(103.75830833775302, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1548.6568934378479, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 219 da planilha registrada e conferida: SELL USDTBRL.')
    # <ACTION> Registrar SELL USDTBRL qtt 58.07 a 5.209, taxa 0.00013138 BNB, em 2021-07-31 13:48:33 (linha 220 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.2, volume -301.964; BRL estoque 510.87574781, custo 571.1020262615821, preço médio 1.1178883098478591, USDT estoque 371.71335734, custo 2164.51264222407, preço médio 5.823069307257168, BNB estoque 0.06686752, custo 103.75830833775302, preço médio 1551.6996643176392 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-07-31 13:48:33', 'USDTBRL', 'SELL',
        '5.209', '58.07', '0.00013138',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.2, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(301.964, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(510.87574781, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(571.1020262615821, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.1178883098478591, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(371.71335734, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(2164.51264222407, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.823069307257168, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.06686752, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(103.75830833775302, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1551.6996643176392, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 220 da planilha registrada e conferida: SELL USDTBRL.')
    # <ACTION> Registrar SELL USDTBRL qtt 2 a 5.209, taxa 4.52e-06 BNB, em 2021-07-31 13:48:33 (linha 221 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.2, volume -10.4; BRL estoque 521.29374781, custo 582.7481648760964, preço médio 1.11788826803366, USDT estoque 369.71335734, custo 2152.866503609556, preço médio 5.823069307257168, BNB estoque 0.066863, custo 103.75830833775302, preço médio 1551.8045606352246 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-07-31 13:48:33', 'USDTBRL', 'SELL',
        '5.209', '2', '4.52e-06',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.2, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(10.4, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(521.29374781, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(582.7481648760964, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.11788826803366, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(369.71335734, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(2152.866503609556, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.823069307257168, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.066863, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(103.75830833775302, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1551.8045606352246, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 221 da planilha registrada e conferida: SELL USDTBRL.')
    # <ACTION> Registrar SELL USDTBRL qtt 52.06 a 5.209, taxa 0.00011778 BNB, em 2021-07-31 13:48:36 (linha 222 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.2, volume -270.71200000000005; BRL estoque 792.47428781, custo 885.8971530119047, preço médio 1.1178875663714951, USDT estoque 317.65335734, custo 1849.7175154737477, preço médio 5.823069307257168, BNB estoque 0.06674522, custo 103.75830833775302, preço médio 1554.5429071587903 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-07-31 13:48:36', 'USDTBRL', 'SELL',
        '5.209', '52.06', '0.00011778',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.2, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(270.71200000000005, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(792.47428781, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(885.8971530119047, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.1178875663714951, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(317.65335734, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(1849.7175154737477, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.823069307257168, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.06674522, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(103.75830833775302, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1554.5429071587903, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 222 da planilha registrada e conferida: SELL USDTBRL.')
    # <ACTION> Registrar SEND BRL qtt 784.94 a 1, taxa 0 BNB, em 2021-07-31 16:49:58 (linha 223 da planilha) </ACTION>
    # <RESULT> resultado -92.53, cotação BRL 1, volume -784.94; BRL estoque 7.5342878, custo 8.422486653084547, preço médio 1.1178875663715084 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-07-31 16:49:58', 'BRL', 'SEND',
        '1', '784.94', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(-92.53, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(784.94, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(7.5342878, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(8.422486653084547, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.1178875663715084, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 223 da planilha registrada e conferida: SEND BRL.')
    # <ACTION> Registrar SELL USDTBRL qtt 11.9 a 5.213, taxa 2.608e-05 BNB, em 2021-08-01 15:05:36 (linha 224 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.21, volume -61.999; BRL estoque 69.5689878, custo 77.71701140944505, preço médio 1.1171214914448568, USDT estoque 305.75335734, custo 1780.4229907173872, preço médio 5.823069307257168, BNB estoque 0.06671914, custo 103.75830833775302, preço médio 1555.150566055753 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-08-01 15:05:36', 'USDTBRL', 'SELL',
        '5.213', '11.9', '2.608e-05',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.21, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(61.999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(69.5689878, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(77.71701140944505, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.1171214914448568, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(305.75335734, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(1780.4229907173872, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.823069307257168, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.06671914, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(103.75830833775302, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1555.150566055753, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 224 da planilha registrada e conferida: SELL USDTBRL.')
    # <ACTION> Registrar SEND BRL qtt 69.5 a 1, taxa 0 BNB, em 2021-08-01 18:06:21 (linha 225 da planilha) </ACTION>
    # <RESULT> resultado -8.19, cotação BRL 1, volume -69.5; BRL estoque 0.0689878, custo 0.077067754027496, preço médio 1.117121491444806 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-08-01 18:06:21', 'BRL', 'SEND',
        '1', '69.5', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(-8.19, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(69.5, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.0689878, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.077067754027496, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.117121491444806, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 225 da planilha registrada e conferida: SEND BRL.')
    # <ACTION> Registrar SELL USDTBRL qtt 40.69 a 5.213, taxa 9.103e-05 BNB, em 2021-08-02 11:33:25 (linha 226 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 5.21, volume -211.99489999999997; BRL estoque 212.1859578, custo 237.01775786632166, preço médio 1.117028479753252, USDT estoque 265.06335734, custo 1543.482300605093, preço médio 5.823069307257168, BNB estoque 0.06662811, custo 103.75830833775302, preço médio 1557.2752752217198 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-08-02 11:33:25', 'USDTBRL', 'SELL',
        '5.213', '40.69', '9.103e-05',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(5.21, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(211.99489999999997, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(212.1859578, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(237.01775786632166, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.117028479753252, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(265.06335734, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(1543.482300605093, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.823069307257168, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.06662811, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(103.75830833775302, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1557.2752752217198, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 226 da planilha registrada e conferida: SELL USDTBRL.')
    # <ACTION> Registrar SEND BRL qtt 210 a 1, taxa 0 BNB, em 2021-08-02 14:34:22 (linha 227 da planilha) </ACTION>
    # <RESULT> resultado -24.59, cotação BRL 1, volume -210; BRL estoque 2.1859578, custo 2.4417771181387593, preço médio 1.1170284797532501 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-08-02 14:34:22', 'BRL', 'SEND',
        '1', '210', '0',
        'BNB', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(-24.59, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(210.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(2.1859578, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(2.4417771181387593, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.1170284797532501, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 227 da planilha registrada e conferida: SEND BRL.')
    # <ACTION> Registrar BUY BTCUSDT qtt 0.00303 a 48164.37, taxa 0.00022715 BNB, em 2021-08-29 03:39:53 (linha 228 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 252718.44, volume 765.7368732; USDT estoque 119.12531624, custo 693.674972714448, preço médio 5.823069307257169, BTC estoque 0.00303399, custo 850.5451179868019, preço médio 280338.8007168125, BNB estoque 0.06640096, custo 103.75830833775302, preço médio 1562.6025337247086 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-08-29 03:39:53', 'BTCUSDT', 'BUY',
        '48164.37', '0.00303', '0.00022715',
        'BNB', '5.247', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(252718.44, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(765.7368732, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(119.12531624, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(693.674972714448, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.823069307257169, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00303399, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(850.5451179868019, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(280338.8007168125, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.06640096, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(103.75830833775302, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1562.6025337247086, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 228 da planilha registrada e conferida: BUY BTCUSDT.')
    # <ACTION> Registrar BUY BTCUSDT qtt 0.00127 a 46764.37, taxa 9.772e-05 BNB, em 2021-08-31 00:27:46 (linha 229 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 245232.35, volume 311.4450845; USDT estoque 59.73456634, custo 347.83851983677124, preço médio 5.823069307257169, BTC estoque 0.00430399, custo 1196.3815708644786, preço médio 277970.3416746969, BNB estoque 0.06630324, custo 103.75830833775302, preço médio 1564.9055511880417 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-08-31 00:27:46', 'BTCUSDT', 'BUY',
        '46764.37', '0.00127', '9.772e-05',
        'BNB', '5.244', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(245232.35, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(311.4450845, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(59.73456634, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(347.83851983677124, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(5.823069307257169, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00430399, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(1196.3815708644786, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(277970.3416746969, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BNB', 0.0) == pytest.approx(0.06630324, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BNB'] == pytest.approx(103.75830833775302, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BNB'] == pytest.approx(1564.9055511880417, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 229 da planilha registrada e conferida: BUY BTCUSDT.')
    # <ACTION> Voltar a RegistrosCripto e conferir cada linha da tabela de operações </ACTION>
    # <RESULT> Cada linha da UI é a operação correspondente da planilha, sem popup de erro </RESULT>
    estado = crud.finalizar_sequencia_especifica(harness, restaurar)
    assert estado["linhas"] == esperado_ui[::-1], f"Linhas da tabela de operações: esperado {len(esperado_ui)} linhas da planilha em ordem inversa, observado {len(estado['linhas'])} linhas"
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    logger.info('[OK] Cada linha da UI é a operação correspondente da planilha, sem popup de erro.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_sequencia_especifica_2(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: registrar as 10 operações (drops de BAT, ADA e BCH)
    pela UI, conferindo cada operação no Refinado contra a
    planilha de referência. Usuário insere data (UTC-3),
    par, tipo, preço, quantidade, taxa e moeda da taxa;
    harness insere conversão e observação.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.
    - Tolerâncias de arredondamento da planilha: relativa
      de 2e-4, resultado com mínimo de R$ 0,15 e custo com
      mínimo de R$ 0,02. Preço médio esperado zero (estoque
      residual ~0) não é conferido.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Registrar DROP BAT qtt 0.25 a 4.23181 em 2021-03-09 06:38:00: resultado 0.
    2. Registrar BUY ADABAT qtt 0.177255 a 1.41039669 em 2021-03-11 17:17:00: resultado 0.
    3. Registrar SELL ADABRL qtt 0.177255 a 6.19779 em 2021-03-13 10:05:00: resultado 0.
    4. Registrar BUY ADABRL qtt 0.169203 a 6.44195703 em 2021-03-13 10:09:00: resultado 0.
    5. Registrar BUY BCHADA qtt 0.0003294 a 513.66608622 em 2021-03-13 10:13:00: resultado 0.
    6. Registrar BUY ADABCH qtt 0.158751 a 0.00207493 em 2021-03-13 10:21:00: resultado 0.
    7. Registrar DROP BAT qtt 0.44 a 6.92716 em 2021-04-08 08:54:00: resultado 0.
    8. Registrar DROP BAT qtt 0.25 a 7.2884 em 2021-05-09 14:50:00: resultado 0.
    9. Registrar DROP BAT qtt 0.25 a 3.5 em 2021-06-09 19:56:00: resultado 0.
    10. Registrar DROP BAT qtt 0.25 a 3.54 em 2021-06-10 02:04:00: resultado 0.
    11. Voltar a RegistrosCripto: cada linha da tabela da UI é a operação correspondente.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    esperado_ui = []
    restaurar = crud.preparar_sequencia_especifica(harness, ['BRL', 'USDT', 'BTC', 'ETH', 'ADA', 'BAT', 'BCH'])
    # <ACTION> Registrar DROP BAT qtt 0.25 a 4.23181, taxa 0 BAT, em 2021-03-09 06:38:00 (linha 3 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 4.23, volume 1.0575; BAT estoque 0.25, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-09 06:38:00', 'BAT', 'DROP',
        '4.23181', '0.25', '0',
        'BAT', '1', 'BRAVE')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(4.23, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1.0575, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BAT', 0.0) == pytest.approx(0.25, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BAT'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 3 da planilha registrada e conferida: DROP BAT.')
    # <ACTION> Registrar BUY ADABAT qtt 0.177255 a 1.41039669, taxa 1.3e-07 BAT, em 2021-03-11 17:17:00 (linha 4 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 6.37, volume 1.12911435; ADA estoque 0.177255, custo 0, preço médio 0, BAT estoque 0, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-11 17:17:00', 'ADABAT', 'BUY',
        '1.41039669', '0.177255', '1.3e-07',
        'BAT', '4.5192', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(6.37, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1.12911435, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ADA', 0.0) == pytest.approx(0.177255, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ADA'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert estoque_ui.get('BAT', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BAT'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 4 da planilha registrada e conferida: BUY ADABAT.')
    # <ACTION> Registrar SELL ADABRL qtt 0.177255 a 6.19779, taxa 0 BRL, em 2021-03-13 10:05:00 (linha 5 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 6.19, volume -1.0972084500000001; BRL estoque 1.09858926, custo 0, preço médio 0, ADA estoque 0, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-13 10:05:00', 'ADABRL', 'SELL',
        '6.19779', '0.177255', '0',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(6.19, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1.0972084500000001, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(1.09858926, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert estoque_ui.get('ADA', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ADA'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 5 da planilha registrada e conferida: SELL ADABRL.')
    # <ACTION> Registrar BUY ADABRL qtt 0.169203 a 6.44195703, taxa 0 BRL, em 2021-03-13 10:09:00 (linha 6 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 6.44, volume 1.08966732; BRL estoque 0.0085908, custo 0, preço médio 0, ADA estoque 0.169203, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-13 10:09:00', 'ADABRL', 'BUY',
        '6.44195703', '0.169203', '0',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(6.44, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1.08966732, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.0085908, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert estoque_ui.get('ADA', 0.0) == pytest.approx(0.169203, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ADA'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 6 da planilha registrada e conferida: BUY ADABRL.')
    # <ACTION> Registrar BUY BCHADA qtt 0.0003294 a 513.66608622, taxa 1.39e-06 ADA, em 2021-03-13 10:13:00 (linha 7 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 3308, volume 1.0896552; ADA estoque 0, custo 0, preço médio 0, BCH estoque 0.0003294, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-13 10:13:00', 'BCHADA', 'BUY',
        '513.66608622', '0.0003294', '1.39e-06',
        'ADA', '6.44', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(3308.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1.0896552, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ADA', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ADA'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert estoque_ui.get('BCH', 0.0) == pytest.approx(0.0003294, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BCH'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 7 da planilha registrada e conferida: BUY BCHADA.')
    # <ACTION> Registrar BUY ADABCH qtt 0.158751 a 0.00207493, taxa 0 BCH, em 2021-03-13 10:21:00 (linha 8 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 6.86, volume 1.08903186; ADA estoque 0.158751, custo 0, preço médio 0, BCH estoque 0, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-13 10:21:00', 'ADABCH', 'BUY',
        '0.00207493', '0.158751', '0',
        'BCH', '3308.01', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(6.86, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1.08903186, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ADA', 0.0) == pytest.approx(0.158751, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ADA'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert estoque_ui.get('BCH', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BCH'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 8 da planilha registrada e conferida: BUY ADABCH.')
    # <ACTION> Registrar DROP BAT qtt 0.44 a 6.92716, taxa 0 BAT, em 2021-04-08 08:54:00 (linha 9 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 6.92, volume 3.0448; BAT estoque 0.44, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-04-08 08:54:00', 'BAT', 'DROP',
        '6.92716', '0.44', '0',
        'BAT', '1', 'BRAVE')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(6.92, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(3.0448, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BAT', 0.0) == pytest.approx(0.44, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BAT'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 9 da planilha registrada e conferida: DROP BAT.')
    # <ACTION> Registrar DROP BAT qtt 0.25 a 7.2884, taxa 0 BAT, em 2021-05-09 14:50:00 (linha 10 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 7.28, volume 1.82; BAT estoque 0.69, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-05-09 14:50:00', 'BAT', 'DROP',
        '7.2884', '0.25', '0',
        'BAT', '1', 'BRAVE')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(7.28, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(1.82, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BAT', 0.0) == pytest.approx(0.69, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BAT'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 10 da planilha registrada e conferida: DROP BAT.')
    # <ACTION> Registrar DROP BAT qtt 0.25 a 3.5, taxa 0 BAT, em 2021-06-09 19:56:00 (linha 11 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 3.5, volume 0.875; BAT estoque 0.94, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-09 19:56:00', 'BAT', 'DROP',
        '3.5', '0.25', '0',
        'BAT', '1', 'BRAVE')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(3.5, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.875, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BAT', 0.0) == pytest.approx(0.94, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BAT'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 11 da planilha registrada e conferida: DROP BAT.')
    # <ACTION> Registrar DROP BAT qtt 0.25 a 3.54, taxa 0 BAT, em 2021-06-10 02:04:00 (linha 12 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 3.54, volume 0.885; BAT estoque 1.19, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-06-10 02:04:00', 'BAT', 'DROP',
        '3.54', '0.25', '0',
        'BAT', '1', 'BRAVE')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(3.54, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(0.885, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BAT', 0.0) == pytest.approx(1.19, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BAT'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 12 da planilha registrada e conferida: DROP BAT.')
    # <ACTION> Voltar a RegistrosCripto e conferir cada linha da tabela de operações </ACTION>
    # <RESULT> Cada linha da UI é a operação correspondente da planilha, sem popup de erro </RESULT>
    estado = crud.finalizar_sequencia_especifica(harness, restaurar)
    assert estado["linhas"] == esperado_ui[::-1], f"Linhas da tabela de operações: esperado {len(esperado_ui)} linhas da planilha em ordem inversa, observado {len(estado['linhas'])} linhas"
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    logger.info('[OK] Cada linha da UI é a operação correspondente da planilha, sem popup de erro.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_cripto_sequencia_especifica_3(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: registrar as 25 operações (BCH, DOT, ETC, IOTA, DCR, LINK, ETH e BTC)
    pela UI, conferindo cada operação no Refinado contra a
    planilha de referência. Usuário insere data (UTC-3),
    par, tipo, preço, quantidade, taxa e moeda da taxa;
    harness insere conversão e observação.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de criptomoedas registrada, moeda corrente BRL.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.
    - Tolerâncias de arredondamento da planilha: relativa
      de 2e-4, resultado com mínimo de R$ 0,15 e custo com
      mínimo de R$ 0,02. Preço médio esperado zero (estoque
      residual ~0) não é conferido.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.

    Main test steps:
    1. Registrar RECEIVE BRL qtt 66 a 1 em 2021-02-07 16:10:17: resultado 0.
    2. Registrar BUY BCHBRL qtt 0.01083565 a 2436.4 em 2021-02-07 16:37:10: resultado 0.
    3. Registrar BUY DOTBRL qtt 0.369 a 107.3171 em 2021-02-07 16:39:00: resultado 0.
    4. Registrar RECEIVE BRL qtt 400 a 1 em 2021-02-14 12:11:19: resultado 0.
    5. Registrar BUY ETCBRL qtt 0.6767 a 88.6656 em 2021-02-14 12:20:43: resultado 0.
    6. Registrar SELL ETCBRL qtt 0.6733 a 86.4993 em 2021-02-14 12:35:04: resultado 0.
    7. Registrar DROP BTC qtt 2.604e-05 a 268449 em 2021-02-14 12:43:28: resultado 0.
    8. Registrar BUY BTCBRL qtt 0.00037251 a 268449.17 em 2021-02-14 12:43:28: resultado 0.
    9. Registrar BUY IOTABRL qtt 7.6246 a 6.5577 em 2021-02-14 12:50:12: resultado 0.
    10. Registrar BUY ETHBRL qtt 0.01002745 a 9972.63 em 2021-02-14 12:50:27: resultado 0.
    11. Registrar BUY BCHBRL qtt 0.02693363 a 3712.83 em 2021-02-14 12:51:48: resultado 0.
    12. Registrar BUY DCRBRL qtt 0.0777 a 616.3449 em 2021-02-14 12:55:47: resultado 0.
    13. Registrar SELL DCRBRL qtt 0.0773 a 844.6313 em 2021-02-22 14:51:36: resultado 0.
    14. Registrar SELL IOTABRL qtt 7.5864 a 7.114 em 2021-02-22 14:52:31: resultado 0.
    15. Registrar BUY IOTABTC qtt 16.42 a 2.41502e-05 em 2021-02-22 14:53:29: resultado 0.
    16. Registrar SELL IOTABRL qtt 16.3379 a 7.1025 em 2021-02-22 14:53:45: resultado 0.
    17. Registrar SEND BRL qtt 221.75 a 1 em 2021-02-22 15:05:49: resultado 20.96.
    18. Registrar SELL BCHBRL qtt 0.01 a 3400 em 2021-02-22 15:44:55: resultado 0.
    19. Registrar BUY LINKBRL qtt 0.2422 a 139.9257 em 2021-02-23 09:33:36: resultado 0.
    20. Registrar SELL LINKUSDT qtt 0.24 a 28.1376 em 2021-03-12 11:55:40: resultado 0.
    21. Registrar SELL DOTBRL qtt 0.3671 a 198.4472895668755 em 2021-03-12 11:58:21: resultado 0.
    22. Registrar SELL BCHBRL qtt 0.02758043 a 2954.99381264179 em 2021-03-12 12:09:46: resultado 0.
    23. Registrar BUY ETHUSDT qtt 0.0038 a 1761.53 em 2021-03-12 12:18:49: resultado 0.
    24. Registrar SELL ETHBRL qtt 0.01375831 a 9812.251650093653 em 2021-03-12 12:19:36: resultado 0.
    25. Registrar SEND BRL qtt 274.98 a 1 em 2021-03-12 12:21:06: resultado 7.29.
    26. Voltar a RegistrosCripto: cada linha da tabela da UI é a operação correspondente.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    esperado_ui = []
    restaurar = crud.preparar_sequencia_especifica(harness, ['BRL', 'USDT', 'BTC', 'ETH', 'BCH', 'DOT', 'ETC', 'IOTA', 'DCR', 'LINK'])
    # <ACTION> Registrar RECEIVE BRL qtt 66 a 1, taxa 0 BRL, em 2021-02-07 16:10:17 (linha 3 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1, volume 66; BRL estoque 66, custo 66, preço médio 1 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-07 16:10:17', 'BRL', 'RECEIVE',
        '1', '66', '0',
        'BRL', '1', 'Depósito')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(66.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(66.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(66.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 3 da planilha registrada e conferida: RECEIVE BRL.')
    # <ACTION> Registrar BUY BCHBRL qtt 0.01083565 a 2436.4, taxa 5.418e-05 BCH, em 2021-02-07 16:37:10 (linha 4 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 2436.4, volume 26.39997766; BRL estoque 39.60002234, custo 39.60002234, preço médio 1, BCH estoque 0.01078147, custo 26.399977659999998, preço médio 2448.643613533219 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-07 16:37:10', 'BCHBRL', 'BUY',
        '2436.4', '0.01083565', '5.418e-05',
        'BCH', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(2436.4, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(26.39997766, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(39.60002234, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(39.60002234, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BCH', 0.0) == pytest.approx(0.01078147, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BCH'] == pytest.approx(26.399977659999998, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BCH'] == pytest.approx(2448.643613533219, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 4 da planilha registrada e conferida: BUY BCHBRL.')
    # <ACTION> Registrar BUY DOTBRL qtt 0.369 a 107.3171, taxa 0.001845 DOT, em 2021-02-07 16:39:00 (linha 5 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 107.31, volume 39.59739; BRL estoque 1.244e-05, custo 1.2439999999003248e-05, preço médio 0.9999999999198753, DOT estoque 0.367155, custo 39.6000099, preço médio 107.85638190954775 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-07 16:39:00', 'DOTBRL', 'BUY',
        '107.3171', '0.369', '0.001845',
        'DOT', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(107.31, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(39.59739, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(1.244e-05, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(1.2439999999003248e-05, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9999999999198753, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('DOT', 0.0) == pytest.approx(0.367155, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨DOT'] == pytest.approx(39.6000099, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨DOT'] == pytest.approx(107.85638190954775, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 5 da planilha registrada e conferida: BUY DOTBRL.')
    # <ACTION> Registrar RECEIVE BRL qtt 400 a 1, taxa 0 BRL, em 2021-02-14 12:11:19 (linha 6 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 1, volume 400; BRL estoque 400.00001244, custo 400.00001244, preço médio 1 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-14 12:11:19', 'BRL', 'RECEIVE',
        '1', '400', '0',
        'BRL', '1', 'Depósito')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(400.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(400.00001244, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(400.00001244, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 6 da planilha registrada e conferida: RECEIVE BRL.')
    # <ACTION> Registrar BUY ETCBRL qtt 0.6767 a 88.6656, taxa 0.0033835 ETC, em 2021-02-14 12:20:43 (linha 7 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 88.66, volume 59.996221999999996; BRL estoque 340.00000092, custo 340.00000092, preço médio 1, ETC estoque 0.6733165, custo 60.00001151999998, preço médio 89.11115577889444 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-14 12:20:43', 'ETCBRL', 'BUY',
        '88.6656', '0.6767', '0.0033835',
        'ETC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(88.66, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(59.996221999999996, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(340.00000092, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(340.00000092, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ETC', 0.0) == pytest.approx(0.6733165, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ETC'] == pytest.approx(60.00001151999998, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨ETC'] == pytest.approx(89.11115577889444, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 7 da planilha registrada e conferida: BUY ETCBRL.')
    # <ACTION> Registrar SELL ETCBRL qtt 0.6733 a 86.4993, taxa 0.3 BRL, em 2021-02-14 12:35:04 (linha 8 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 86.49, volume -58.233717; BRL estoque 397.93997961, custo 399.99854299704117, preço médio 1.0051730499384823, ETC estoque 1.649e-05, custo 0.001469442958800471, preço médio 89.11115577928872 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-14 12:35:04', 'ETCBRL', 'SELL',
        '86.4993', '0.6733', '0.3',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(86.49, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(58.233717, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(397.93997961, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(399.99854299704117, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0051730499384823, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ETC', 0.0) == pytest.approx(1.649e-05, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ETC'] == pytest.approx(0.001469442958800471, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨ETC'] == pytest.approx(89.11115577928872, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 8 da planilha registrada e conferida: SELL ETCBRL.')
    # <ACTION> Registrar DROP BTC qtt 2.604e-05 a 268449, taxa 0 BTC, em 2021-02-14 12:43:28 (linha 9 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 268449, volume -6.99041196; BTC estoque 2.604e-05, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-14 12:43:28', 'BTC', 'DROP',
        '268449', '2.604e-05', '0',
        'BTC', '1', 'Valor que brotou!')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(268449.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(6.99041196, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(2.604e-05, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 9 da planilha registrada e conferida: DROP BTC.')
    # <ACTION> Registrar BUY BTCBRL qtt 0.00037251 a 268449.17, taxa 1.87e-06 BTC, em 2021-02-14 12:43:28 (linha 10 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 268449.17, volume 100.0000003167; BRL estoque 297.93997929, custo 299.48123768153755, preço médio 1.0051730499384823, BTC estoque 0.00039668, custo 100.51730531550363, preço médio 253396.4538557619 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-14 12:43:28', 'BTCBRL', 'BUY',
        '268449.17', '0.00037251', '1.87e-06',
        'BTC', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(268449.17, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(100.0000003167, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(297.93997929, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(299.48123768153755, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0051730499384823, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(0.00039668, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(100.51730531550363, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(253396.4538557619, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 10 da planilha registrada e conferida: BUY BTCBRL.')
    # <ACTION> Registrar BUY IOTABRL qtt 7.6246 a 6.5577, taxa 0.038123 IOTA, em 2021-02-14 12:50:12 (linha 11 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 6.55, volume 49.94113; BRL estoque 247.94013987, custo 249.2227465953018, preço médio 1.0051730499384823, IOTA estoque 7.586477, custo 50.25849108623576, preço médio 6.624747044805614 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-14 12:50:12', 'IOTABRL', 'BUY',
        '6.5577', '7.6246', '0.038123',
        'IOTA', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(6.55, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(49.94113, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(247.94013987, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(249.2227465953018, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0051730499384823, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('IOTA', 0.0) == pytest.approx(7.586477, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨IOTA'] == pytest.approx(50.25849108623576, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨IOTA'] == pytest.approx(6.624747044805614, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 11 da planilha registrada e conferida: BUY IOTABRL.')
    # <ACTION> Registrar BUY ETHBRL qtt 0.01002745 a 9972.63, taxa 5.014e-05 ETH, em 2021-02-14 12:50:27 (linha 12 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 9972.63, volume 100.00004869349999; BRL estoque 147.94009117, custo 148.705392649526, preço médio 1.005173049938482, ETH estoque 0.00997731, custo 100.51735394577578, preço médio 10074.594649838062 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-14 12:50:27', 'ETHBRL', 'BUY',
        '9972.63', '0.01002745', '5.014e-05',
        'ETH', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(9972.63, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(100.00004869349999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(147.94009117, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(148.705392649526, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.005173049938482, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ETH', 0.0) == pytest.approx(0.00997731, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ETH'] == pytest.approx(100.51735394577578, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨ETH'] == pytest.approx(10074.594649838062, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 12 da planilha registrada e conferida: BUY ETHBRL.')
    # <ACTION> Registrar BUY BCHBRL qtt 0.02693363 a 3712.83, taxa 0.00013467 BCH, em 2021-02-14 12:51:48 (linha 13 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 3712.83, volume 99.9999894729; BRL estoque 47.94010169, custo 48.18809823009829, preço médio 1.0051730499384823, BCH estoque 0.03758043, custo 126.9172720794277, preço médio 3377.2171334768577 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-14 12:51:48', 'BCHBRL', 'BUY',
        '3712.83', '0.02693363', '0.00013467',
        'BCH', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(3712.83, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(99.9999894729, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(47.94010169, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(48.18809823009829, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0051730499384823, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BCH', 0.0) == pytest.approx(0.03758043, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BCH'] == pytest.approx(126.9172720794277, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BCH'] == pytest.approx(3377.2171334768577, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 13 da planilha registrada e conferida: BUY BCHBRL.')
    # <ACTION> Registrar BUY DCRBRL qtt 0.0777 a 616.3449, taxa 0.0003885 DCR, em 2021-02-14 12:55:47 (linha 14 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 616.34, volume 47.889618000000006; BRL estoque 0.05010295, custo 0.05036213506242149, preço médio 1.0051730499386062, DCR estoque 0.0773115, custo 48.13773609503587, preço médio 622.6465156546681 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-14 12:55:47', 'DCRBRL', 'BUY',
        '616.3449', '0.0777', '0.0003885',
        'DCR', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(616.34, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(47.889618000000006, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.05010295, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.05036213506242149, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(1.0051730499386062, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('DCR', 0.0) == pytest.approx(0.0773115, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨DCR'] == pytest.approx(48.13773609503587, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨DCR'] == pytest.approx(622.6465156546681, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 14 da planilha registrada e conferida: BUY DCRBRL.')
    # <ACTION> Registrar SELL DCRBRL qtt 0.0773 a 844.6313, taxa 0.33 BRL, em 2021-02-22 14:51:36 (linha 15 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 844.63, volume -65.28989899999999; BRL estoque 65.01010244, custo 48.18093779516827, preço médio 0.7411300088264908, DCR estoque 1.15e-05, custo 0.007160434930021609, preço médio 622.6465156540529 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-22 14:51:36', 'DCRBRL', 'SELL',
        '844.6313', '0.0773', '0.33',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(844.63, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(65.28989899999999, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(65.01010244, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(48.18093779516827, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.7411300088264908, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('DCR', 0.0) == pytest.approx(1.15e-05, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨DCR'] == pytest.approx(0.007160434930021609, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨DCR'] == pytest.approx(622.6465156540529, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 15 da planilha registrada e conferida: SELL DCRBRL.')
    # <ACTION> Registrar SELL IOTABRL qtt 7.5864 a 7.114, taxa 0.27 BRL, em 2021-02-22 14:52:31 (linha 16 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 7.11, volume -53.93930400000001; BRL estoque 118.70975204, custo 98.43891877588158, preço médio 0.8292403706033517, IOTA estoque 7.7e-05, custo 0.0005101055224514539, preço médio 6.624747044824076 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-22 14:52:31', 'IOTABRL', 'SELL',
        '7.114', '7.5864', '0.27',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(7.11, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(53.93930400000001, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(118.70975204, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(98.43891877588158, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.8292403706033517, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('IOTA', 0.0) == pytest.approx(7.7e-05, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨IOTA'] == pytest.approx(0.0005101055224514539, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨IOTA'] == pytest.approx(6.624747044824076, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 16 da planilha registrada e conferida: SELL IOTABRL.')
    # <ACTION> Registrar BUY IOTABTC qtt 16.42 a 2.41502e-05, taxa 0.0821 IOTA, em 2021-02-22 14:53:29 (linha 17 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 7.1, volume 116.58200000000001; BTC estoque 1.3e-07, custo 0.03294153900124286, preço médio 253396.4538557143, IOTA estoque 16.337977, custo 100.48487388202484, preço médio 6.150386543084548 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-22 14:53:29', 'IOTABTC', 'BUY',
        '2.41502e-05', '16.42', '0.0821',
        'IOTA', '294000', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(7.1, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(116.58200000000001, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BTC', 0.0) == pytest.approx(1.3e-07, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BTC'] == pytest.approx(0.03294153900124286, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BTC'] == pytest.approx(253396.4538557143, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('IOTA', 0.0) == pytest.approx(16.337977, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨IOTA'] == pytest.approx(100.48487388202484, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨IOTA'] == pytest.approx(6.150386543084548, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 17 da planilha registrada e conferida: BUY IOTABTC.')
    # <ACTION> Registrar SELL IOTABRL qtt 16.3379 a 7.1025, taxa 0.59 BRL, em 2021-02-22 14:53:45 (linha 18 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 7.1, volume -115.99909000000001; BRL estoque 234.15968679, custo 198.92331913964648, preço médio 0.849519923205422, IOTA estoque 7.699e-05, custo 0.0004735182599517884, preço médio 6.150386543080769 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-22 14:53:45', 'IOTABRL', 'SELL',
        '7.1025', '16.3379', '0.59',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(7.1, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(115.99909000000001, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(234.15968679, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(198.92331913964648, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.849519923205422, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('IOTA', 0.0) == pytest.approx(7.699e-05, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨IOTA'] == pytest.approx(0.0004735182599517884, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨IOTA'] == pytest.approx(6.150386543080769, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 18 da planilha registrada e conferida: SELL IOTABRL.')
    # <ACTION> Registrar SEND BRL qtt 221.75 a 1, taxa 12.4 BRL, em 2021-02-22 15:05:49 (linha 19 da planilha) </ACTION>
    # <RESULT> resultado 20.96, cotação BRL 1, volume -221.75; BRL estoque 0.00968678, custo 0.008229112601725319, preço médio 0.8495199232072287 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-22 15:05:49', 'BRL', 'SEND',
        '1', '221.75', '12.4',
        'BRL', '1', 'Saque')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(20.96, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(221.75, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.00968678, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.008229112601725319, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.8495199232072287, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 19 da planilha registrada e conferida: SEND BRL.')
    # <ACTION> Registrar SELL BCHBRL qtt 0.01 a 3400, taxa 0.11 BRL, em 2021-02-22 15:44:55 (linha 20 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 3400, volume -34; BRL estoque 33.89968678, custo 33.780400447370305, preço médio 0.9964811966138851, BCH estoque 0.02758043, custo 93.14510074465912, preço médio 3377.2171334768573 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-22 15:44:55', 'BCHBRL', 'SELL',
        '3400', '0.01', '0.11',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(3400.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(34.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(33.89968678, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(33.780400447370305, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9964811966138851, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BCH', 0.0) == pytest.approx(0.02758043, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BCH'] == pytest.approx(93.14510074465912, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BCH'] == pytest.approx(3377.2171334768573, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 20 da planilha registrada e conferida: SELL BCHBRL.')
    # <ACTION> Registrar BUY LINKBRL qtt 0.2422 a 139.9257, taxa 0.001211 LINK, em 2021-02-23 09:33:36 (linha 21 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 139.92, volume 33.888624; BRL estoque 0.00968224, custo 0.009648170101101528, preço médio 0.9964811966137513, LINK estoque 0.240989, custo 33.7707522772692, preço médio 140.1339989678749 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-02-23 09:33:36', 'LINKBRL', 'BUY',
        '139.9257', '0.2422', '0.001211',
        'LINK', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(139.92, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(33.888624, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.00968224, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.009648170101101528, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9964811966137513, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('LINK', 0.0) == pytest.approx(0.240989, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨LINK'] == pytest.approx(33.7707522772692, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨LINK'] == pytest.approx(140.1339989678749, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 21 da planilha registrada e conferida: BUY LINKBRL.')
    # <ACTION> Registrar SELL LINKUSDT qtt 0.24 a 28.1376, taxa 0.02026 USDT, em 2021-03-12 11:55:40 (linha 22 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 156.44, volume -37.5456; USDT estoque 6.732764, custo 33.63215975228997, preço médio 4.995297585403256, LINK estoque 0.000989, custo 0.1385925249792308, preço médio 140.13399896787743 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-12 11:55:40', 'LINKUSDT', 'SELL',
        '28.1376', '0.24', '0.02026',
        'USDT', '5.56', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(156.44, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(37.5456, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(6.732764, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(33.63215975228997, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(4.995297585403256, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('LINK', 0.0) == pytest.approx(0.000989, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨LINK'] == pytest.approx(0.1385925249792308, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨LINK'] == pytest.approx(140.13399896787743, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 22 da planilha registrada e conferida: SELL LINKUSDT.')
    # <ACTION> Registrar SELL DOTBRL qtt 0.3671 a 198.4472895668755, taxa 0.22 BRL, em 2021-03-12 11:58:21 (linha 23 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 198.44, volume -72.847324; BRL estoque 72.63968224, custo 39.603725969096075, preço médio 0.5452078636336292, DOT estoque 5.5e-05, custo 0.005932101005029722, preço médio 107.8563819096313 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-12 11:58:21', 'DOTBRL', 'SELL',
        '198.4472895668755', '0.3671', '0.22',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(198.44, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(72.847324, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(72.63968224, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(39.603725969096075, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.5452078636336292, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('DOT', 0.0) == pytest.approx(5.5e-05, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨DOT'] == pytest.approx(0.005932101005029722, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨DOT'] == pytest.approx(107.8563819096313, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 23 da planilha registrada e conferida: SELL DOTBRL.')
    # <ACTION> Registrar SELL BCHBRL qtt 0.02758043 a 2954.99381264179, taxa 0.25 BRL, em 2021-03-12 12:09:46 (linha 24 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 2954.99, volume -81.4998948457; BRL estoque 153.88968224, custo 132.7488267137552, preço médio 0.8626233076934007, BCH estoque 0, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-12 12:09:46', 'BCHBRL', 'SELL',
        '2954.99381264179', '0.02758043', '0.25',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(2954.99, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(81.4998948457, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(153.88968224, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(132.7488267137552, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.8626233076934007, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BCH', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BCH'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 24 da planilha registrada e conferida: SELL BCHBRL.')
    # <ACTION> Registrar BUY ETHUSDT qtt 0.0038 a 1761.53, taxa 1.9e-05 ETH, em 2021-03-12 12:18:49 (linha 25 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 9794.1, volume 37.21758; USDT estoque 0.03895, custo 0.1945668409514525, preço médio 4.995297585403145, ETH estoque 0.01375831, custo 133.9549468571143, preço médio 9736.293691384646 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-12 12:18:49', 'ETHUSDT', 'BUY',
        '1761.53', '0.0038', '1.9e-05',
        'ETH', '5.56', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(9794.1, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(37.21758, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('USDT', 0.0) == pytest.approx(0.03895, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨USDT'] == pytest.approx(0.1945668409514525, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨USDT'] == pytest.approx(4.995297585403145, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ETH', 0.0) == pytest.approx(0.01375831, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ETH'] == pytest.approx(133.9549468571143, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨ETH'] == pytest.approx(9736.293691384646, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 25 da planilha registrada e conferida: BUY ETHUSDT.')
    # <ACTION> Registrar SELL ETHBRL qtt 0.01375831 a 9812.251650093653, taxa 0.68 BRL, em 2021-03-12 12:19:36 (linha 26 da planilha) </ACTION>
    # <RESULT> resultado 0, cotação BRL 9812.25, volume -134.99997729749998; BRL estoque 288.20968224, custo 266.7037735708695, preço médio 0.9253810333435573, ETH estoque 0, custo 0, preço médio 0 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-12 12:19:36', 'ETHBRL', 'SELL',
        '9812.251650093653', '0.01375831', '0.68',
        'BRL', '1', '')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(0.0, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(9812.25, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(134.99997729749998, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(288.20968224, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(266.7037735708695, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9253810333435573, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('ETH', 0.0) == pytest.approx(0.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨ETH'] == pytest.approx(0.0, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 26 da planilha registrada e conferida: SELL ETHBRL.')
    # <ACTION> Registrar SEND BRL qtt 274.98 a 1, taxa 13.22 BRL, em 2021-03-12 12:21:06 (linha 27 da planilha) </ACTION>
    # <RESULT> resultado 7.29, cotação BRL 1, volume -274.98; BRL estoque 0.00968223, custo 0.008959752002454024, preço médio 0.9253810333419082 </RESULT>
    passo = crud.registrar_operacao_especifica(
        harness, '2021-03-12 12:21:06', 'BRL', 'SEND',
        '1', '274.98', '13.22',
        'BRL', '1', 'Saque')
    esperado_ui.append(passo["linha_ui_esperada"])
    refinado_db = passo["refinado_db"]
    estoque_ui = passo["estoque_ui"]
    assert refinado_db['Resultado'] == pytest.approx(7.29, rel=2e-4, abs=0.15), passo["refinado_db_anterior"]
    assert refinado_db['Cotação¨BRL'] == pytest.approx(1.0, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert abs(refinado_db["Volume"]) == pytest.approx(274.98, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert estoque_ui.get('BRL', 0.0) == pytest.approx(0.00968223, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    assert refinado_db['CustoDe¨BRL'] == pytest.approx(0.008959752002454024, rel=2e-4, abs=0.02), passo["refinado_db_anterior"]
    assert refinado_db['PreçoMédioDe¨BRL'] == pytest.approx(0.9253810333419082, rel=2e-4, abs=1e-6), passo["refinado_db_anterior"]
    logger.info('[OK] Linha 27 da planilha registrada e conferida: SEND BRL.')
    # <ACTION> Voltar a RegistrosCripto e conferir cada linha da tabela de operações </ACTION>
    # <RESULT> Cada linha da UI é a operação correspondente da planilha, sem popup de erro </RESULT>
    estado = crud.finalizar_sequencia_especifica(harness, restaurar)
    assert estado["linhas"] == esperado_ui[::-1], f"Linhas da tabela de operações: esperado {len(esperado_ui)} linhas da planilha em ordem inversa, observado {len(estado['linhas'])} linhas"
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    logger.info('[OK] Cada linha da UI é a operação correspondente da planilha, sem popup de erro.')

