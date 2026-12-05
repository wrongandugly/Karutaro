# DIAGNÓSTICO — auto-diagnóstico dos vermelhos do vigia

Família `diagnostico/`: o robô que lê os vermelhos de cada
ronda do **vigia de código** e separa o que já tem forma
conhecida (segue a árvore de decisão codificada) do que é
forma nova (vira **dúvida** com evidência e sobe pro Jarbas).
Nasceu em 2026-12-04, da ordem do Fabricio de automatizar o
que o Jarbas fazia à mão a cada vermelho — depender cada vez
menos de despacho manual.

## Regras de ouro

- Determinístico, zero LLM, **TETO_OLHO = 0**.
- **Nunca apaga nada.** Escreve só em `diagnostico/`
  (`RELATORIO.md`, `duvidas.json`, `registro.json`) — a única
  exceção é o remédio P1, que edita a constante do teste-alvo
  em `analise/teste_reparos.py` e mais nada.
- **Dúvida nunca vira chute:** perna divergente, lugar fora
  do registro, falha fora do padrão = dúvida registrada,
  zero alteração. Quem julga é o Jarbas; quem corrige é a
  família de origem.
- Antes de tratar, a suíte falhada é **re-rodada**: o placar
  do vigia pode estar velho em relação à main (um remédio
  manual pode já ter resolvido) — vermelho já resolvido vira
  nota, não remédio nem dúvida.
- A ronda é **idempotente**: a chave é o commit + o horário
  da ronda do vigia; ronda já registrada não escreve nada.

## Encadeamento

1. `workflow_run` — dispara quando a ronda do vigia
   ("Vigia de código — portão central e ronda de saúde do
   código") termina;
2. agenda de segurança — cron diário às 06:00 JST: se o
   sinal falhar, o diagnóstico roda sobre a ronda do vigia
   como estiver;
3. push cobre só o código da família e o próprio workflow.

## Biblioteca de padrões (v1)

Padrão novo só entra com **caso provado + regra escrita**
(o mesmo portão do laço de lições): o robô nunca generaliza
sozinho a partir de um caso só.

### P1 · teste de custo envelhecido (caso B22, provado 2×)

A regressão de custo em `analise/teste_reparos.py`
("B22 regressao <lugar> custo X") falha quando a banda de
preços da ficha muda legitimamente — o custo é **volátil
por desenho** (mediana viva do ranking Jalan da área).
Episódios: 2026-12-03 (mediana 15.625 → 14.650, r 1,71,
custo 3.0 → 2.0) e 2026-12-04 (mediana 14.650 → 14.842,5,
r 1,68, custo 2.0 → 3.0), os dois remediados à mão pelo
Jarbas antes desta família existir.

Árvore: recomputar e exigir as **três pernas** no mesmo
valor — (1) o motor (a rubrica sobre a ficha gravada),
(2) a ficha gravada (o `scores` da ficha), (3) a página
publicada (a barra da página, 100% = 5.0). Concordando num
valor V ≠ constante do teste → atualizar **só a constante**
(a linha do check, a comparação e a linha-resumo), com um
bloco de comentário datado contando mediana, r, faixa e o
que se moveu (a banda anterior sai do histórico git da
ficha), **preservando todos os blocos anteriores**; as
suítes da analise verdes confirmam — se não fecharem, a
edição é revertida byte a byte e o caso vira dúvida.
Qualquer perna divergente → dúvida `p1_perna_divergente`
com os três valores: não é teste envelhecido, é uma das
pernas errada, e isso é julgamento.

Registro v1: só **Yorozuya** (`analise/fatos/chubu/
yorozuya.json` × `analise/paginas/chubu/yorozuya.html`).
Lugar fora do registro → dúvida `p1_lugar_nao_registrado`.

### P2 · teste encostado em arquivo vivo (caso results-116)

O check `B2/116` de `test_vigia_reparos.py` lia o
`results-116.json` **vivo** da raiz — reescrito a cada
recaça do QUERO 116 (2026-12-04 de manhã: 544 varridos /
26 fits), enquanto a evidência da auditoria B2 é
**648 varridos / 0 fits** (2026-11-30). O remédio único,
aplicado na estreia desta família: a evidência mora
congelada em `fixtures/results-116-auditoria-b2.json`
(blob do commit `aeea13e`; procedência em
`fixtures/PROVENIENCIA.md`) e o check aponta pra ela.

O papel do diagnóstico neste padrão é **detecção**: se o
check voltar a falhar, sobe a dúvida `p2_arquivo_vivo` com
a integridade da fixture (648/0 + a procedência
registrada) e a recomendação — sem editar suíte de
ninguém. **Invariante de 2026-12-05:** a fixture é a
evidência; o vivo é livre (reescrito a cada recaça) e o
diagnóstico **não o lê** nesta checagem — a primeira
versão subia os dois lados (vivo × fixture) e o próprio
teste da família quebrou quando a recaça de 2026-12-05
mudou o vivo de 544/26 para 553/24.

### Fora da biblioteca

Import quebrado, suíte vermelha de outra família, falha
fora do formato dos padrões → dúvida `forma_desconhecida`
com a prova do placar. Nada é tocado.
