# Receita — MODELO (o construtor ignora arquivos com _)

Copie este arquivo pra `construtor/receitas/<id>.md`, preencha a
spec e faça push: o push é o gatilho (o workflow do construtor
roda as receitas pendentes). A spec é o bloco JSON abaixo; o
texto livre depois do bloco são instruções adicionais pro olho,
dentro das regras da classe — instrução nenhuma afrouxa portão,
teto ou validação.

```json
{
  "id": "troca-pelo-id-da-obra",
  "classe": "fila-semente",
  "estado": "pendente",
  "titulo": "Título curto da obra",
  "objetivo": "O que esta obra entrega e pra quê.",
  "fontes": [
    {
      "nome": "Nome nomeável da lista-fonte (quem publica)",
      "prefeitura": "富山県",
      "entradas": ["https://exemplo.jp/pagina-da-lista"],
      "padrao_detalhe": "/detalhe/\\d+"
    }
  ],
  "saida": "pasta/arquivo-de-saida.json",
  "limites": {
    "max_chamadas_olho": 28,
    "max_paginas": 40,
    "max_candidatos": 24,
    "tempo_max_seg": 1500
  },
  "minimo_confirmados": 10,
  "minimo_por_fonte": 3,
  "pronto_quando": "Descrição do que constitui a obra pronta (o executor confere a parte mecânica: portões, tetos e o mínimo de confirmados)."
}
```

Instruções livres entram aqui (opcional): contexto que ajuda o
olho a julgar as páginas de detalhe, sem afrouxar regra nenhuma.
