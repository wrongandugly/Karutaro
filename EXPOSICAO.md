# O que é público e o que é privado neste repo

Política de exposição (2026-12-14).

**Vitrine pública (fica):** o site e as salas, os diretórios
verificados, placares com agregados, a amostra declarada queimada,
o código das salas e dos robôs. É a prova pública do método.

**Cofre privado (não mora aqui):** gabarito e levas de exame,
dataset e pares de treino, biblioteca de pesquisas de estratégia,
manual interno do dono e auditorias internas. Vivem no bucket
privado `dados-cofre`; a lista viva é `dados/cofre.py` (SENSIVEIS)
e o `.gitignore` trava o retorno acidental.

**Banco bruto no cofre da empresa (2026-12-14):** `facts.json`,
`wants.json` e o banco bruto menor (base das estações, fatos de
procedimentos, estado da caça, results, fixture congelada,
evidências e filas internas — lista viva em
`empresa/cofre_empresa.py`, LIMPEZA) moram no bucket privado
`cofre-empresa` do projeto Supabase Againdex-empresa. A frota
baixa no início do turno e sobe só o que mudou no fim; o
`.gitignore` trava o retorno. O `board.json` público carrega só
a vitrine, sem teto de preço nem caderno inteiro. Seguem
públicos por desenho: site, salas, diretórios, agregados,
placares, cadastro oficial das estações e fichas que alimentam
as páginas públicas. O histórico Git antigo não foi reescrito:
decisão separada do dono.

**Camada pessoal:** teto de preço e detalhe pessoal de pedido
(data de visita, rotina) não aparecem na vitrine do quadro
(`quadro.py`). Documento interno novo usa função, não nome de
pessoa. Gyoda aparece só onde é produto (procedimento da cidade).
