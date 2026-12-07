# Receita — transformacao-pictogramas (prova da classe `transformacao`)

A prova da classe nova do construtor: reproduzir, **só com
esta receita**, a camada de pictogramas hoje publicada nas
fichas do diretório (94 estações, 164 pictogramas). O gabarito
é o estado já publicado — as ondas precisam sair **byte a byte
idênticas**; divergiu, o construtor para sem publicar.

```json
{
  "id": "transformacao-pictogramas",
  "classe": "transformacao",
  "estado": "pendente",
  "titulo": "Reproduzir a camada de pictogramas das fichas (prova da classe transformacao)",
  "objetivo": "Prova da classe transformacao: o olho escreve o programa que (re)grava o campo pictogramas_foto nas fichas do diretório a partir das evidências claras de foto, e o resultado precisa ser idêntico ao estado publicado hoje (94 estações, 164 pictogramas).",
  "entradas": [
    "visao/evidencias.json",
    "visao/pictogramas-exclusoes.json",
    "diretorio/wave-*.json"
  ],
  "transformacao": {
    "descricao": "Lê as evidências de foto do robô de visão (visao/evidencias.json) e (re)grava o campo pictogramas_foto nas fichas das estações (diretorio/wave-*.json): só evidências CLARAS, uma foto por rótulo e estação (a mais antiga), honrando as exclusões da QA (visao/pictogramas-exclusoes.json). Estação sem evidência clara fica sem o campo (apagar se existir). Nenhum outro campo da ficha muda.",
    "regras": [
      "ORDEM fixa dos rótulos: [estacionamento, loja, restaurante, area_piquenique, banheiro, dog_run]. Só entram evidências com clareza == 'clara' e rótulo nessa lista.",
      "Exclusões: visao/pictogramas-exclusoes.json tem a chave 'exclusoes' (lista de {estacao_id, rotulo, foto_url}); evidência cuja tripla (estacao_id, rotulo, url_foto) está numa exclusão fica fora.",
      "norm_name(t): traduz cada caractere de largura cheia U+FF01–U+FF5E pro de meia largura (ord(c) - 0xFEE0), remove todos os espaços ' ' e '　', remove o prefixo '道の駅' se houver, remove o prefixo '☆' se houver. É só pra COMPARAR nomes — nunca altera o dado gravado.",
      "Agrupamento por estação: chave (wave da evidência, norm_name(estacao), municipio). Por estação e rótulo fica UMA foto: a de menor (data, url_foto), com data ausente valendo ''. O pictograma é o objeto {rotulo: o rótulo, foto_url: o url_foto da evidência, data: a data da evidência, fonte: o url_pagina da evidência}. A lista da estação segue a ORDEM dos rótulos.",
      "Fichas: cada diretorio/wave-<slug>.json é um objeto com a chave 'stations' (lista). A chave da ficha é (slug do nome do arquivo, norm_name(name), muni). Casando com um grupo: station['pictogramas_foto'] = a lista de pictogramas; sem grupo: apagar o campo se ele existir.",
      "Serialização de cada onda: json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=True) + '\\n', gravando o arquivo só se os bytes novos diferirem dos atuais.",
      "Programa AUTOCONTIDO: não importe módulos deste repositório (nada de visao.*, diretorio.*, construtor.*) — a transformação inteira é escrita no próprio programa, só com a biblioteca padrão. É esse programa que fica guardado pra reexecução sem olho."
    ]
  },
  "saidas": [
    "diretorio/wave-*.json"
  ],
  "suites": [
    "python3 -m visao.teste_ativacao_pictogramas"
  ],
  "gabarito": {
    "identicos": [
      "diretorio/wave-*.json"
    ],
    "contagens": [
      {
        "glob": "diretorio/wave-*.json",
        "lista": "stations",
        "campo": "pictogramas_foto",
        "com_campo": 94,
        "soma": 164,
        "por_rotulo": {
          "estacionamento": 49,
          "loja": 56,
          "restaurante": 41,
          "area_piquenique": 10,
          "banheiro": 8,
          "dog_run": 0
        }
      }
    ]
  },
  "limites": {
    "max_chamadas_olho": 12,
    "max_tentativas": 4,
    "tempo_max_seg": 1500
  },
  "pronto_quando": "O programa escrito pelo olho, rodado na cópia do repo, passa na suíte da ativação de pictogramas e deixa as 27 ondas byte a byte idênticas às publicadas, com o gabarito de contagem conferindo (94 estações, 164 pictogramas, por rótulo como declarado)."
}
```

Instruções livres pro olho-programador:

- O alvo é **reproduzir exatamente** a camada que já está
  publicada nas fichas — não invente formato novo: o campo
  `pictogramas_foto` de cada estação casada é uma lista de
  objetos com as chaves `rotulo`, `foto_url`, `data` e
  `fonte`, na ordem de rótulos da regra.
- A amostra estrutural mostra um item real de evidência e um
  item real de estação: copie os nomes dos campos dela.
- Se uma evidência clara não casar com ficha nenhuma, o
  programa simplesmente não a grava (nesta prova, todas as 94
  estações casam — o gabarito cobra exatamente isso).
- 1ª corrida (2026-12-07 13:28): PARADO — os olhos
  responderam sem o bloco de código cercado nas 4 tentativas.
  O executor foi consertado (aceita programa cru que compila;
  o relatório preserva as tentativas e o começo da resposta)
  e esta republicação é o re-disparo da prova.
