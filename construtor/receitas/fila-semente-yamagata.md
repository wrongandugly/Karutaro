# Receita — fila-semente de banhos: Yamagata

Obra despachada pelo Fabricio em 2026-12-09 ("faça também em
Yamagata, Fukushima os banhos — manda os robôs"): montar a
fila-semente dos onsen de uso diurno de **Yamagata** a partir da
lista oficial de turismo da província — SEM ler nenhuma casa (a
leitura das casas é trabalho posterior do leitor da fatia de
banhos; aqui só se confirma que a casa existe, onde fica e qual
é o site oficial dela).

Fonte nomeada e o portão: やまがたへの旅 (yamagatakanko.com) é
o site oficial de turismo da província de Yamagata. Liberação
humana (Jarbas, 2026-12-09): o yamagatakanko.com **não publica
robots.txt (404)** — mesmo precedente do ほっと石川旅ねっと na
receita de Toyama + Ishikawa. A página-lista de 日帰り温泉 e uma
página de detalhe foram lidas pelo Jarbas na montagem desta
receita: a de detalhe traz o âncora 公式 (ウェブサイト) com o
site oficial da casa. O robô re-verifica a parte mecânica do
portão (robots + acessibilidade) a cada corrida e para se algo
mudar.

```json
{
  "id": "fila-semente-yamagata",
  "classe": "fila-semente",
  "estado": "pendente",
  "titulo": "Fila-semente de banhos de Yamagata (lista oficial de turismo)",
  "objetivo": "Montar banhos/fila-yamagata.json: candidatos de onsen de uso diurno de Yamagata confirmados na lista oficial de turismo da província (nome, município e URL oficial verificados na página de detalhe de cada um), marcados como semente NÃO lida, pra fatia de banhos ler depois.",
  "fontes": [
    {
      "nome": "やまがたへの旅 (山形県 公式観光情報サイト)",
      "prefeitura": "山形県",
      "entradas": ["https://yamagatakanko.com/theme/higaeri-onsen/"],
      "padrao_detalhe": "/attractions/\\d+\\.html"
    }
  ],
  "saida": "banhos/fila-yamagata.json",
  "limites": {
    "max_chamadas_olho": 28,
    "max_paginas": 40,
    "max_candidatos": 24,
    "tempo_max_seg": 1500
  },
  "minimo_confirmados": 12,
  "minimo_por_fonte": 3,
  "pronto_quando": "banhos/fila-yamagata.json gravado com pelo menos 12 candidatos confirmados (nome e município presentes na página de detalhe; URL oficial = href real do âncora ウェブサイト/公式 da página), cada um com fonte_lista nomeada, marcado como semente não lida."
}
```

Contexto pras páginas de detalhe: a lista mistura casas de
banho concretas com páginas de ÁREA/onsen inteiro （蔵王温泉,
かみのやま温泉, 銀山温泉 etc.) e hospedagens. Só entra casa
concreta com evidência de uso diurno （日帰り入浴）.
共同浴場 (banho público da área) É casa concreta. Página de
área (o verbete de um onsen inteiro, sem ser uma instalação)
não entra — fica registrada nos excluídos do relatório. A
lista é paginada: seguir a paginação da própria lista dentro
do teto de páginas.
