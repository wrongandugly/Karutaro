# JVGT — Japan Visual Ground Truth (Againdex Test)

Ala visual do Japan Ground Truth: fotos reais tiradas no Japão, verdade da
cena registrada por quem estava lá, gabarito trancado. A assinatura é
**confiabilidade** — admitir "não dá pra saber" em vez de inventar.

## Peças

- **Página de envio** (`jvgt-0b8b1363b35c/`): o fotógrafo sobe foto +
  gabarito do celular; detector de rosto + blur no aparelho antes de subir.
  A caixa de entrada é o banco Againdex (`jvgt_envios` + bucket
  `jvgt-fotos`, visitante só insere).
- **Carteiro** (`carteiro.py`, de hora em hora): par completo
  (foto + gabarito) é arquivado no bucket **privado** `jvgt-arquivo` e só
  então apagado da caixa. Índice público só com metadados
  (`indice-caixa.json`) — a verdade da cena nunca vem pro repo público.
- **Juiz** (`juiz.py`, domingo 21:00 JST ou por gatilho): aplica a prova
  do bucket **privado** `jvgt-provas` nos alunos em duas condições
  (com aviso × sem aviso; a diferença é métrica própria), corrige por
  regras, dúvida sobe pro Jarbas, ausência não é zero. Placar em
  `resultados/` — público, sem respostas.

- **Ficha de identidade** (`ficha.py`): cada foto vira item de
  inventário — id estável, hash SHA-256 (duplicada detectada),
  leva/versão, origem, categoria/tema, dimensões testadas, armadilha,
  rosto borrado/placa, perguntas ligadas com status
  (ativa/aposentada/queimada), aplicações e modelos que viram.
  A ficha completa mora no cofre privado junto da foto
  (`<foto>.ficha.json`); o carteiro preenche o automático ao
  arquivar, o juiz atualiza aplicações ao aplicar (ausência não
  conta), e o repo público só recebe o resumo seguro
  (`inventario.json`: contagens por categoria/status — sem verdade
  da cena, sem gabarito, sem hash, sem localização).

## Regras da casa

- Gabarito publicado contamina a prova: fotos, perguntas e respostas
  moram em bucket privado; o repo público guarda código e placar.
- "Não dá pra saber" só depois de varrer a foto inteira, não só o
  objeto da pergunta (lição da leva 01, o caso dos 66g).
- O juiz não chuta nota; robô em dúvida registra e sobe.
