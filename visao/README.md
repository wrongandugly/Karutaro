# Robô de visão — v1

O olho que lê **foto** de página oficial. Nasceu do buraco
medido pelo painel: das estações lidas a fundo com o critério
pet, a maioria está em **NÃO DIZ** porque o *texto* da página
não diz — mas a página **mostra** a instalação em foto sem
escrever. Este robô colhe essas fotos, mostra ao olho e grava
**evidência** — não veredito.

## A regra que manda aqui

**A foto MOSTRA, não sentencia** — é a lição "menção ≠ prova"
da frota aplicada a imagem. Foto pode ser antiga, de um lugar
vizinho ou ilustrativa. Por isso a saída deste robô diz sempre
"a foto mostra X", e por isso ele:

- **NÃO altera ficha nenhuma** do diretório;
- **NÃO alimenta o montador** nem muda veredito;
- produz só `evidencias.json` (a fila de evidências, com
  procedência completa) e `relatorio.json` (as contagens).

Evidência virar veredito segue sendo um **passo futuro**, com
amostragem de QA do Jarbas — fora desta v1, como foi com o
guarda de menção e com a fila do robô de validade.

## A camada de pictogramas (ativação aprovada em 2026-12-07)

Decisão do Fabricio: as evidências **claras** viram **pictogramas
rotulados** nas fichas do diretório — camada própria, "visto em
foto", ao lado dos critérios. Não é veredito, não alimenta
critério nenhum (banheiro de foto é WC, não é o banho/onsen da
ficha) e não muda nenhum PODE/NÃO PODE/NÃO DIZ.

- `ativacao_pictogramas.py` lê `evidencias.json`, fica só com
  as claras (uma foto por rótulo e estação), grava o campo
  `pictogramas_foto` nas fichas (`diretorio/wave-*.json`) e o
  índice `pictogramas.json` — é do índice que o montador do
  diretório sobrepõe a camada a cada remontagem.
- `amostra-pictogramas.json` é a amostra de conferência (as
  primeiras ativações, com o link de cada foto) pra QA humana.
- `pictogramas-exclusoes.json` é a lista da QA: evidência clara
  que a foto desmente sai da camada, com o motivo — a evidência
  em si continua no `evidencias.json`.
- Primeira ativação (2026-12-07): **94 estações, 164
  pictogramas** (loja 56 · estacionamento 49 · restaurante 41 ·
  área de piquenique 10 · banheiro 8 · dog run 0 — nenhuma
  evidência clara de dog run até aqui; a regra é a mesma e o
  pictograma nasce sozinho quando houver).

## A linha de produção

1. **Colhedor** — para cada estação da fila, baixa a página
   oficial registrada na ficha (`source`, via `mapa_sites` da
   frota) e colhe as fotos (`<img>` + `og:image`), pulando
   enfeite pelo nome do arquivo (a "dieta da visão" da frota:
   logo, botão, banner e placeholder nunca viram foto).
2. **Dedupe por impressão digital** — sha256 (duplicata exata)
   + **dHash de 64 bits** sobre os pixels (Pillow; distância de
   Hamming ≤ 5 = quase-duplicata). Sem Pillow, a reserva
   declarada é sha256 + dimensões do cabeçalho (PNG/JPEG/GIF/
   WebP, lidas sem decodificar). Foto descartada **não gasta
   olho** — e o descarte é contado, com o motivo.
3. **Classificador** — cada foto única vai ao olho com a
   **lista fechada de rótulos**: `dog_run`, `estacionamento`,
   `banheiro`, `area_piquenique`, `loja`, `restaurante`,
   `nenhum_desses`. O olho responde em JSON estruturado
   (rótulo, onde na foto, clareza `clara`/`ambigua`, descrição
   curta). Resposta fora do formato = **ilegível**: contada,
   nunca interpretada.
4. **Procedência** — cada evidência grava estação (id/nome/
   município/wave), rótulo, `url_foto`, `url_pagina`, data,
   olho usado (provedor/modelo), clareza e a descrição do
   olho. Sem `url_foto` ou sem data, o registro é **erro** —
   não grava pela metade.

## O olho (adaptador mínimo, declarado)

A chamada de imagem da frota mora dentro do `hunter.py`
(`gemini_vision_read`) — um monolito que não expõe a chamada
de forma limpa pra importar. `visao/olho.py` é a cola mínima:
**mesmos provedores, mesmos segredos por ambiente, nenhuma
chave nova, nenhum segredo no código**. Rodízio:
Groq (llama-4-scout) → Gemini (a mesma cadeia Flash-Lite do
hunter) → OpenRouter (**só modelo `:free`** — a trava da
frota) → Cloudflare (llama-4-scout). Provedor sem chave não
entra; modelo morto sai da cadeia pelo resto da corrida;
provedor que falha 2 vezes seguidas **descansa** por 10
chamadas e volta pra uma tentativa (disjuntor com volta — e o
rodízio nunca fica vazio havendo chave). Falha de olho guarda
amostra do erro no relatório (`erros_olho_amostra`): corrida
cega se diagnostica pelo relatório, não pelo log.

## A fila e o recorte

Fila = estações dos `diretorio/wave-*.json` (ordem alfabética
do arquivo; estação na ordem do arquivo) com
`pet.verdict == "nao_diz"` e `source` presente. No dia da
construção (2026-12-02): **124 estações** nessa fila.

A varredura é **incremental**: estação processada fica
registrada em `evidencias.json` e é pulada nas corridas
seguintes — cada corrida pega as próximas `MAX_ESTACOES` da
fila. **Primeira varredura (prova): as 30 primeiras da fila**
— 1 de Akita, 27 de Aomori e 2 de Gunma, na ordem declarada.

## Orçamento (declarado no código, `visao/visao.py`)

| Teto | Valor |
|---|---|
| Estações novas por corrida | 30 |
| Chamadas de olho por estação | 6 |
| Chamadas de olho por corrida | 180 |
| Fotos baixadas por estação | 16 |
| Tempo máximo por estação | 240 s |
| Tempo máximo por corrida | 1.500 s |
| Pausa entre buscas | 1 s |

Os relógios existem porque a 1ª fornada provou a necessidade:
há servidor oficial que pinga foto por 40+ minutos — sem
relógio por estação, uma estação só trava a fila inteira; sem
relógio de corrida, a corrida morre no timeout do workflow
sem gravar relatório nenhum. Estação que estoura o relógio é
registrada (`tempo_esgotado_na_estacao`) e a fila anda;
corrida que estoura para com o motivo registrado e o resto
da fila fica pra próxima.

Estourou qualquer teto: para e **registra o motivo** no
relatório. Olho só nas cotas gratuitas da frota — custo ¥0.

## Agenda

Workflow próprio (`.github/workflows/visao.yml`): push em
`visao/**` + **domingo 20:30 JST**, logo depois do refazer de
difíceis (domingo 20:00) — fora do horário das caças, sem
disputar orçamento de leitura com elas. Cada corrida semanal
anda mais 30 estações pela fila.

## Rodar e testar

```bash
python3 -m visao.teste_visao   # testes offline (rede nunca)
python3 -m visao.visao         # uma corrida da varredura
```
