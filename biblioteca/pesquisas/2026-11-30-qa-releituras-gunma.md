# QA das releituras Gunma 105/106/107/109 + consertos (2026-11-29/30)

**Veredito do teste das regras de escopo (prompt): REPROVADO no ponto
principal.** As releituras caíram 22:04–22:09 de 29/11 (ciclo acordado
por push em wants.json). Conferência à mão do Jarbas:

## O que passou
- Armadilha da legenda do registro Kantō: sumiu (sem banho=sim de pictograma).
- 107: fechamento parcial tratado certo (足湯クローズ → closed=nao);
  dog=sim do enjoy-minakami (dog run na 清流公園) confere com QA manual.

## O que falhou
1. **Critério "fechada?" (id status): SIM com citação de HORÁRIO** em
   105 (×5), 106 (×2, incl. mudança de horário de inverno) e 109 (×4,
   incl. "年中無休"). Estação aberta marcada como fechada.
2. **Assunto:** a vizinha よしおか温泉 respondeu nas 4 entregas; a 109
   incluiu 道後温泉 (Ehime) e a estação de esqui de Kusatsu; a 106 teve
   páginas genéricas de 車中泊 com "sim" genérico. A regra (3) do prompt
   não barrou na montagem.

## Consertos (hunter.py, 2026-11-30) — regra virou CÓDIGO
1. `_fechamento_guard`: "sim" em critério de fechamento só sobrevive com
   marcador de fechamento TOTAL na citação (全館休業・休館・閉館・閉店・
   臨時休業…) e sem marcador parcial (一部・部分). Horário/folga/無休/
   OPEN na citação → "nao" com a citação; sem marca → "nao_diz".
   Aplicada no eye_read_page E numa varredura final em hunt_fact
   (cobre as respostas vindas da visão). Prompt (1) reforçado: horário
   e 年中無休 provam ABERTO, nunca "sim".
2. Filtro de assunto na montagem (`_alvo_core`/`_bate_assunto`): só
   para alvos 道の駅 — página oficial cujo nome não bate com o núcleo
   do alvo vira camada "fora_do_assunto" (registro, sem veredito).
   Outros fatos (ex.: Harry Potter) não são filtrados.
- Prova: simulação com as citações e nomes REAIS das 4 entregas —
  22/22 casos (7 "sim" errados corrigidos, 2 fechamentos reais
  preservados, 12 decisões de assunto certas, HP sem filtro).

## Estado
- As entregas 105/106/107/109 NÃO sobem pro facts do site.
- Próxima releitura das 4 (com o código novo) valida o conserto em
  produção; QA à mão de novo quando cair.
