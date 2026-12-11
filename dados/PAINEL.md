# Painel de qualidade — Againdex (braço de dados)

Gerado em 2026-12-11T19:51:08+09:00 pelo robô do painel (dados/qualidade.py). Painel INTERNO — a publicação vem com a vitrine (leaderboard).

Sem nota única de vaidade: cada número abaixo traz a conta aberta e a procedência (arquivo-fonte + data). Métrica cuja base não está nos arquivos entra como **NÃO DIZ** — nunca estimada.

## Dataset e benchmark

- **Versão do dataset:** 1.0 _(fonte: dados/metricas.json, data: 2026-12-11)_
- **Fatos verificados no dataset:** 6261 _(fonte: dados/metricas.json, data: 2026-12-11)_
  - conta: linhas_no_arquivo_dataset = 6261; confere_com_metricas = sim
- **Fatos com citação verbatim (%):** 43.5 _(fonte: dados/metricas.json, data: 2026-12-11)_
  - conta: com_citacao_verbatim = 2721; total_fatos = 6261
  - nota: A conta aberta está na métrica por categoria: fato NÃO DIZ não tem citação por definição (a procedência é a fonte oficial conferida + a data, gravadas em cada linha) e puxa o % geral pra baixo sem ser defeito.
- **Citação verbatim por categoria (%):** politica_local: 100.0; fato_estacao: 100.0; preco_datado: 91.6; nao_diz: 0.0; procedimento: 100.0 _(fonte: dados/metricas.json, data: 2026-12-11)_
  - conta: politica_local = total: 267; com_citacao: 267; fato_estacao = total: 1776; com_citacao: 1776; preco_datado = total: 452; com_citacao: 414; nao_diz = total: 3502; com_citacao: 0; procedimento = total: 264; com_citacao: 264
  - nota: Preços de estatística oficial (e-Stat/MAFF/ANRE) trazem a linha de crédito oficial como citação quando o arquivo-fonte a registra; os demais trazem fonte nomeada + data como procedência, e isso aparece no % com citação por categoria.
- **Participação do NÃO DIZ (%):** 55.9 _(fonte: dados/metricas.json, data: 2026-12-11)_
  - conta: fatos_nao_diz = 3502; total_fatos = 6261
  - nota: NÃO DIZ não tem citação por definição: a procedência é a fonte oficial conferida + a data da conferência, gravadas em cada linha.
- **Linhas em quarentena (nome-lixo):** 276 _(fonte: dados/metricas.json, data: 2026-12-11)_
  - conta: nomes_distintos = 34; gerador_linhas_ignoradas = 0
  - nota: Nome de lugar que é erro de página/domínio/token não entra no dataset: fica em quarentena, contado e listado nas métricas (guarda nome_lixo, lição de 2026-12-02).
- **Vereditos excluídos por falta de citação:** 0 _(fonte: dados/metricas.json, data: 2026-12-11)_
  - conta: duplicadas_removidas = 307
  - nota: Veredito sem citação verbatim guardada é excluído do dataset e contado — nunca maquiado.
- **Perguntas do benchmark Japan Ground Truth:** 300 _(fonte: dados/benchmark-resumo.json, data: 2026-12-11)_
  - conta: alvo_total = 300; falta_total = 0; por_categoria = politica_local: geradas: 120; alvo: 120; falta: 0; preco_datado: geradas: 80; alvo: 80; falta: 0; fato_estacao: geradas: 60; alvo: 60; falta: 0; nao_diz: geradas: 40; alvo: 40; falta: 0
  - nota: A falta é declarada, nunca preenchida com pergunta inventada: categoria que o banco não enche fica faltando no resumo.
- **Perguntas na amostra grátis:** 50 _(fonte: dados/amostra-50.jsonl, data: 2026-12-11)_
- **Fato verificado mais recente:** 2026-12-11 _(fonte: dados/dataset-v1.jsonl, data: 2026-12-11)_
  - nota: Maior data_verificacao entre as linhas do dataset — o fato mais novo que o banco sustenta.

## Validade dos dados

- **Fatos dentro da validade (%):** 100.0 _(fonte: dados/validade.json, data: 2026-12-11)_
  - conta: fresco = 6250; vencendo = 0; vencido = 0; sem_data_verificacao = 0; total_fatos = 6250; janelas_dias = preco_datado: 30; politica_local: 180; nao_diz: 180; fato_estacao: 365; procedimento: 365
  - nota: Frescor da evidência pela janela de cada categoria (preço 30d · política 180d · NÃO DIZ 180d · fato de estação 365d). O % sai dos fatos COM data de verificação; fato sem data é classe de problema própria, contada à parte — nunca tratado como fresco.
- **Fatos vencidos — precisam revisitar:** 0 _(fonte: dados/validade.json, data: 2026-12-11)_
  - conta: vencidos_por_categoria = fato_estacao: 0; nao_diz: 0; politica_local: 0; preco_datado: 0; procedimento: 0
  - nota: Vencido = precisa revisitar, NUNCA 'errado': o fato continua no dataset, sinalizado; a validade mede o frescor da evidência, não a verdade do fato.
- **Fila de revisita:** 0 _(fonte: dados/validade.json, data: 2026-12-11)_
  - conta: paginas_verificadas = 0; paginas_alteradas = 0; paginas_inalteradas = 0; sem_cache = 0; falha_busca = 0; cap_excedido = 0
  - nota: A fila é a saída do robô de validade; ligá-la às prioridades da caça é o passo de ativação (depois do prazo das estações, 2026-12-04). Página alterada só é detectada onde a URL está no cache de portais — o resto é null honesto (sem_cache), nunca chute.
- **Verificação mais antiga do banco:** 2026-11-27 _(fonte: dados/validade.json, data: 2026-12-11)_
  - conta: fato = FARMUS 木島平 — especialidade: Arroz Kijimadaira (木島平米), marca premiada: a página oficial diz que é o イチ押し (recomendação nº 1) da loja, arroz de marca com ouro consecutivo em concurso internacional de sabor de arroz; também o 名水火口そば; categoria = fato_estacao; idade_dias = 14

## Genealogia dos dados

- **Fatos com cadeia de procedência completa (%):** NÃO DIZ — índice do robô de genealogia não encontrado no repo — a genealogia ainda não rodou neste retrato do banco _(fonte: dados/genealogia.json)_
- **URLs-fonte indexadas na genealogia:** NÃO DIZ — índice do robô de genealogia não encontrado no repo — a genealogia ainda não rodou neste retrato do banco _(fonte: dados/genealogia.json)_
- **Fatos sem ligação na genealogia:** NÃO DIZ — índice do robô de genealogia não encontrado no repo — a genealogia ainda não rodou neste retrato do banco _(fonte: dados/genealogia.json)_

## Memória histórica

- **Retratos datados da memória:** 24 _(fonte: dados/memoria/indice-retratos.json, data: 2026-12-11)_
  - conta: corridas_sem_mudanca = 14; fatos_no_ultimo_retrato = 6018
  - nota: Retrato = estado do dataset congelado com data; dedupe por hash — estado idêntico não gera cópia nova, a corrida fica em sem_mudanca. É a base da consulta temporal do robô de memória (dados/memoria.py).
- **Profundidade da memória (retrato mais antigo):** 2026-12-02 _(fonte: dados/memoria/indice-retratos.json, data: 2026-12-11)_
  - nota: Antes desta data, 'como era' é SEM REGISTRO — a memória nunca reconstrói passado por palpite. (As séries de preço têm profundidade própria, maior: a semanal começa com a coleta e o IPC mensal do e-Stat está gravado em indice-estat.json.)
- **Eventos de mudança registrados:** 60 _(fonte: dados/memoria/eventos.json, data: 2026-12-11)_
  - conta: fontes = changes.json: lida; dados/validade.json: lida; (log de REVISAO): ausente
  - nota: Evento só nasce de fonte gravada: flip de veredito do vigia (changes.json, com antes→depois) e página detectada alterada pelo robô de validade. Fonte ausente (hoje: o log de REVISAO, que não existe em arquivo) entra declarada — nunca inventada.

## AGAINDEX Knowledge Graph

- **Nós no AGAINDEX Knowledge Graph:** NÃO DIZ — grafo não encontrado no repo — o robô de grafo ainda não rodou neste retrato do banco _(fonte: dados/grafo.json)_
- **Arestas no AGAINDEX Knowledge Graph:** NÃO DIZ — grafo não encontrado no repo — o robô de grafo ainda não rodou neste retrato do banco _(fonte: dados/grafo.json)_
- **Fatos do dataset presentes no grafo (%):** NÃO DIZ — grafo não encontrado no repo — o robô de grafo ainda não rodou neste retrato do banco _(fonte: dados/grafo.json)_

## AGAINDEX Control Tower

- **Famílias com corrida recente (Control Tower):** 10 _(fonte: dados/torre.json, data: 2026-12-11)_
  - conta: observadas = 10; mudas = 0; em_falha = 1; limiar_silencio_horas = 168
  - nota: Famílias (workflows) cuja última execução no histórico do GitHub Actions está dentro do limiar de silêncio declarado da torre. A torre OBSERVA a operação — nunca controla nem dispara; família sob demanda pode ficar muda legitimamente, 'muda' é sinal pra olhar, não veredito.
- **Saídas órfãs — produzido, nenhum robô consome (Control Tower):** 1 _(fonte: dados/torre.json, data: 2026-12-11)_
  - conta: arquivos = ['dados/relatorio-impacto.json']
  - nota: Saídas INTERMEDIÁRIAS do braço de dados que nenhum robô lê (mapa de fluxo da torre, cruzado com a genealogia). Produtos terminais (dataset, amostra, o próprio painel) e janelas humanas (.md) têm o consumidor fora da frota por desenho — não contam como órfãos.
- **Pendência mais velha da pilha de difíceis (dias):** 7.0 _(fonte: dados/torre.json, data: 2026-12-11)_
  - conta: nome = 道の駅 やどりきテラス　清流の里 (神奈川県足柄上郡松田町); desde = 2026-12-04T12:49:05+09:00; total = 17; acima_do_limiar = 0; limiar_dias = 7
  - nota: Idade da estação estacionada há mais tempo na pilha (por 'primeira_vez' do dificeis.json, lido pela torre). A pilha é trabalho adiado de propósito (refazer de domingo) — a métrica mede o adiamento, não acusa abandono.

## Cobertura de estações

- **Estações lidas a fundo (montadas):** 772 _(fonte: diretorio/resumo.json, data: 2026-12-11)_
  - conta: registro_total = 1234; cobertura_pct = 62.6; pendentes = 15; mescladas = 15
  - nota: Data = leitura mais recente registrada nas ondas do diretório (lido_em).
- **Estações por província:** 三重県: 17; 京都府: 14; 兵庫県: 35; 北海道: 128; 千葉県: 29; 埼玉県: 21; 大阪府: 10; 奈良県: 14; 宮城県: 19; 山形県: 24; 山梨県: 18; 岐阜県: 55; 岩手県: 39; 愛知県: 17; 新潟県: 42; 東京都: 1; 栃木県: 24; 滋賀県: 18; 神奈川県: 6; 福井県: 16; 福島県: 37; 秋田県: 32; 群馬県: 32; 茨城県: 16; 長野県: 54; 青森県: 28; 静岡県: 26 _(fonte: diretorio/resumo.json, data: 2026-12-11)_

## Caça e pilha de difíceis

- **Último turno de caça:** lidas_ok: 3; nao_diz_concluidas: 1; estacionadas: 5 _(fonte: dificeis-resumo.json, data: 2026-12-11)_
  - conta: em = 2026-12-11T18:49:03+09:00; estacionadas_por_motivo = OUTRO: 2; TEMPO: 1; DIVERGENCIA: 1; ANEXO: 1; refaz = não; turnos_registrados = 154
- **Estações estacionadas na pilha (difíceis):** 16 _(fonte: dificeis-resumo.json, data: 2026-12-11)_
  - conta: por_motivo = OUTRO: 9; DIVERGENCIA: 2; SITE_FORA: 3; TEMPO: 1; ANEXO: 1
  - nota: Estacionada não é perdida: entra na pilha com motivo e espera a passada de refazer (domingo).

## Laço de lições

- **Leituras do laço de lições:** 479 _(fonte: licoes/metricas.json, data: 2026-12-11)_
  - conta: desde = 2026-12-01T21:34:46+09:00
  - nota: Contadores do laço desde a instalação (2026-12-01); o histórico anterior da frota não entra nos totais.
- **Dúvidas escaladas por 100 leituras:** 303.8 _(fonte: licoes/metricas.json, data: 2026-12-11)_
  - conta: doubts_escalated = 1455; reads_done = 479
  - nota: Derivada dos TOTAIS do livro, que o laço recalcula dos arquivos-fonte: reads_done = entregas distintas desde `desde`; doubts_escalated = dedos distintos em propostas.json. A série por corrida não é a base: o primeiro ciclo teve corrida gêmea que recontou a mesma janela de leituras (ver 'correcoes' no arquivo-fonte).
- **Invalidações do laço:** 149 _(fonte: licoes/metricas.json, data: 2026-12-11)_
- **Estado das lições:** propostas: 914; promovidas: 1; rejeitadas: 9; seguradas_para_jarbas: 11 _(fonte: licoes/metricas.json, data: 2026-12-11)_
  - nota: Promoção de lição exige gabarito 3/3 sem regressão + canário; promovida = 0 é o portão funcionando, não o laço parado.

## Cesta da vida

- **Última coleta da cesta da vida:** 2026-12-07 11:08 JST _(fonte: indice-vida.json, data: 2026-12-07)_
  - conta: semana_arroz = 2026-11-23/2026-11-29; levantamento_combustivel = 2026-11-30; indice_cesta = 99.8

## Análise

- **Páginas de análise publicadas:** 28 _(fonte: analise/estado/*.json, data: 2026-12-08)_
  - conta: estacionadas = 6; excluidas = 4; feitos_por_fatia = chubu: 3; hoku: 0; hotel: 21; localizador: 0; nishi: 0; transporte: 4
  - nota: Contagem dos estados dos escritores (feitos); estacionada = sem localizador OTA na v1, espera descoberta — não é página quebrada.

### Citação verbatim por categoria — a tabela

| categoria | fatos | com citação | % |
|---|---|---|---|
| politica_local | 267 | 267 | 100.0 |
| fato_estacao | 1776 | 1776 | 100.0 |
| preco_datado | 452 | 414 | 91.6 |
| nao_diz | 3502 | 0 | 0.0 |
| procedimento | 264 | 264 | 100.0 |

Leitura honesta da tabela: politica_local e fato_estacao estão em 100% porque o portão do empacotador exclui veredito sem citação; preco_datado fica abaixo de 100% onde a fonte oficial entra com fonte nomeada + data em vez da linha de crédito; nao_diz é 0% POR DEFINIÇÃO — a procedência do NÃO DIZ é a fonte conferida + a data, não uma frase. É essa categoria que puxa o % geral (43.5%) pra baixo sem ser defeito.
