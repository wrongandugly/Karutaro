# Receita — fila-semente de banhos: Toyama + Ishikawa

Obra-piloto do construtor-robô (aprovada pelo Fabricio em
2026-12-07): montar a fila-semente dos onsen de uso diurno de
**Toyama e Ishikawa** a partir das listas dos sites **oficiais
de turismo das duas províncias** — SEM ler nenhuma casa (a
leitura das casas é trabalho posterior do leitor da fatia de
banhos; aqui só se confirma que a casa existe, onde fica e qual
é o site oficial dela).

Fontes nomeadas e o portão: とやま観光ナビ é o site oficial da
富山県観光連盟 e ほっと石川旅ねっと o da 石川県観光連盟.
Liberação humana (Jarbas, 2026-12-07): robots.txt do
info-toyama.com lido — proíbe só URLs de busca/filtro com query
(`?q=`, `?rtc=` etc.); as páginas de lista e detalhe nomeadas
abaixo não usam query e não são proibidas. O hot-ishikawa.jp
não publica robots.txt (404). O robô re-verifica a parte
mecânica do portão (robots + acessibilidade) a cada corrida e
para se algo mudar.

```json
{
  "id": "fila-semente-toyama-ishikawa",
  "classe": "fila-semente",
  "estado": "pendente",
  "titulo": "Fila-semente de banhos de Toyama + Ishikawa (listas oficiais de turismo)",
  "objetivo": "Montar banhos/fila-toyama-ishikawa.json: candidatos de onsen de uso diurno de Toyama e Ishikawa confirmados nas listas oficiais de turismo das províncias (nome, município e URL oficial verificados na página de detalhe de cada um), marcados como semente NÃO lida, pra fatia de banhos ler depois.",
  "fontes": [
    {
      "nome": "とやま観光ナビ (富山県観光連盟 公式サイト)",
      "prefeitura": "富山県",
      "entradas": [
        "https://www.info-toyama.com/stories/onsen",
        "https://www.info-toyama.com/articles/soga-onsen"
      ],
      "padrao_detalhe": "/attractions/\\d+"
    },
    {
      "nome": "ほっと石川旅ねっと (石川県観光連盟 公式サイト)",
      "prefeitura": "石川県",
      "entradas": [
        "https://www.hot-ishikawa.jp/theme/detail_1________15.html",
        "https://www.hot-ishikawa.jp/feature/detail_467.html"
      ],
      "padrao_detalhe": "/spot/detail_\\d+\\.html"
    }
  ],
  "saida": "banhos/fila-toyama-ishikawa.json",
  "limites": {
    "max_chamadas_olho": 28,
    "max_paginas": 40,
    "max_candidatos": 24,
    "tempo_max_seg": 1500
  },
  "minimo_confirmados": 10,
  "minimo_por_fonte": 3,
  "pronto_quando": "banhos/fila-toyama-ishikawa.json gravado com pelo menos 10 candidatos confirmados (nome e município presentes na página de detalhe; URL oficial = href real do âncora 公式 da página), cada um com fonte_lista nomeada, marcado como semente não lida — e pelo menos 3 confirmados de CADA fonte aprovada (minimo_por_fonte): metade da receita não se declara pronta."
}
```

Correção (2026-12-07, após a 1ª corrida): a primeira corrida
declarou PRONTO só com Ishikawa — um bug do casamento de
robots do executor fez a regra `/*?q=` do info-toyama.com
casar com tudo e reprovou Toyama no portão, sem ser verdade
(a liberação humana acima estava certa). Corrigido: casamento
por segmentos (semântica real do robots.txt) + regressões na
suíte + o campo `minimo_por_fonte` nesta spec.

Contexto pras páginas de detalhe: as duas listas misturam
casas de banho concretas com páginas de área/onsen inteiro,
artigos e hospedagens. Só entra casa concreta com evidência de
uso diurno. 総湯 (banho público municipal da área) É casa
concreta. Página de área (ex.: o verbete de um onsen inteiro,
sem ser uma instalação) não entra — fica registrada nos
excluídos do relatório.
