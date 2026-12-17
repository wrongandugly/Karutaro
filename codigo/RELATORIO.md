# Vigia de código — ronda de saúde do código da frota

Gerado em 2026-12-17 12:50 JST · commit `45ab0571b7` · determinístico, zero LLM/olho.

## Placar da frota

- **Famílias: 31** — 🟢 22 verdes · 🟡 7 amarelas · 🔴 2 vermelhas
- **Workflows YAML: 75/75 válidos** (yaml.safe_load em todos)
- **Import-test: 179/179 módulos importam**
- **Suítes: 96/99 verdes**
- **Achados do padrão salva.py (texto sem encoding): 33**
- **Workflows sem ferramenta do runner (poppler-utils): 0**
- **Workflows com gravação crua (push sem salva.py/retry): 0**
- **Workflows com tradutor fora de ordem (lê página velha): 0**

Leitura: 🟢 tudo passa e sem achados · 🟡 portões passam, mas há achado de codificação ou a família não tem suíte · 🔴 import ou suíte falhou. O vigia **não conserta código alheio** — aponta o vermelho com a prova; conserto é trabalho despachado.

## Por família

### 🟢 algoritmos

- Import-test: 2/2 módulos
- Suíte `algoritmos/teste_painel.py`: ✅ (0.02s)

### 🟢 analise

- Import-test: 18/18 módulos
- Suíte `analise/teste_motor.py`: ✅ (0.04s)
- Suíte `analise/teste_reparos.py`: ✅ (0.08s)

### 🟢 arrumador

- Import-test: 2/2 módulos
- Suíte `arrumador/teste_arrumador.py`: ✅ (0.06s)

### 🟡 avaliacao

- Import-test: 9/9 módulos
- Suíte `avaliacao/ab/teste_ab.py`: ✅ (0.05s)
- Suíte `avaliacao/teste_avaliacao.py`: ✅ (0.06s)
- Suíte `avaliacao/teste_corrida_cliente.py`: ✅ (0.06s)
- Suíte `avaliacao/teste_estatistica.py`: ✅ (0.03s)
- Suíte `avaliacao/teste_relatorio.py`: ✅ (0.03s)
- 🟡 padrão salva.py: `avaliacao/corrida_cliente.py:262` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `avaliacao/corrida_cliente.py:266` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `avaliacao/corrida_cliente.py:269` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `avaliacao/corrida_cliente.py:272` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `avaliacao/corrida_cliente.py:274` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `avaliacao/corrida_cliente.py:164` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `avaliacao/corrida_cliente.py:111` — read_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `avaliacao/corrida_cliente.py:161` — write_text() de texto sem encoding declarado
- Script de entrada (fora do portão de importação, por desenho): `avaliacao/chave_cliente.py`

### 🟢 banhos

- Import-test: 15/15 módulos
- Suíte `banhos/teste_banhos.py`: ✅ (0.08s)
- Suíte `banhos/teste_cafes.py`: ✅ (0.1s)
- Suíte `banhos/teste_confianca.py`: ✅ (0.14s)
- Suíte `banhos/teste_montagem.py`: ✅ (0.04s)
- Suíte `banhos/teste_preco_imagem.py`: ✅ (0.08s)
- Suíte `banhos/teste_preco_imagem_ocr.py`: ✅ (0.09s)
- Suíte `banhos/teste_preco_json.py`: ✅ (0.08s)
- Suíte `banhos/teste_radar_osm.py`: ✅ (0.04s)
- Suíte `banhos/teste_repescagem.py`: ✅ (0.08s)
- Suíte `banhos/teste_varredura_fukushima.py`: ✅ (0.04s)
- Suíte `banhos/teste_varredura_yamagata.py`: ✅ (0.04s)

### 🟡 cacador-links

- Import-test: 1/1 módulos
- Suíte `cacador-links/teste_cacador.py`: ✅ (0.06s)
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:20` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:22` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:23` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:24` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:36` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:19` — write_text() de texto sem encoding declarado

### 🔴 casa

- Import-test: 18/18 módulos
- Suíte `casa/teste_cards_linguas.py`: 🔴 (0.65s)
  - prova: FALHA vigia: JP/EN em dia com a fonte PT | FALHA detector de pack: 5 cartas = 5 caixas, mesa vazia = 0 | FALHAS: ['vigia: JP/EN em dia com a fonte PT', 'detector de pack: 5 cartas = 5 caixas, mesa vazia = 0']
- Suíte `casa/teste_carta_linguas.py`: ✅ (0.07s)
- Suíte `casa/teste_carta_promessa.py`: ✅ (0.02s)
- Suíte `casa/teste_ceu_linguas.py`: ✅ (0.04s)
- Suíte `casa/teste_dinheiro_linguas.py`: ✅ (0.05s)
- Suíte `casa/teste_duelo_linguas.py`: ✅ (0.04s)
- Suíte `casa/teste_ferramentas_linguas.py`: ✅ (0.05s)
- Suíte `casa/teste_garra_linguas.py`: ✅ (0.11s)
- Suíte `casa/teste_karutaro_placar_linguas.py`: ✅ (0.04s)
- Suíte `casa/teste_listas_linguas.py`: ✅ (0.05s)
- Suíte `casa/teste_pet_linguas.py`: ✅ (0.09s)
- Suíte `casa/teste_sofar_linguas.py`: ✅ (0.04s)
- Suíte `casa/teste_survive_tokyo_linguas.py`: ✅ (0.04s)
- Suíte `casa/teste_this_or_that_linguas.py`: ✅ (0.04s)
- Suíte `casa/teste_vale.py`: ✅ (0.05s)
- Suíte `casa/teste_weatherfit_linguas.py`: ✅ (0.08s)

### 🟢 chaves

- Import-test: 4/4 módulos
- Suíte `chaves/teste_chaves.py`: ✅ (0.05s)

### 🟢 codigo

- Import-test: 2/2 módulos
- Suíte `codigo/teste_vigia.py`: ✅ (0.12s)

### 🟢 construtor

- Import-test: 3/3 módulos
- Suíte `construtor/teste_construtor.py`: ✅ (0.22s)

### 🟢 dados

- Import-test: 16/16 módulos
- Suíte `dados/teste_cofre.py`: ✅ (0.04s)
- Suíte `dados/teste_dados.py`: ✅ (0.04s)
- Suíte `dados/teste_genealogia.py`: ✅ (0.04s)
- Suíte `dados/teste_grafo.py`: ✅ (0.05s)
- Suíte `dados/teste_guarda_mencao.py`: ✅ (0.02s)
- Suíte `dados/teste_memoria.py`: ✅ (0.05s)
- Suíte `dados/teste_qualidade.py`: ✅ (0.03s)
- Suíte `dados/teste_torre.py`: ✅ (0.05s)
- Suíte `dados/teste_treino.py`: ✅ (0.05s)
- Suíte `dados/teste_validade.py`: ✅ (0.04s)

### 🟢 diagnostico

- Import-test: 2/2 módulos
- Suíte `diagnostico/teste_diagnostico.py`: ✅ (0.07s)

### 🟢 diretorio

- Import-test: 3/3 módulos
- Suíte `diretorio/teste_estacoes_vigia.py`: ✅ (0.39s)
- Suíte `diretorio/teste_linguas.py`: ✅ (0.03s)

### 🟡 documentos

- Import-test: 3/3 módulos
- Suíte `documentos/teste_documentos.py`: ✅ (0.03s)
- 🟡 padrão salva.py: `documentos/corrida.py:201` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `documentos/corrida.py:205` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `documentos/corrida.py:225` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `documentos/corrida.py:228` — write_text() de texto sem encoding declarado

### 🟡 empresa

- Import-test: 1/1 módulos
- Suíte: ⚠️ família sem suíte de testes

### 🟢 faxina

- Import-test: 3/3 módulos
- Suíte `faxina/teste_faxina.py`: ✅ (0.05s)
- Suíte `faxina/teste_issues_caca.py`: ✅ (0.04s)

### 🟡 guardiao

- Import-test: 2/2 módulos
- Suíte `guardiao/teste_guardiao.py`: ✅ (0.07s)
- 🟡 padrão salva.py: `guardiao/teste_guardiao.py:31` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `guardiao/teste_guardiao.py:81` — write_text() de texto sem encoding declarado

### 🟡 jornal

- Import-test: 2/2 módulos
- Suíte `jornal/teste_jornal.py`: ✅ (0.19s)
- 🟡 padrão salva.py: `jornal/teste_jornal.py:234` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:287` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:185` — read_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:198` — read_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:202` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:207` — read_text() de texto sem encoding declarado

### 🟢 jvgt

- Import-test: 6/6 módulos
- Suíte `jvgt/teste_carteiro.py`: ✅ (0.04s)
- Suíte `jvgt/teste_juiz.py`: ✅ (0.1s)
- Suíte `jvgt/teste_placar_pagina.py`: ✅ (0.03s)

### 🟢 leitor

- Import-test: 7/7 módulos
- Suíte `leitor/teste_leitor.py`: ✅ (0.05s)
- Suíte `leitor/teste_piloto_marcadores.py`: ✅ (0.05s)

### 🟢 listas-fila

- Import-test: 1/1 módulos
- Suíte `listas-fila/teste_coletor.py`: ✅ (0.04s)

### 🟢 papel

- Import-test: 2/2 módulos
- Suíte `papel/teste_papel.py`: ✅ (0.75s)

### 🟢 procedimentos

- Import-test: 8/8 módulos
- Suíte `procedimentos/teste_fabrica.py`: ✅ (0.03s)
- Suíte `procedimentos/teste_procedimentos.py`: ✅ (0.4s)
- Suíte `procedimentos/teste_sondas.py`: ✅ (0.06s)
- Suíte `procedimentos/teste_toquio.py`: ✅ (0.06s)

### 🔴 raiz

- Import-test: 34/34 módulos
- Suíte `test_armadilhas.py`: ✅ (4.03s)
- Suíte `test_dificeis.py`: ✅ (0.13s)
- Suíte `test_licoes.py`: ✅ (0.05s)
- Suíte `test_montagem.py`: ✅ (0.05s)
- Suíte `test_pacote_b.py`: ✅ (3.72s)
- Suíte `test_recaca_exclusao.py`: ✅ (0.11s)
- Suíte `test_vigia_reparos.py`: ✅ (2.58s)
- Suíte `teste_classificador_anuncio.py`: ✅ (0.1s)
- Suíte `teste_coletores.py`: ✅ (0.11s)
- Suíte `teste_gramatica_veredito.py`: ✅ (0.03s)
- Suíte `teste_leitura_texto.py`: ✅ (0.05s)
- Suíte `teste_links_internos.py`: 🔴 (0.15s)
  - prova: LINKS INTERNOS QUEBRADOS: |   casa/ja/cards/index.html: ../../pwa/cards-pt.webmanifest?v=v3 -> casa/pwa/cards-pt.webmanifest |   casa/en/cards/index.html: ../../pwa/cards-pt.webmanifest?v=v3 -> casa/pwa/cards-pt.webmanifest
- Suíte `teste_menu.py`: ✅ (0.08s)
- Suíte `teste_molde.py`: ✅ (0.2s)
- Suíte `teste_parser.py`: ✅ (0.05s)
- Suíte `teste_parser_tabela.py`: ✅ (0.05s)
- Suíte `teste_pwa_salas.py`: 🔴 (0.28s)
  - prova: FALHA vigia PWA salas:
- Suíte `teste_quadro.py`: ✅ (0.02s)
- Suíte `teste_salva.py`: ✅ (0.2s)
- Suíte `teste_seo.py`: ✅ (0.12s)
- Suíte `teste_veiculo_inteiro.py`: ✅ (0.1s)
- Script de entrada (fora do portão de importação, por desenho): `intake.py`

### 🟢 releitor

- Import-test: 2/2 módulos
- Suíte `releitor/teste_releitor.py`: ✅ (0.03s)

### 🟡 reparo

- Import-test: 2/2 módulos
- Suíte `reparo/teste_reparo.py`: ✅ (0.03s)
- 🟡 padrão salva.py: `reparo/reparo.py:114` — open() de texto sem encoding declarado
- 🟡 padrão salva.py: `reparo/reparo.py:115` — open() de texto sem encoding declarado
- 🟡 padrão salva.py: `reparo/reparo.py:109` — open() de texto sem encoding declarado
- 🟡 padrão salva.py: `reparo/reparo.py:124` — open() de texto sem encoding declarado
- 🟡 padrão salva.py: `reparo/teste_reparo.py:32` — open() de texto sem encoding declarado
- 🟡 padrão salva.py: `reparo/teste_reparo.py:11` — open() de texto sem encoding declarado
- 🟡 padrão salva.py: `reparo/teste_reparo.py:13` — open() de texto sem encoding declarado

### 🟢 revisor

- Import-test: 2/2 módulos
- Suíte `revisor/teste_revisor.py`: ✅ (0.06s)

### 🟢 seguranca

- Import-test: 1/1 módulos
- Suíte `seguranca/teste_zelador.py`: ✅ (0.05s)

### 🟢 sentinela

- Import-test: 2/2 módulos
- Suíte `sentinela/teste_sentinela.py`: ✅ (0.04s)

### 🟢 sonda-fachada

- Import-test: 2/2 módulos
- Suíte `sonda-fachada/teste_sonda.py`: ✅ (0.05s)

### 🟢 visao

- Import-test: 4/4 módulos
- Suíte `visao/teste_ativacao_pictogramas.py`: ✅ (0.03s)
- Suíte `visao/teste_visao.py`: ✅ (0.11s)
- Suíte `visao/teste_zai.py`: ✅ (0.04s)

---
Método: os seis portões do vigia — YAML com parser de verdade,
import-test real (não só compilação), suítes de todas as famílias
e o padrão dos incidentes nomeados (ver codigo/README.md).
O vigia nunca apaga nada e só escreve codigo/RELATORIO.md e
codigo/resultado.json.
