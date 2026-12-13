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

**Cadernos de trabalho da frota (ainda aqui, declarado):**
`facts.json`, `wants.json` e os cadernos de leitura são o estado
que os robôs leem e escrevem a cada turno. Migrá-los exige uma
camada de sincronização com o cofre (baixar no início do turno,
subir no fim, com trava de corrida) — obra separada, ainda não
feita. Até lá, eles ficam públicos por necessidade operacional,
não por descuido: esta página é o registro da decisão.

**Camada pessoal:** teto de preço e detalhe pessoal de pedido
(data de visita, rotina) não aparecem na vitrine do quadro
(`quadro.py`). Documento interno novo usa função, não nome de
pessoa. Gyoda aparece só onde é produto (procedimento da cidade).
