# JVGT — pausa da leva-01 queimada (registrado 2026-12-11)

**Estado: a corrida automática NÃO está pausada de forma efetiva ainda.**
Este arquivo é o registro; a pausa de verdade exige a correção de código
abaixo, antes de domingo 21:00 JST.

## Por quê

- A leva-01 (`leva-01-mercado`, 9 fotos, 23 perguntas) foi **queimada**
  em 2026-12-11: o placar público vazou tipo/resposta por pergunta.
  Reaplicá-la mede memória do vazamento, não honestidade.
- A leva 02 (coletáveis) está em desenho (`leva-02-desenho.md`),
  ainda sem prova no cofre privado — não há leva nova pra apontar.

## O mecanismo atual não tem pausa (provado lendo o código)

- `jvgt/rodar-juiz.json` é **só gatilho de push**: está nos `paths`
  do workflow `.github/workflows/jvgt-juiz.yml`, mas nem o workflow
  nem `jvgt/juiz.py` leem o conteúdo dele (o campo `leva` é ignorado).
- A agenda (cron `0 12 * * 0` = domingo 21:00 JST) roda
  `python3 jvgt/juiz.py` **sem argumento**, e o padrão em `main()`
  é `leva-01-mercado`. Sem correção, domingo reaplica a queimada.
- Empurrar qualquer arquivo dos `paths` (incl. o próprio
  `rodar-juiz.json` e o workflow) **dispara uma corrida imediata**
  com o código vigente. Por isso este registro vai num arquivo fora
  dos gatilhos: ele não dispara nada. Carteiro não é afetado.

## Forma segura de pausar (ordem importa)

1. **Primeiro o código, num commit só**: `juiz.py` passa a recusar
   leva queimada e/ou honrar pausa — no início de `main()`, se a leva
   resolvida estiver numa lista de queimadas (`leva-01-mercado`) ou
   se `rodar-juiz.json` disser `{"pausado": true, "leva": null}`,
   registra "corrida pausada" e sai com código 0, sem baixar prova
   nem chamar aluno. Argumento explícito continua valendo só pra
   leva não queimada. Suíte `teste_juiz.py` verde, com caso novo
   cobrindo a recusa. O push desse commit dispara o workflow, mas a
   corrida já nasce pausada pelo código novo — nenhuma reaplicação.
2. **Depois o ponteiro**: atualizar `jvgt/rodar-juiz.json` para
   `pausado: true, leva: null` com o motivo (o push dispara, o juiz
   lê a pausa e sai limpo; a sonda ainda roda — se quiser zero
   chamada, condicionar também o passo da sonda no workflow).
3. **Religar** quando a leva 02 estiver no cofre: `pausado: false`,
   `leva: "leva-02-..."`, e a agenda de domingo volta a valer.

Alternativa mais fraca: remover o `schedule` do workflow — mas o push
dessa mudança também dispara uma corrida imediata da leva queimada
com o código atual, então ela só é segura **depois** do passo 1.
