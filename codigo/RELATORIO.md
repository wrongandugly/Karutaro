# Vigia de código — ronda de saúde do código da frota

Gerado em 2026-12-14 05:48 JST · commit `bfea950c32` · determinístico, zero LLM/olho.

## Placar da frota

- **Famílias: 29** — 🟢 22 verdes · 🟡 3 amarelas · 🔴 4 vermelhas
- **Workflows YAML: 67/67 válidos** (yaml.safe_load em todos)
- **Import-test: 165/165 módulos importam**
- **Suítes: 70/87 verdes**
- **Achados do padrão salva.py (texto sem encoding): 26**

Leitura: 🟢 tudo passa e sem achados · 🟡 portões passam, mas há achado de codificação ou a família não tem suíte · 🔴 import ou suíte falhou. O vigia **não conserta código alheio** — aponta o vermelho com a prova; conserto é trabalho despachado.

## Por família

### 🟢 algoritmos

- Import-test: 2/2 módulos
- Suíte `algoritmos/teste_painel.py`: ✅ (0.04s)

### 🟢 analise

- Import-test: 18/18 módulos
- Suíte `analise/teste_motor.py`: ✅ (0.05s)
- Suíte `analise/teste_reparos.py`: ✅ (0.11s)

### 🟢 arrumador

- Import-test: 2/2 módulos
- Suíte `arrumador/teste_arrumador.py`: ✅ (0.08s)

### 🔴 avaliacao

- Import-test: 8/8 módulos
- Suíte `avaliacao/ab/teste_ab.py`: ✅ (0.07s)
- Suíte `avaliacao/teste_avaliacao.py`: ✅ (0.07s)
- Suíte `avaliacao/teste_corrida_cliente.py`: 🔴 (0.07s)
  - prova: FALHAS: ['relatório sem gabarito']
- Suíte `avaliacao/teste_relatorio.py`: ✅ (0.03s)
- 🟡 padrão salva.py: `avaliacao/corrida_cliente.py:228` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `avaliacao/corrida_cliente.py:232` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `avaliacao/corrida_cliente.py:235` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `avaliacao/corrida_cliente.py:238` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `avaliacao/corrida_cliente.py:240` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `avaliacao/corrida_cliente.py:163` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `avaliacao/corrida_cliente.py:110` — read_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `avaliacao/corrida_cliente.py:160` — write_text() de texto sem encoding declarado
- Script de entrada (fora do portão de importação, por desenho): `avaliacao/chave_cliente.py`

### 🟢 banhos

- Import-test: 12/12 módulos
- Suíte `banhos/teste_banhos.py`: ✅ (0.1s)
- Suíte `banhos/teste_cafes.py`: ✅ (0.11s)
- Suíte `banhos/teste_montagem.py`: ✅ (0.04s)
- Suíte `banhos/teste_preco_imagem.py`: ✅ (0.1s)
- Suíte `banhos/teste_preco_imagem_ocr.py`: ✅ (0.11s)
- Suíte `banhos/teste_preco_json.py`: ✅ (0.11s)
- Suíte `banhos/teste_repescagem.py`: ✅ (0.1s)

### 🟡 cacador-links

- Import-test: 1/1 módulos
- Suíte `cacador-links/teste_cacador.py`: ✅ (0.08s)
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:20` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:22` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:23` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:24` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:36` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:19` — write_text() de texto sem encoding declarado

### 🔴 casa

- Import-test: 18/18 módulos
- Suíte `casa/teste_cards_linguas.py`: 🔴 (0.06s)
  - prova: FALHA vigia: JP/EN em dia com a fonte PT | FALHAS: ['vigia: JP/EN em dia com a fonte PT']
- Suíte `casa/teste_carta_linguas.py`: 🔴 (0.05s)
  - prova: FALHA carta/en seletor volta ao PT | FALHA carta PT seletor EN/日本語 | FALHAS: ['vigia: JP/EN em dia com a fonte PT', 'carta/ja seletor volta ao PT', 'carta/en seletor volta ao PT', 'carta PT seletor EN/日本語']
- Suíte `casa/teste_ceu_linguas.py`: 🔴 (0.05s)
  - prova: FALHA ceu/en seletor volta ao PT | FALHA ceu PT seletor EN/日本語 | FALHAS: ['vigia: JP/EN em dia com a fonte PT', 'ceu/ja seletor volta ao PT', 'ceu/en seletor volta ao PT', 'ceu PT seletor EN/日本語']
- Suíte `casa/teste_dinheiro_linguas.py`: 🔴 (0.06s)
  - prova: vale/en marcador '¥400,000'", "vale/en marcador 'REFERENCE PHOTO'", 'vale/en carimbo de versão', 'vale/en seletor volta ao PT', "vale/ja marcador '希望価格'", "vale/ja marcador '40万円'", "vale/ja marcador '参考写真'", 'vale/ja carimbo de versão', 'vale/ja seletor volta ao PT', 'vale/en links locais existem ["\'+KARUTARO+\'", "\'+c.url+\'"]', 'vale/ja links locais existem ["\'+KARUTARO+\'", "\'+c.url+\'"]']
- Suíte `casa/teste_duelo_linguas.py`: 🔴 (0.05s)
  - prova: FALHA vigia: EN/JP em dia com a fonte PT | FALHAS: ['vigia: EN/JP em dia com a fonte PT']
- Suíte `casa/teste_ferramentas_linguas.py`: ✅ (0.06s)
- Suíte `casa/teste_garra_linguas.py`: ✅ (0.41s)
- Suíte `casa/teste_karutaro_placar_linguas.py`: 🔴 (0.06s)
  - prova: FALHA vigia: EN/JP em dia com as fontes PT | FALHAS: ['vigia: EN/JP em dia com as fontes PT']
- Suíte `casa/teste_listas_linguas.py`: 🔴 (0.05s)
  - prova: のある温泉'", "listas/ja marcador '無料シャワーのカフェ'", "listas/ja marcador '2026年12月10日'", 'listas/ja carimbo', 'listas/ja seletor volta ao PT', "listas/en marcador 'Lists born from the proven bank'", "listas/en marcador 'Onsen with a private bath'", "listas/en marcador 'Free-shower cafes'", "listas/en marcador 'Dec 10, 2026'", 'listas/en carimbo', 'listas/en seletor volta ao PT', 'listas PT seletor EN/日本語']
- Suíte `casa/teste_pet_linguas.py`: 🔴 (0.1s)
  - prova: FALHA vigia: JP/EN em dia com a fonte PT | FALHAS: ['vigia: JP/EN em dia com a fonte PT']
- Suíte `casa/teste_sofar_linguas.py`: 🔴 (0.05s)
  - prova: FALHA vigia: JP/EN em dia com a fonte PT | FALHAS: ['vigia: JP/EN em dia com a fonte PT']
- Suíte `casa/teste_survive_tokyo_linguas.py`: 🔴 (0.05s)
  - prova: FALHA vigia: EN/JP em dia com a fonte PT | FALHAS: ['vigia: EN/JP em dia com a fonte PT']
- Suíte `casa/teste_this_or_that_linguas.py`: 🔴 (0.05s)
  - prova: FALHA vigia: EN/JP em dia com a fonte PT | FALHAS: ['vigia: EN/JP em dia com a fonte PT']
- Suíte `casa/teste_vale.py`: ✅ (0.02s)
- Suíte `casa/teste_weatherfit_linguas.py`: 🔴 (0.07s)
  - prova: FALHA vigia: PT/EN/JP em dia com o gerador | FALHAS: ['vigia: PT/EN/JP em dia com o gerador']

### 🟢 chaves

- Import-test: 4/4 módulos
- Suíte `chaves/teste_chaves.py`: ✅ (0.06s)

### 🟢 codigo

- Import-test: 2/2 módulos
- Suíte `codigo/teste_vigia.py`: ✅ (0.16s)

### 🟢 construtor

- Import-test: 3/3 módulos
- Suíte `construtor/teste_construtor.py`: ✅ (0.28s)

### 🟢 dados

- Import-test: 16/16 módulos
- Suíte `dados/teste_cofre.py`: ✅ (0.06s)
- Suíte `dados/teste_dados.py`: ✅ (0.06s)
- Suíte `dados/teste_genealogia.py`: ✅ (0.06s)
- Suíte `dados/teste_grafo.py`: ✅ (0.07s)
- Suíte `dados/teste_guarda_mencao.py`: ✅ (0.03s)
- Suíte `dados/teste_memoria.py`: ✅ (0.06s)
- Suíte `dados/teste_qualidade.py`: ✅ (0.04s)
- Suíte `dados/teste_torre.py`: ✅ (0.07s)
- Suíte `dados/teste_treino.py`: ✅ (0.06s)
- Suíte `dados/teste_validade.py`: ✅ (0.05s)

### 🟢 diagnostico

- Import-test: 2/2 módulos
- Suíte `diagnostico/teste_diagnostico.py`: ✅ (0.08s)

### 🟢 diretorio

- Import-test: 2/2 módulos
- Suíte `diretorio/teste_linguas.py`: ✅ (0.03s)

### 🟡 documentos

- Import-test: 3/3 módulos
- Suíte `documentos/teste_documentos.py`: ✅ (0.03s)
- 🟡 padrão salva.py: `documentos/corrida.py:201` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `documentos/corrida.py:205` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `documentos/corrida.py:225` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `documentos/corrida.py:228` — write_text() de texto sem encoding declarado

### 🟢 faxina

- Import-test: 2/2 módulos
- Suíte `faxina/teste_faxina.py`: ✅ (0.06s)

### 🔴 guardiao

- Import-test: 1/1 módulos
- Suíte `guardiao/teste_guardiao.py`: 🔴 (0.08s)
  - prova: Traceback (most recent call last): | ModuleNotFoundError: No module named 'guardiao.guardiao'; 'guardiao' is not a package
- 🟡 padrão salva.py: `guardiao/teste_guardiao.py:31` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `guardiao/teste_guardiao.py:81` — write_text() de texto sem encoding declarado

### 🟡 jornal

- Import-test: 2/2 módulos
- Suíte `jornal/teste_jornal.py`: ✅ (0.26s)
- 🟡 padrão salva.py: `jornal/teste_jornal.py:234` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:287` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:185` — read_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:198` — read_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:202` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:207` — read_text() de texto sem encoding declarado

### 🟢 jvgt

- Import-test: 4/4 módulos
- Suíte `jvgt/teste_carteiro.py`: ✅ (0.06s)
- Suíte `jvgt/teste_juiz.py`: ✅ (0.13s)

### 🟢 leitor

- Import-test: 7/7 módulos
- Suíte `leitor/teste_leitor.py`: ✅ (0.07s)
- Suíte `leitor/teste_piloto_marcadores.py`: ✅ (0.06s)

### 🟢 listas-fila

- Import-test: 1/1 módulos
- Suíte `listas-fila/teste_coletor.py`: ✅ (0.05s)

### 🟢 papel

- Import-test: 2/2 módulos
- Suíte `papel/teste_papel.py`: ✅ (0.81s)

### 🟢 procedimentos

- Import-test: 8/8 módulos
- Suíte `procedimentos/teste_fabrica.py`: ✅ (0.11s)
- Suíte `procedimentos/teste_procedimentos.py`: ✅ (0.48s)
- Suíte `procedimentos/teste_sondas.py`: ✅ (0.33s)
- Suíte `procedimentos/teste_toquio.py`: ✅ (0.08s)

### 🔴 raiz

- Import-test: 33/33 módulos
- Suíte `test_armadilhas.py`: ✅ (3.89s)
- Suíte `test_dificeis.py`: ✅ (0.15s)
- Suíte `test_licoes.py`: ✅ (0.06s)
- Suíte `test_montagem.py`: ✅ (0.05s)
- Suíte `test_pacote_b.py`: ✅ (4.15s)
- Suíte `test_recaca_exclusao.py`: 🔴 (0.13s)
  - prova: 1 FALHA(S):
- Suíte `test_vigia_reparos.py`: ✅ (2.64s)
- Suíte `teste_classificador_anuncio.py`: ✅ (0.15s)
- Suíte `teste_coletores.py`: ✅ (0.14s)
- Suíte `teste_gramatica_veredito.py`: ✅ (0.04s)
- Suíte `teste_leitura_texto.py`: ✅ (0.06s)
- Suíte `teste_menu.py`: 🔴 (0.1s)
  - prova: MENU V3 FALHOU:
- Suíte `teste_molde.py`: ✅ (144.21s)
- Suíte `teste_parser.py`: ✅ (137.6s)
- Suíte `teste_parser_tabela.py`: ✅ (0.06s)
- Suíte `teste_quadro.py`: ✅ (0.03s)
- Suíte `teste_salva.py`: ✅ (0.21s)
- Suíte `teste_seo.py`: 🔴 (0.14s)
  - prova: FALHA vigia SEO:
- Suíte `teste_veiculo_inteiro.py`: ✅ (0.13s)
- Script de entrada (fora do portão de importação, por desenho): `intake.py`

### 🟢 releitor

- Import-test: 2/2 módulos
- Suíte `releitor/teste_releitor.py`: ✅ (0.04s)

### 🟢 revisor

- Import-test: 2/2 módulos
- Suíte `revisor/teste_revisor.py`: ✅ (0.08s)

### 🟢 seguranca

- Import-test: 1/1 módulos
- Suíte `seguranca/teste_zelador.py`: ✅ (0.05s)

### 🟢 sentinela

- Import-test: 2/2 módulos
- Suíte `sentinela/teste_sentinela.py`: ✅ (0.06s)

### 🟢 sonda-fachada

- Import-test: 1/1 módulos
- Suíte `sonda-fachada/teste_sonda.py`: ✅ (0.06s)

### 🟢 visao

- Import-test: 4/4 módulos
- Suíte `visao/teste_ativacao_pictogramas.py`: ✅ (0.04s)
- Suíte `visao/teste_visao.py`: ✅ (0.14s)
- Suíte `visao/teste_zai.py`: ✅ (0.05s)

---
Método: os quatro portões do vigia — YAML com parser de verdade,
import-test real (não só compilação), suítes de todas as famílias
e o padrão dos incidentes nomeados (ver codigo/README.md).
O vigia nunca apaga nada e só escreve codigo/RELATORIO.md e
codigo/resultado.json.
