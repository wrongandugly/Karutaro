# Fila de listas — receita reutilizável (uma lista nova por semana)

Nasceu em 13/12/2026 com a sala WEEKLY LISTS (casa/listas/). O robô
`coletor.py` roda no workflow `listas-fila.yml` (segundas, 1 item por semana
na rotação B→C→D→E; A fora até o cadastro existir) e escreve `estado.json`.
**O robô nunca publica número na página sozinho**: ele confere o portão de
termos e registra estado; publicar lista é obra conferida (banco vale,
divergência declarada, PT/EN/JP nativos, SEO pelo registro `seo.py`).

## Portão de termos (antes de ler qualquer dado)
1. Ler a página de termos/licença da fonte. Licença que proíbe coleta ou
   republicação comercial = fonte fora, registrada aqui.
2. Registrar fonte + licença + data da conferência no `estado.json`.
3. Dúvida sobe sem chutar: estado `duvida` com motivo; NÃO DIZ nunca vira chute.

## A fila
- **A. Estação de trem com nome mais longo** — 駅データ.jp, CSV gratuito,
  uso comercial permitido (FAQ oficial lido em 13/12/2026). **Gesto pendente
  do Fabricio**: cadastro gratuito de membro pra baixar (o robô não cadastra
  por ele). Ressalva pro denominador: o CSV gratuito exclui estações de
  Shinkansen; declarar na lista ou usar outra fonte.
- **B. Cidade mais quente/fria/chuvosa/nevosa** — JMA 気象庁, normais
  1991–2020 (2020年平年値), PDL1.0 com citação. Coleta pesada: ZIP de
  normais mensais do AMeDAS/estações; régua = média anual por estação,
  universo = estações do arquivo, declarar cobertura.
- **C. Os 64 faróis Meiji** — 海上保安庁 明治期灯台一覧, PDL1.0.
  **Coletado e conferido em 13/12/2026**: `dados-farois-meiji.json`
  (64 itens; ~120 construídos na era Meiji, 64 ainda em função, texto
  oficial). Pronto pra virar lista na sequência semanal.
- **D. Prefeitura com mais estações de trem** — MLIT 国土数値情報 N02,
  rótulo da página do dataset manda (CC BY 4.0 esperado; conferir no portão
  antes de baixar). Régua: estações por prefeitura, declarar ano do dado e
  o que conta como estação (N02 inclui pontos por linha — deduplicar).
- **E. Terra mais cara/barata** — MLIT 国土数値情報 L01 地価公示,
  CC BY 4.0 nas edições recentes (conferir rótulo). Régua: ¥/m² do ponto
  padrão, declarar ano (1º de janeiro) e uso do solo do ponto extremo.

## Formato de toda lista (formato trem)
Universo fechado com denominador honesto · ranking de régua única ·
veredito de uma linha por item · fonte + data em cada número · link pra
ficha quando houver · NÃO DIZ declarado · divergência do resumo declarada.
