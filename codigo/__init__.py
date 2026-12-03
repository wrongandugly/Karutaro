"""Família codigo/ — o VIGIA DE CÓDIGO da frota Karutaro.

Portão central + ronda de saúde do código: valida os YAMLs de
todos os workflows, faz import-test de todos os módulos, roda
as suítes de todas as famílias e vigia os padrões dos incidentes
já nomeados. Determinístico, zero LLM/olho. Nunca conserta
código alheio e nunca apaga nada — aponta o vermelho com a prova.
"""
