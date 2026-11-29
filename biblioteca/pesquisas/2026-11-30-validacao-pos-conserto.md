# Validacao pos-conserto — releituras 105/106/107/109 (2026-11-30)

- Disparo: 00:33 JST (invalidei as 4 + push em wants.json). Entregas: 00:35–00:40 JST.
- QA a mao do Jarbas sobre as entregas novas, nos dois pontos do conserto
  (regua de fechamento em codigo + filtro de assunto, push da 00:05).

## Regua de fechamento — APROVADA
- 105: 5 lugares, todos status=nao com citacao de horario (antes: 5 "sim" errados).
- 106: todos nao (incl. "無休 9:00～17:00" e a restricao de estacionamento de camping da assoc. de turismo → nao, correto).
- 107: closed=nao em tudo — inclusive o fechamento PARCIAL do 足湯 (11月29日クローズ) e "一部定休日あり".
- 109: todos nao — inclusive "2026.11.03 一部施設メンテナンス休館のお知らせ" (manutencao parcial → nao, a regua pegou num caso real e fresco) e "年中無休" → nao.
- ZERO ocorrencias do erro grave (estacao aberta marcada fechada) nas 4 entregas.

## Filtro de assunto — APROVADO
- よしおか温泉 → fora_do_assunto nas 4 entregas, com a nota explicativa no registro.
- 道後温泉 (109) → fora_do_assunto. Instagram (109) → fora_do_assunto.
- Blog generico 車中泊ノート e なっぷ (106) → fora_do_assunto (antes o blog era "oficial").
- たくみの里 (107) → fora_do_assunto.

## Residuo conhecido (nao bloqueia)
- 109: a pagina da associacao 草津三湯 (banhos publicos da CIDADE, nao da estacao) ficou na camada
  oficial com onsen=sim — o nome compartilha "草津" com o alvo e passa no filtro de pedacos de nome.
  Limite conhecido: vizinho com o mesmo nome da cidade pode passar. A camada artigo dos blogs
  responde o certo (a estacao nao tem banho: onsen=nao).
- 107: criterio cachorro voltou nao_diz (a leitura focou no banho; na entrega anterior era sim
  via enjoy-minakami). Ausencia, nao erro — variancia de leitura.

## Veredito
As duas correcoes funcionam em producao. As 4 entregas estao LIBERADAS para a camada de fatos do site.
