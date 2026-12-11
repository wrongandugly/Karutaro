# Auditoria de qualidade do dataset — 2026-12-11

Olho de comprador sobre o banco empacotado (montagem local do
empacotador, mesma que a frota roda). Números reais, sem expor
o banco: o arquivo completo vive no cofre privado.

## O retrato

- **6.797 fatos** — nao_diz 3.835 (56%) · fato_estacao 1.903 ·
  preco_datado 452 · politica_local 343 · procedimento 264.
- **873 fontes distintas**; todo fato tem data de verificação;
  o mais velho tem **14 dias** — nada vencido em nenhuma janela
  (preço 30d, política/NÃO DIZ 180d, estação/procedimento 365d).
- Citação verbatim: 100% em política, estação e procedimento.
  Sem citação: os 3.835 NÃO DIZ (por definição — a procedência
  é fonte conferida + data) e 38 preços de estatística oficial
  (procedência = fonte nomeada + data, declarado nas métricas).
- 421 linhas sem URL: estatística oficial (e-Stat/MAFF/ANRE)
  nasce sem URL por desenho; a fonte nomeada é a procedência.

## O que a montagem já barra (mecânico, provado)

- 307 duplicadas removidas (mesmo fato + mesma URL).
- 116 linhas em quarentena de nome-lixo (erro de página/domínio
  no lugar do nome), listadas nas métricas.
- 2 linhas de fonte barrada expurgadas (Nifty; tif.ne.jp já não
  aparecia) — regeneração não traz de volta.
- 52 linhas de lugares aposentados por decisão registrada.
- Veredito sem citação não entra (contado, nunca maquiado).

## Julgamento — pra decisão, não conserto automático

1. **NÃO DIZ é 56% do banco.** É a assinatura do produto (mede
   alucinação), mas comprador pode ler como "metade vazia". A
   defesa é o benchmark: 40/300 perguntas são NÃO DIZ de
   propósito. Decisão: manter a proporção e vender a leitura,
   ou rebalancear a coleta pras categorias com veredito.
2. **177 fatos repetidos com URLs distintas** (mesma resposta,
   fontes diferentes). Pode ser corroboração (força) ou
   duplicação disfarçada. Amostragem manual antes de vender
   como "corroboração".
3. **42 citações com menos de 5 caracteres** (ex.: "×", "可").
   São verbatim de verdade, mas fracas como prova sozinhas.
   Candidatas a releitura com trecho maior.
4. **Política local é a categoria mais fina** (343) e a mais
   vendável; a leva v2 consumiu 120 dela. A entrada das fichas
   de banhos no empacotador (2026-12-11, +122) aliviou; a
   próxima leva pede coleta nova de política.

## Argumento de venda que os números sustentam

Banco jovem (≤14 dias), fonte nomeada em 100% das linhas,
citação verbatim em 100% do que afirma veredito, exclusões com
motivo+data, e a categoria que ninguém vende: o que a fonte
oficial **não diz**, medido.
