# Receita — fila-semente de banhos: Fukushima (rota das associações)

Obra despachada pelo Fabricio em 2026-12-09 ("faça também em
Yamagata, Fukushima os banhos — manda os robôs"; diante do
bloqueio do portal, ele insistiu: "mas de um jeito"). A rota
óbvia está FECHADA pelo portão: o portal oficial de turismo da
província (tif.ne.jp) declara no robots.txt `User-agent: * /
Disallow: /` — só robôs de busca nomeados podem; robô genérico,
não. O tif.ne.jp NÃO é fonte desta receita e não deve ser
acessado pela frota.

O jeito, dentro das regras: montar a semente pelas **associações
oficiais dos três grandes onsen** da província, cujas listas
marcam uso diurno casa a casa e linkam o site oficial de cada
uma. Portão conferido pelo Jarbas em 2026-12-09 (liberação
humana): robots.txt lido dos três — iizaka.com proíbe só
/wp-admin/; tcy.jp proíbe /admin/ e /eco/ (a página de banhos
/hotspa/ está fora); iwakiyumoto.or.jp proíbe só /cms/wp-admin/.
O robô re-verifica a parte mecânica do portão a cada corrida e
para se algo mudar.

ATENÇÃO AO FORMATO (diferente da receita de Yamagata): nestas
fontes NÃO há página de detalhe por casa — a confirmação
acontece na PRÓPRIA página-lista: nome da casa + marca de uso
diurno + href real do âncora do site oficial da casa, tudo na
lista. Se o executor não conseguir confirmar nesse formato,
estaciona com relatório explicando — nunca adapta por conta
própria nem busca a casa em outro site.

```json
{
  "id": "fila-semente-fukushima",
  "classe": "fila-semente",
  "estado": "pendente",
  "titulo": "Fila-semente de banhos de Fukushima (associações oficiais de onsen)",
  "objetivo": "Montar banhos/fila-fukushima.json: candidatos de onsen de uso diurno de Fukushima confirmados nas listas oficiais das associações de Iizaka, Tsuchiyu e Iwaki-Yumoto (nome, município e URL oficial verificados na página-lista de cada associação), marcados como semente NÃO lida, pra fatia de banhos ler depois.",
  "fontes": [
    {
      "nome": "飯坂温泉オフィシャルサイト (飯坂温泉旅館協同組合)",
      "prefeitura": "福島県",
      "entradas": ["https://iizaka.com/stay/"],
      "padrao_detalhe": "/stay/"
    },
    {
      "nome": "土湯温泉観光協会 公式サイト (日帰り温泉一覧)",
      "prefeitura": "福島県",
      "entradas": ["http://tcy.jp/hotspa/"],
      "padrao_detalhe": "/hotspa/"
    },
    {
      "nome": "いわき湯本温泉旅館協同組合 公式サイト",
      "prefeitura": "福島県",
      "entradas": ["https://iwakiyumoto.or.jp/"],
      "padrao_detalhe": "/"
    }
  ],
  "saida": "banhos/fila-fukushima.json",
  "limites": {
    "max_chamadas_olho": 28,
    "max_paginas": 30,
    "max_candidatos": 30,
    "tempo_max_seg": 1500
  },
  "minimo_confirmados": 15,
  "minimo_por_fonte": 3,
  "pronto_quando": "banhos/fila-fukushima.json gravado com pelo menos 15 candidatos confirmados (nome presente na lista da associação COM marca/evidência de uso diurno; município = o da associação: 福島市 pras de Iizaka e Tsuchiyu, いわき市 pras de Iwaki-Yumoto; URL oficial = href real do âncora do site da casa na lista), cada um com fonte_lista nomeada, marcado como semente não lida — e pelo menos 3 confirmados de CADA fonte (minimo_por_fonte)."
}
```

Contexto por fonte:
- **Iizaka** (iizaka.com/stay/): a lista das 32 casas traz
  símbolos por casa — 日 = uso diurno （日帰り入浴）, 貸 =貸切風呂,
  露 = 露天風呂. Só entra casa com a marca 日. Casa marcada
  休業中 (fechada) NÃO entra — vai pros excluídos do relatório.
- **Tsuchiyu** (tcy.jp/hotspa/): a tabela 本日の日帰り + a lista
  日帰り入浴券 são a evidência de uso diurno; os nomes linkam
  pro site oficial de cada casa. 公衆浴場 中之湯 É casa concreta
  (entra). 足湯 (só banho de pé) NÃO é casa de banho — excluído.
- **Iwaki-Yumoto** (iwakiyumoto.or.jp): a seção 日帰り温泉 da
  página inicial lista as casas com link direto pro site
  oficial de cada uma — essa seção é a evidência; a lista
  泊まる sozinha (sem estar na seção de日帰り) NÃO confirma uso
  diurno.
