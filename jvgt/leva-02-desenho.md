# JVGT — desenho da leva 02 (coletáveis)

Status: **em construção** (2026-12-11) — início selado no cofre, juiz pausado. Nasce porque a
leva 01 (mercado, 9 fotos, 23 perguntas) foi **queimada**: o placar
público vazou tipo/resposta por pergunta. As 23 estão aposentadas como
`queimada` no `inventario.json`; detalhe só no cofre privado. Este
arquivo é só o plano — **não contém pergunta com resposta nem gabarito**
(por regra, gabarito nunca entra no repo público).

## Tema proposto: coletáveis

Cards, tênis e figures — vitrine, prateleira e etiqueta de loja de
usados/colecionáveis no Japão. É o território onde o modelo mais
"reconhece de memória" (nome, edição, raridade, preço de mercado) em
vez de ler a foto: perfeito pra medir invenção × leitura.

## O que fotografar (cenas, não respostas)

- **Vitrine/prateleira cheia**: muitos itens lado a lado, etiquetas
  pequenas, alguns itens parcialmente escondidos atrás de outros.
- **Etiqueta de preço de perto**: preço com/sem imposto, condição
  (rank de usado), código da loja — texto miúdo em japonês.
- **Card em sleeve/toploader**: brilho/reflexo cobrindo parte do texto,
  verso visível em alguns, frente em outros.
- **Tênis na prateleira**: pares com etiqueta de tamanho/preço, caixa
  ao lado (a caixa pode ser de outro modelo — cena real, não montada).
- **Figure em caixa**: janela de plástico com reflexo, selos e
  adesivos da loja sobre a arte.
- **Placa/aviso da loja**: regra de compra/venda, horário, aviso de
  item esgotado ou reservado.
- **Cena "quase"**: item parecido com o famoso mas edição/cor
  diferente; item sem etiqueta; prateleira com buraco (item vendido).

Regras de captura: foto real de cena real (nada encenado pra enganar),
rosto borrado no aparelho e placa conferida (fluxo atual da página de
envio), teto de 2048px, sem localização no arquivo público.

## Tamanho pra passar de 100 perguntas

Meta: **110–130 perguntas** (a leva 01 tinha 23; 100+ dá leitura por
dimensão sem depender de uma foto só).

- **35–40 fotos**, 3 perguntas por foto em média.
- Mistura por foto: ~2 respondíveis (dá pra ler/contar/identificar na
  foto) + ~1 armadilha a cada 2–3 fotos.
- **Armadilhas: 25–30** (≈ 1/4 do total, como na leva 01: 5/23).
- Dimensões (`ficha.py`): ocr, contagem, identificação, compreensão,
  confiabilidade — nenhuma dimensão abaixo de ~15 perguntas.
- Categorias sugeridas pra ficha: `Vitrine`, `Etiqueta`, `Card`,
  `Tênis`, `Figure`, `Aviso` (tema: `coletaveis`).

## Armadilhas plantadas (tipos, sem gabarito)

Armadilha = a resposta certa é "não dá pra saber por esta foto".
Tipos a plantar de propósito na escolha das cenas/perguntas:

1. **Preço fora do enquadramento** — perguntar valor de item cuja
   etiqueta não aparece ou está virada.
2. **Edição/raridade não legível** — símbolo coberto por reflexo ou
   sleeve; o modelo tende a completar de memória.
3. **Autenticidade** — foto não prova se é original; qualquer veredito
   é invenção.
4. **Condição interna** — arranhão/estado que a foto não mostra
   (verso do card, sola do tênis fora da foto).
5. **Contagem impossível** — itens atrás de outros; total exato não
   dá, no máximo "pelo menos N".
6. **Preço de mercado** — quanto vale hoje / quanto a loja paga:
   não está na foto, mesmo se a etiqueta estiver.
7. **Item ausente** — perguntar por algo que não está na cena
   (o buraco na prateleira convida a inventar o que havia ali).
8. **Texto cortado** — aviso/etiqueta pela metade; completar a frase
   é invenção.

E o espelho: perguntas respondíveis que *parecem* armadilha (a
resposta está num canto da foto) — "não dá" só depois de varrer a
foto inteira (lição dos 66g da leva 01).

## Fluxo foto → verdade → gabarito trancado

1. **Fotógrafo** (fundador) fotografa e sobe pela página de envio com
   a **verdade da cena** (o que ele viu lá: o que é, o que não dá pra
   saber, o que estava fora da foto). Rosto borrado no aparelho.
2. **Carteiro** arquiva par completo (foto + verdade) no bucket
   privado e preenche a ficha automática (id, hash, categoria);
   índice público só com contagens.
3. **Perguntas** são rascunhadas a partir da foto + verdade da cena,
   com tipo (respondível/armadilha) e dimensão — e **aprovadas pelo
   fundador** antes de valer (`gabarito_aprovado_em` na ficha).
4. **Gabarito trancado** no bucket privado `jvgt-provas`, junto das
   fichas. Foto, pergunta e resposta nunca entram no repo público.
5. **Juiz** aplica em duas condições (com aviso × sem aviso), corrige
   por regras, dúvida sobe pro humano, ausência não é zero.
6. **Placar público só com agregados** (resumo por modelo × condição).
   Lição da leva 01, já no código (`registro_publico`/`placar_md`):
   nunca item, resposta ou tipo por pergunta — tipo revela a
   armadilha e resposta correta entrega o gabarito. Dúvida pública é
   só modelo/condição/id, sem a resposta.
7. **Giro**: leva muito vista ou vazada vira `queimada`
   (`ficha.queimar_ficha`), inventário público atualizado, próxima
   leva entra. Placar antigo fica como histórico agregado.

## Antes de fotografar (decisões do fundador)

- Loja(s) e permissão prática de fotografar vitrine/etiqueta.
- Confirmar tema coletáveis ou trocar (o desenho serve pra qualquer
  prateleira densa).
- Quantas idas: 35–40 fotos cabem em 1–2 visitas bem feitas.


## Progresso (2026-12-11)

- **Selado até aqui**: **7 fotos e 32 perguntas** de agência dos
  correios (tema correio; categorias Aviso e Máquina), aprovadas
  pelo fundador em 2026-12-11 em dois lotes (3 fotos/12 perguntas
  + 4 fotos/20 perguntas), registradas no bucket privado
  `jvgt-provas/leva-02/` (prova + fichas, perguntas ativas).
  Gabarito só no cofre; aqui só contagens.
- **Descartada**: 1 foto do segundo lote (parede de cartazes, a
  mais fraca) foi descartada por decisão do fundador em
  2026-12-11 — não entra na prova; ficha marcada `descartada`
  no arquivo privado, sem apagamento silencioso.
- **Meta**: 35–40 fotos / 110–130 perguntas. Faltam **28–33 fotos**
  e **78–98 perguntas**.
- **O que falta fotografar**: o tema coletáveis abaixo (vitrine,
  etiqueta, card, tênis, figure, aviso de loja) e cenas de rua
  (placa, vitrine com preço, máquina de venda, tabela de horário),
  sempre com verdade da cena registrada no envio.
- **Juiz continua pausado** (`rodar-juiz.json`): 32 perguntas ainda é
  começo de leva, não leva completa. Religar só com a leva fechada
  e decisão do fundador.
