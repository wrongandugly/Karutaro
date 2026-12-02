# Painel de qualidade — Againdex (braço de dados)

Gerado em 2026-12-02T18:08:35+09:00 pelo robô do painel (dados/qualidade.py). Painel INTERNO — a publicação vem com a vitrine (leaderboard).

Sem nota única de vaidade: cada número abaixo traz a conta aberta e a procedência (arquivo-fonte + data). Métrica cuja base não está nos arquivos entra como **NÃO DIZ** — nunca estimada.

## Dataset e benchmark

- **Versão do dataset:** 1.0 _(fonte: dados/metricas.json, data: 2026-12-02)_
- **Fatos verificados no dataset:** 2901 _(fonte: dados/metricas.json, data: 2026-12-02)_
  - conta: linhas_no_arquivo_dataset = 2901; confere_com_metricas = sim
- **Fatos com citação verbatim (%):** 55.0 _(fonte: dados/metricas.json, data: 2026-12-02)_
  - conta: com_citacao_verbatim = 1596; total_fatos = 2901
  - nota: A conta aberta está na métrica por categoria: fato NÃO DIZ não tem citação por definição (a procedência é a fonte oficial conferida + a data, gravadas em cada linha) e puxa o % geral pra baixo sem ser defeito.
- **Citação verbatim por categoria (%):** politica_local: 100.0; fato_estacao: 100.0; preco_datado: 94.5; nao_diz: 0.0 _(fonte: dados/metricas.json, data: 2026-12-02)_
  - conta: politica_local = total: 79; com_citacao: 79; fato_estacao = total: 1102; com_citacao: 1102; preco_datado = total: 439; com_citacao: 415; nao_diz = total: 1281; com_citacao: 0
  - nota: Preços de estatística oficial (e-Stat/MAFF/ANRE) trazem a linha de crédito oficial como citação quando o arquivo-fonte a registra; os demais trazem fonte nomeada + data como procedência, e isso aparece no % com citação por categoria.
- **Participação do NÃO DIZ (%):** 44.2 _(fonte: dados/metricas.json, data: 2026-12-02)_
  - conta: fatos_nao_diz = 1281; total_fatos = 2901
  - nota: NÃO DIZ não tem citação por definição: a procedência é a fonte oficial conferida + a data da conferência, gravadas em cada linha.
- **Linhas em quarentena (nome-lixo):** 156 _(fonte: dados/metricas.json, data: 2026-12-02)_
  - conta: nomes_distintos = 22; gerador_linhas_ignoradas = 0
  - nota: Nome de lugar que é erro de página/domínio/token não entra no dataset: fica em quarentena, contado e listado nas métricas (guarda nome_lixo, lição de 2026-12-02).
- **Vereditos excluídos por falta de citação:** 2 _(fonte: dados/metricas.json, data: 2026-12-02)_
  - conta: duplicadas_removidas = 14
  - nota: Veredito sem citação verbatim guardada é excluído do dataset e contado — nunca maquiado.
- **Perguntas do benchmark Japan Ground Truth:** 242 _(fonte: dados/benchmark-resumo.json, data: 2026-12-02)_
  - conta: alvo_total = 300; falta_total = 58; por_categoria = politica_local: geradas: 62; alvo: 120; falta: 58; preco_datado: geradas: 80; alvo: 80; falta: 0; fato_estacao: geradas: 60; alvo: 60; falta: 0; nao_diz: geradas: 40; alvo: 40; falta: 0
  - nota: A falta é declarada, nunca preenchida com pergunta inventada: categoria que o banco não enche fica faltando no resumo.
- **Perguntas na amostra grátis:** 50 _(fonte: dados/amostra-50.jsonl, data: 2026-12-02)_
- **Fato verificado mais recente:** 2026-12-02 _(fonte: dados/dataset-v1.jsonl, data: 2026-12-02)_
  - nota: Maior data_verificacao entre as linhas do dataset — o fato mais novo que o banco sustenta.

## Validade dos dados

- **Fatos dentro da validade (%):** 100.0 _(fonte: dados/validade.json, data: 2026-12-02)_
  - conta: fresco = 2901; vencendo = 0; vencido = 0; sem_data_verificacao = 0; total_fatos = 2901; janelas_dias = preco_datado: 30; politica_local: 180; nao_diz: 180; fato_estacao: 365
  - nota: Frescor da evidência pela janela de cada categoria (preço 30d · política 180d · NÃO DIZ 180d · fato de estação 365d). O % sai dos fatos COM data de verificação; fato sem data é classe de problema própria, contada à parte — nunca tratado como fresco.
- **Fatos vencidos — precisam revisitar:** 0 _(fonte: dados/validade.json, data: 2026-12-02)_
  - conta: vencidos_por_categoria = fato_estacao: 0; nao_diz: 0; politica_local: 0; preco_datado: 0
  - nota: Vencido = precisa revisitar, NUNCA 'errado': o fato continua no dataset, sinalizado; a validade mede o frescor da evidência, não a verdade do fato.
- **Fila de revisita:** 0 _(fonte: dados/validade.json, data: 2026-12-02)_
  - conta: paginas_verificadas = 0; paginas_alteradas = 0; paginas_inalteradas = 0; sem_cache = 0; falha_busca = 0; cap_excedido = 0
  - nota: A fila é a saída do robô de validade; ligá-la às prioridades da caça é o passo de ativação (depois do prazo das estações, 2026-12-04). Página alterada só é detectada onde a URL está no cache de portais — o resto é null honesto (sem_cache), nunca chute.
- **Verificação mais antiga do banco:** 2026-11-27 _(fonte: dados/validade.json, data: 2026-12-02)_
  - conta: fato = FARMUS 木島平 — especialidade: Arroz Kijimadaira (木島平米), marca premiada: a página oficial diz que é o イチ押し (recomendação nº 1) da loja, arroz de marca com ouro consecutivo em concurso internacional de sabor de arroz; também o 名水火口そば; categoria = fato_estacao; idade_dias = 5

## Genealogia dos dados

- **Fatos com cadeia de procedência completa (%):** 100.0 _(fonte: dados/genealogia.json, data: 2026-12-02)_
  - conta: fatos_com_cadeia = 2901; total_fatos = 2901; fatos_sem_ligacao = 0
  - nota: Cadeia completa = a origem do fato foi identificada por CAMPO GRAVADO (ficha de origem por url + nome, ou arquivo-fonte da estatística oficial pela linha reconstruída) — nunca por nome parecido. É o índice reverso do robô de genealogia (dados/genealogia.py): dada uma página-fonte, ele lista os fatos, as fichas e as avaliações que dependem dela.
- **URLs-fonte indexadas na genealogia:** 726 _(fonte: dados/genealogia.json, data: 2026-12-02)_
  - conta: fichas_indexadas = 806; fichas_lidas_sem_fato_no_dataset = 11; perguntas_benchmark_ligadas = 242; perguntas_amostra_ligadas = 50
  - nota: URLs distintas que carregam pelo menos um fato do dataset. Pergunta liga no fato pelo par (resposta_referencia, url) que o gerador grava — igualdade de campo, não semelhança.
- **Fatos sem ligação na genealogia:** 0 _(fonte: dados/genealogia.json, data: 2026-12-02)_
  - conta: por_motivo = 
  - nota: Sem ligação NÃO é erro escondido: é o fato cuja origem não se prova por campo gravado — contado e listado em genealogia.json com o motivo, nunca ligado por chute.

## Memória histórica

- **Retratos datados da memória:** 1 _(fonte: dados/memoria/indice-retratos.json, data: 2026-12-02)_
  - conta: corridas_sem_mudanca = 0; fatos_no_ultimo_retrato = 2771
  - nota: Retrato = estado do dataset congelado com data; dedupe por hash — estado idêntico não gera cópia nova, a corrida fica em sem_mudanca. É a base da consulta temporal do robô de memória (dados/memoria.py).
- **Profundidade da memória (retrato mais antigo):** 2026-12-02 _(fonte: dados/memoria/indice-retratos.json, data: 2026-12-02)_
  - nota: Antes desta data, 'como era' é SEM REGISTRO — a memória nunca reconstrói passado por palpite. (As séries de preço têm profundidade própria, maior: a semanal começa com a coleta e o IPC mensal do e-Stat está gravado em indice-estat.json.)
- **Eventos de mudança registrados:** 12 _(fonte: dados/memoria/eventos.json, data: 2026-12-02)_
  - conta: fontes = changes.json: lida; dados/validade.json: lida; (log de REVISAO): ausente
  - nota: Evento só nasce de fonte gravada: flip de veredito do vigia (changes.json, com antes→depois) e página detectada alterada pelo robô de validade. Fonte ausente (hoje: o log de REVISAO, que não existe em arquivo) entra declarada — nunca inventada.

## Cobertura de estações

- **Estações lidas a fundo (montadas):** 481 _(fonte: diretorio/resumo.json, data: 2026-12-02)_
  - conta: registro_total = 1234; cobertura_pct = 39.0; pendentes = 3; mescladas = 15
  - nota: Data = leitura mais recente registrada nas ondas do diretório (lido_em).
- **Estações por província:** 北海道: 128; 埼玉県: 21; 宮城県: 19; 山形県: 24; 岐阜県: 55; 岩手県: 29; 新潟県: 42; 福島県: 37; 秋田県: 2; 群馬県: 32; 茨城県: 10; 長野県: 54; 青森県: 28 _(fonte: diretorio/resumo.json, data: 2026-12-02)_

## Caça e pilha de difíceis

- **Último turno de caça:** lidas_ok: 2; nao_diz_concluidas: 0; estacionadas: 2 _(fonte: dificeis-resumo.json, data: 2026-12-02)_
  - conta: em = 2026-12-02T08:36:30+09:00; estacionadas_por_motivo = DIVERGENCIA: 1; OUTRO: 1; refaz = não; turnos_registrados = 5
- **Estações estacionadas na pilha (difíceis):** 3 _(fonte: dificeis-resumo.json, data: 2026-12-02)_
  - conta: por_motivo = OUTRO: 2; DIVERGENCIA: 1
  - nota: Estacionada não é perdida: entra na pilha com motivo e espera a passada de refazer (domingo).

## Laço de lições

- **Leituras do laço de lições:** 91 _(fonte: licoes/metricas.json, data: 2026-12-02)_
  - conta: desde = 2026-12-01T21:34:46+09:00
  - nota: Contadores do laço desde a instalação (2026-12-01); o histórico anterior da frota não entra nos totais.
- **Dúvidas escaladas por 100 leituras:** 98.9 _(fonte: licoes/metricas.json, data: 2026-12-02)_
  - conta: doubts_escalated = 90; reads_done = 91
  - nota: Derivada dos TOTAIS do livro, que o laço recalcula dos arquivos-fonte: reads_done = entregas distintas desde `desde`; doubts_escalated = dedos distintos em propostas.json. A série por corrida não é a base: o primeiro ciclo teve corrida gêmea que recontou a mesma janela de leituras (ver 'correcoes' no arquivo-fonte).
- **Invalidações do laço:** 0 _(fonte: licoes/metricas.json, data: 2026-12-02)_
- **Estado das lições:** propostas: 61; promovidas: 0; rejeitadas: 9; seguradas_para_jarbas: 1 _(fonte: licoes/metricas.json, data: 2026-12-02)_
  - nota: Promoção de lição exige gabarito 3/3 sem regressão + canário; promovida = 0 é o portão funcionando, não o laço parado.

## Cesta da vida

- **Última coleta da cesta da vida:** 2026-11-29 13:52 JST _(fonte: indice-vida.json, data: 2026-11-29)_
  - conta: semana_arroz = 2026-11-16/2026-11-22; levantamento_combustivel = 2026-11-24; indice_cesta = 100.0

## Análise

- **Páginas de análise publicadas:** 22 _(fonte: analise/estado/*.json, data: 2026-12-02)_
  - conta: estacionadas = 6; excluidas = 4; feitos_por_fatia = chubu: 3; hoku: 0; hotel: 15; localizador: 0; nishi: 0; transporte: 4
  - nota: Contagem dos estados dos escritores (feitos); estacionada = sem localizador OTA na v1, espera descoberta — não é página quebrada.

### Citação verbatim por categoria — a tabela

| categoria | fatos | com citação | % |
|---|---|---|---|
| politica_local | 79 | 79 | 100.0 |
| fato_estacao | 1102 | 1102 | 100.0 |
| preco_datado | 439 | 415 | 94.5 |
| nao_diz | 1281 | 0 | 0.0 |

Leitura honesta da tabela: politica_local e fato_estacao estão em 100% porque o portão do empacotador exclui veredito sem citação; preco_datado fica abaixo de 100% onde a fonte oficial entra com fonte nomeada + data em vez da linha de crédito; nao_diz é 0% POR DEFINIÇÃO — a procedência do NÃO DIZ é a fonte conferida + a data, não uma frase. É essa categoria que puxa o % geral (55.0%) pra baixo sem ser defeito.
