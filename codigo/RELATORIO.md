# Vigia de código — ronda de saúde do código da frota

Gerado em 2026-12-25 11:46 JST · commit `0e5baab623` · determinístico, zero LLM/olho.

## Placar da frota

- **Famílias: 31** — 🟢 29 verdes · 🟡 1 amarelas · 🔴 1 vermelhas
- **Workflows YAML: 79/79 válidos** (yaml.safe_load em todos)
- **Import-test: 186/186 módulos importam**
- **Suítes: 106/108 verdes**
- **Achados do padrão salva.py (texto sem encoding): 4**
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

### 🟢 avaliacao

- Import-test: 9/9 módulos
- Suíte `avaliacao/ab/teste_ab.py`: ✅ (0.05s)
- Suíte `avaliacao/teste_avaliacao.py`: ✅ (0.06s)
- Suíte `avaliacao/teste_corrida_cliente.py`: ✅ (0.06s)
- Suíte `avaliacao/teste_estatistica.py`: ✅ (0.03s)
- Suíte `avaliacao/teste_relatorio.py`: ✅ (0.03s)
- Script de entrada (fora do portão de importação, por desenho): `avaliacao/chave_cliente.py`

### 🟢 banhos

- Import-test: 20/20 módulos
- Suíte `banhos/teste_banhos.py`: ✅ (0.08s)
- Suíte `banhos/teste_cafes.py`: ✅ (0.09s)
- Suíte `banhos/teste_confianca.py`: ✅ (0.21s)
- Suíte `banhos/teste_mescla.py`: ✅ (0.03s)
- Suíte `banhos/teste_montagem.py`: ✅ (0.03s)
- Suíte `banhos/teste_preco_imagem.py`: ✅ (0.08s)
- Suíte `banhos/teste_preco_imagem_ocr.py`: ✅ (0.08s)
- Suíte `banhos/teste_preco_json.py`: ✅ (0.08s)
- Suíte `banhos/teste_radar_osm.py`: ✅ (0.04s)
- Suíte `banhos/teste_repescagem.py`: ✅ (0.08s)
- Suíte `banhos/teste_varredura_fukushima.py`: ✅ (0.04s)
- Suíte `banhos/teste_varredura_gunma.py`: ✅ (0.04s)
- Suíte `banhos/teste_varredura_gunma_areas.py`: ✅ (0.02s)
- Suíte `banhos/teste_varredura_ibaraki.py`: ✅ (0.04s)
- Suíte `banhos/teste_varredura_niigata.py`: ✅ (0.04s)
- Suíte `banhos/teste_varredura_yamagata.py`: ✅ (0.04s)

### 🟢 cacador-links

- Import-test: 1/1 módulos
- Suíte `cacador-links/teste_cacador.py`: ✅ (0.06s)

### 🔴 casa

- Import-test: 19/19 módulos
- Suíte `casa/teste_cards_linguas.py`: ✅ (1.32s)
- Suíte `casa/teste_carta_linguas.py`: 🔴 (0.07s)
  - prova: FALHA vigia da promessa: nenhuma promessa vencida no ar | FALHAS: ['vigia da promessa: nenhuma promessa vencida no ar']
- Suíte `casa/teste_carta_promessa.py`: 🔴 (0.02s)
  - prova: FALHA carta: PROMESSA VENCIDA: carta nº 3 era para 2026-12-20T09:00:00+09:00 (JST) e agora é 2026-12-25T11:45:42.836295+09:00 — publicar a edição (declarando o atraso) ou corrigir a promessa pública hoje; não deixar no ar
- Suíte `casa/teste_ceu_linguas.py`: ✅ (0.04s)
- Suíte `casa/teste_dinheiro_linguas.py`: ✅ (0.04s)
- Suíte `casa/teste_duelo_linguas.py`: ✅ (0.04s)
- Suíte `casa/teste_ferramentas_linguas.py`: ✅ (0.04s)
- Suíte `casa/teste_garra_linguas.py`: ✅ (0.1s)
- Suíte `casa/teste_gerar_banco_arte.py`: ✅ (0.04s)
- Suíte `casa/teste_karutaro_placar_linguas.py`: ✅ (0.04s)
- Suíte `casa/teste_listas_linguas.py`: ✅ (0.05s)
- Suíte `casa/teste_pet_linguas.py`: ✅ (0.09s)
- Suíte `casa/teste_sofar_linguas.py`: ✅ (0.04s)
- Suíte `casa/teste_survive_tokyo_linguas.py`: ✅ (0.04s)
- Suíte `casa/teste_this_or_that_linguas.py`: ✅ (0.04s)
- Suíte `casa/teste_vale.py`: ✅ (0.04s)
- Suíte `casa/teste_weatherfit_linguas.py`: ✅ (0.07s)

### 🟢 chaves

- Import-test: 4/4 módulos
- Suíte `chaves/teste_chaves.py`: ✅ (0.04s)

### 🟢 codigo

- Import-test: 2/2 módulos
- Suíte `codigo/teste_vigia.py`: ✅ (0.11s)

### 🟢 construtor

- Import-test: 3/3 módulos
- Suíte `construtor/teste_construtor.py`: ✅ (0.21s)

### 🟢 dados

- Import-test: 16/16 módulos
- Suíte `dados/teste_cofre.py`: ✅ (0.04s)
- Suíte `dados/teste_dados.py`: ✅ (0.04s)
- Suíte `dados/teste_genealogia.py`: ✅ (0.04s)
- Suíte `dados/teste_grafo.py`: ✅ (0.05s)
- Suíte `dados/teste_guarda_mencao.py`: ✅ (0.02s)
- Suíte `dados/teste_memoria.py`: ✅ (0.04s)
- Suíte `dados/teste_qualidade.py`: ✅ (0.03s)
- Suíte `dados/teste_torre.py`: ✅ (0.05s)
- Suíte `dados/teste_treino.py`: ✅ (0.05s)
- Suíte `dados/teste_validade.py`: ✅ (0.04s)

### 🟢 diagnostico

- Import-test: 2/2 módulos
- Suíte `diagnostico/teste_diagnostico.py`: ✅ (0.06s)

### 🟢 diretorio

- Import-test: 3/3 módulos
- Suíte `diretorio/teste_estacoes_vigia.py`: ✅ (0.41s)
- Suíte `diretorio/teste_linguas.py`: ✅ (0.03s)

### 🟢 documentos

- Import-test: 3/3 módulos
- Suíte `documentos/teste_documentos.py`: ✅ (0.02s)

### 🟢 empresa

- Import-test: 1/1 módulos
- Suíte `empresa/teste_cofre_empresa.py`: ✅ (0.06s)

### 🟢 faxina

- Import-test: 3/3 módulos
- Suíte `faxina/teste_faxina.py`: ✅ (0.06s)
- Suíte `faxina/teste_issues_caca.py`: ✅ (0.04s)

### 🟢 guardiao

- Import-test: 2/2 módulos
- Suíte `guardiao/teste_guardiao.py`: ✅ (0.06s)

### 🟢 jornal

- Import-test: 2/2 módulos
- Suíte `jornal/teste_jornal.py`: ✅ (0.18s)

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
- Suíte `papel/teste_papel.py`: ✅ (0.69s)

### 🟢 procedimentos

- Import-test: 8/8 módulos
- Suíte `procedimentos/teste_fabrica.py`: ✅ (0.03s)
- Suíte `procedimentos/teste_procedimentos.py`: ✅ (0.38s)
- Suíte `procedimentos/teste_sondas.py`: ✅ (0.05s)
- Suíte `procedimentos/teste_toquio.py`: ✅ (0.06s)

### 🟡 raiz

- Import-test: 35/35 módulos
- Suíte `test_armadilhas.py`: ✅ (3.81s)
- Suíte `test_caca_sem_url.py`: ✅ (0.1s)
- Suíte `test_dificeis.py`: ✅ (0.12s)
- Suíte `test_licoes.py`: ✅ (0.04s)
- Suíte `test_montagem.py`: ✅ (0.05s)
- Suíte `test_pacote_b.py`: ✅ (3.72s)
- Suíte `test_recaca_exclusao.py`: ✅ (0.1s)
- Suíte `test_vigia_reparos.py`: ✅ (2.57s)
- Suíte `teste_classificador_anuncio.py`: ✅ (0.1s)
- Suíte `teste_coletores.py`: ✅ (0.1s)
- Suíte `teste_estado_frota.py`: ✅ (0.06s)
- Suíte `teste_gramatica_veredito.py`: ✅ (0.03s)
- Suíte `teste_leitura_texto.py`: ✅ (0.05s)
- Suíte `teste_links_internos.py`: ✅ (0.17s)
- Suíte `teste_menu.py`: ✅ (0.1s)
- Suíte `teste_molde.py`: ✅ (0.2s)
- Suíte `teste_parser.py`: ✅ (0.05s)
- Suíte `teste_parser_tabela.py`: ✅ (0.04s)
- Suíte `teste_pwa_salas.py`: ✅ (0.33s)
- Suíte `teste_quadro.py`: ✅ (0.02s)
- Suíte `teste_salva.py`: ✅ (0.19s)
- Suíte `teste_seo.py`: ✅ (0.14s)
- Suíte `teste_veiculo_inteiro.py`: ✅ (0.09s)
- 🟡 padrão salva.py: `estado_frota.py:208` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `estado_frota.py:250` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `estado_frota.py:229` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `teste_estado_frota.py:99` — read_text() de texto sem encoding declarado
- Script de entrada (fora do portão de importação, por desenho): `intake.py`

### 🟢 releitor

- Import-test: 2/2 módulos
- Suíte `releitor/teste_releitor.py`: ✅ (0.03s)

### 🟢 reparo

- Import-test: 2/2 módulos
- Suíte `reparo/teste_reparo.py`: ✅ (0.03s)

### 🟢 revisor

- Import-test: 2/2 módulos
- Suíte `revisor/teste_revisor.py`: ✅ (0.06s)

### 🟢 seguranca

- Import-test: 1/1 módulos
- Suíte `seguranca/teste_zelador.py`: ✅ (0.04s)

### 🟢 sentinela

- Import-test: 2/2 módulos
- Suíte `sentinela/teste_sentinela.py`: ✅ (0.04s)

### 🟢 sonda-fachada

- Import-test: 2/2 módulos
- Suíte `sonda-fachada/teste_sonda.py`: ✅ (0.05s)

### 🟢 visao

- Import-test: 4/4 módulos
- Suíte `visao/teste_ativacao_pictogramas.py`: ✅ (0.03s)
- Suíte `visao/teste_visao.py`: ✅ (0.1s)
- Suíte `visao/teste_zai.py`: ✅ (0.04s)

---
Método: os seis portões do vigia — YAML com parser de verdade,
import-test real (não só compilação), suítes de todas as famílias
e o padrão dos incidentes nomeados (ver codigo/README.md).
O vigia nunca apaga nada e só escreve codigo/RELATORIO.md e
codigo/resultado.json.
