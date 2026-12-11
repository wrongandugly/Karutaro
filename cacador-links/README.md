# CACADOR — link morto e numero velho

Robo da frota Againdex (2026-12-11). Deterministico, biblioteca padrao
apenas, zero LLM. **Nunca edita pagina** — acusa com prova; quem corrige
e a frente dona da pagina. Complementa faxina (dados) e revisor
(releitura): nenhum dos dois olhava os links das paginas publicas.

## A ronda (semanal, segunda 09:00 JST)

Varre os HTML publicos (`index.html`, `casa/`, `empresa/`, `diretorio/`,
`bem-vindo/`, `cesta/`, `analise/`, `jvgt/placar.html`) e confere:

1. **Link interno** — o arquivo existe no repo? Diretorio resolve para
   `index.html`; `#ancora` precisa existir como `id` no destino.
2. **Link externo** — HEAD leve (GET de reserva), timeout 6s,
   deduplicado, 8 em paralelo no maximo. **403/429 = inconclusivo**
   (bloqueio provavel de robo), nunca "morto".
3. **Numero velho** — contagem colada em palavra-chave
   (fatos/estacoes/banhos/perguntas) comparada com a fonte viva:
   `dados/metricas.json`, `diretorio/resumo.json`, contagem de
   `banhos/fichas/*.json`, `dados/benchmark-v2-resumo.json`.
   Sem fonte viva, sem acusacao. Anos e numeros < 50 nao sao contagem.

## Saidas

- `cacador-links/RELATORIO.md` + `achados.json` (gravados no repo).
- **Uma unica issue** no GitHub (cria na primeira vez, atualiza a mesma
  depois — sem spam), via `GITHUB_TOKEN` do proprio Actions.
- Artefato da corrida com o relatorio.

## Rodar na mao

```bash
python3 cacador-links/teste_cacador.py   # fixtures locais, sem rede
python3 cacador-links/cacador.py         # varredura completa
python3 cacador-links/cacador.py --sem-rede
```
