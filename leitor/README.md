# leitor — os leitores de texto da frota

A família que lê o Japão **sem gastar o olho**: páginas oficiais
em texto, com os portões de sempre. Nasceu na expansão de
leitores de 2026-12-03 (ordem do Fabricio), em duas frentes.

## As peças

- **`nucleo.py` — o núcleo compartilhado.** Só página oficial
  registrada · citação verbatim conferida ao vivo · NÃO DIZ
  sem prova · veredito em camadas (`RegistroFontes`) ·
  estaciona-e-segue · charset por conteúdo (o conserto
  Shift_JIS) · janelas e frases pros resolvedores. Foi
  generalizado do leitor da família `procedimentos/`
  (o primeiro leitor de texto da frota), que **passa a
  consumi-lo** — mesma suíte verde, fato a fato.
- **`marcadores.py` — as regras de marcador literal** pros
  critérios das ondas de estações: `onsen`, `dog`,
  `shachuhaku`. Marcador inequívoco (ペット同伴 ×, 車中泊禁止,
  日帰り温泉あります…) resolve com a frase como citação;
  menção sem marcador, conflito sim×nao e pergunta de FAQ
  ficam em silêncio. **Fechamento e preço nunca são desta
  camada** — é a regra dos outros resolvedores
  determinísticos da frota (parser de ícones, molde Kanto).
- **`marcadores.py` (fim do módulo) — a regra K1-v3 do
  くるま旅 (JRVA), PROMOVIDA em 2026-12-07.** Não lê a
  página da estação: casa o nome dela com a **lista oficial
  do programa** (kurumatabi.com/rvpark/list.html), só na
  forma `道の駅<nome>`, com o município confirmando e
  exatamente uma confirmada — a única regra do piloto de
  marcadores que passou no portão (precisão 100% + cadeia
  de citação completa; ver `PILOTO-MARCADORES.md`). Produz
  o fato "membro do programa くるま旅 (JRVA)" com as duas
  citações e a ressalva de 休業 do programa. K1 v1/v2, K2
  e P NÃO foram promovidos. Quem busca a lista ao vivo e
  aplica o fato nas fichas é o passo seguinte: a regra está
  pronta, o aplicador ainda não existe.
- **`leitura_texto.py` (na raiz, ao lado do parser e do
  molde) — a passada de texto do hunter.** O `hunt_fact`
  consulta os marcadores por página oficial, funde as
  respostas com `via: "texto"` e só pergunta ao olho os
  critérios restantes — o mesmo encaixe do parser de ícones
  e do molde. Divergência texto×olho vai pra
  `texto_divergencias` da entrega (sem trocar veredito), e
  2+ divergências do mesmo (portal, tema) numa entrega
  desligam o tema naquele portal (`texto_portais.json`).
- **`piloto.py` + `plano-piloto.json` — o piloto medido.**
  Roda a passada em sombra sobre uma onda já lida pelo olho
  e mede: chamadas de olho/estação (base real × estimativa
  declarada), estações concluídas pelo texto, dúvidas/100,
  divergências opostas texto×olho (o proxy de invalidação).
  O **portão de promoção** está declarado no plano:
  divergências opostas = 0 · concordância ≥ 98% · economia
  ≥ 25% · citações conferindo = 100%. Fora do portão, a
  passada para no piloto. Ver `PILOTO.md`.
- **`cidades.py` — o MOLDE do leitor de cidades.** Registro
  por cidade (domínio + temas do piloto: `mudanca`, `lixo`,
  `my_number`) e execução de plano sobre o núcleo, com o
  esquema de fato da família procedimentos + `cidade` e
  `tema`. **Molde e testes, sem onda**: nenhuma cidade está
  registrada em produção (a onda de Gyoda completa segue
  travada; as demais cidades ainda não foram ordenadas).

## A trava da fatia (produção intacta)

A passada de texto no hunter só roda pros QUEROs listados em
`leitura_texto_piloto.json` (a fatia do piloto). Fora da
fatia, o comportamento da frota é o de sempre, bit a bit —
promover a passada é ampliar a fatia com o portão verde,
nunca uma virada global.

## Testes

```
python3 -m leitor.teste_leitor   # núcleo, marcadores, molde, conta do piloto
python3 teste_leitura_texto.py   # o portão de confiança da passada (raiz)
```

O workflow `leitor.yml` roda essas suítes (e a da família
procedimentos, que consome o núcleo) a cada push na família;
o `piloto-texto.yml` roda a medição quando o plano muda.
