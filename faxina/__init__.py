"""Família FAXINA — o robô de limpeza e manutenção da frota.

Determinístico (zero olho, zero LLM). A ronda lê os arquivos das
outras famílias SOMENTE em leitura e escreve SOMENTE dentro de
faxina/. REGRA DE OURO: o faxineiro nunca apaga nada — quarentena
marcada, fila e relatório; deleção é decisão humana.
A ronda também lê dados/mantidos.json e respeita os lugares
mantidos por decisão — eles nunca viram candidatos de coleção.
"""
