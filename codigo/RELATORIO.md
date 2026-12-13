# Vigia de código — ronda de saúde do código da frota

Gerado em 2026-12-13 13:20 JST · commit `ed80646522` · determinístico, zero LLM/olho.

## Placar da frota

- **Famílias: 26** — 🟢 21 verdes · 🟡 3 amarelas · 🔴 2 vermelhas
- **Workflows YAML: 60/60 válidos** (yaml.safe_load em todos)
- **Import-test: 146/146 módulos importam**
- **Suítes: 72/74 verdes**
- **Achados do padrão salva.py (texto sem encoding): 26**

Leitura: 🟢 tudo passa e sem achados · 🟡 portões passam, mas há achado de codificação ou a família não tem suíte · 🔴 import ou suíte falhou. O vigia **não conserta código alheio** — aponta o vermelho com a prova; conserto é trabalho despachado.

## Por família

### 🟢 analise

- Import-test: 18/18 módulos
- Suíte `analise/teste_motor.py`: ✅ (0.06s)
- Suíte `analise/teste_reparos.py`: ✅ (0.12s)

### 🟢 arrumador

- Import-test: 2/2 módulos
- Suíte `arrumador/teste_arrumador.py`: ✅ (0.09s)

### 🔴 avaliacao

- Import-test: 8/8 módulos
- Suíte `avaliacao/ab/teste_ab.py`: ✅ (0.07s)
- Suíte `avaliacao/teste_avaliacao.py`: ✅ (0.08s)
- Suíte `avaliacao/teste_corrida_cliente.py`: 🔴 (0.08s)
  - prova: FALHAS: ['relatório sem gabarito']
- Suíte `avaliacao/teste_relatorio.py`: ✅ (0.04s)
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

- Import-test: 10/10 módulos
- Suíte `banhos/teste_banhos.py`: ✅ (0.12s)
- Suíte `banhos/teste_cafes.py`: ✅ (0.13s)
- Suíte `banhos/teste_montagem.py`: ✅ (0.04s)
- Suíte `banhos/teste_preco_imagem.py`: ✅ (0.12s)
- Suíte `banhos/teste_preco_json.py`: ✅ (0.13s)
- Suíte `banhos/teste_repescagem.py`: ✅ (0.12s)

### 🟡 cacador-links

- Import-test: 1/1 módulos
- Suíte `cacador-links/teste_cacador.py`: ✅ (0.09s)
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:20` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:22` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:23` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:24` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:36` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `cacador-links/teste_cacador.py:19` — write_text() de texto sem encoding declarado

### 🟢 casa

- Import-test: 14/14 módulos
- Suíte `casa/teste_cards_linguas.py`: ✅ (0.07s)
- Suíte `casa/teste_carta_linguas.py`: ✅ (0.05s)
- Suíte `casa/teste_ceu_linguas.py`: ✅ (0.06s)
- Suíte `casa/teste_dinheiro_linguas.py`: ✅ (0.08s)
- Suíte `casa/teste_duelo_linguas.py`: ✅ (0.05s)
- Suíte `casa/teste_ferramentas_linguas.py`: ✅ (0.06s)
- Suíte `casa/teste_karutaro_placar_linguas.py`: ✅ (0.06s)
- Suíte `casa/teste_listas_linguas.py`: ✅ (0.05s)
- Suíte `casa/teste_pet_linguas.py`: ✅ (0.12s)
- Suíte `casa/teste_sofar_linguas.py`: ✅ (0.06s)
- Suíte `casa/teste_survive_tokyo_linguas.py`: ✅ (0.06s)
- Suíte `casa/teste_this_or_that_linguas.py`: ✅ (0.06s)
- Suíte `casa/teste_weatherfit_linguas.py`: ✅ (0.07s)

### 🟢 codigo

- Import-test: 2/2 módulos
- Suíte `codigo/teste_vigia.py`: ✅ (0.16s)

### 🟢 construtor

- Import-test: 3/3 módulos
- Suíte `construtor/teste_construtor.py`: ✅ (0.31s)

### 🟢 dados

- Import-test: 16/16 módulos
- Suíte `dados/teste_cofre.py`: ✅ (0.06s)
- Suíte `dados/teste_dados.py`: ✅ (0.06s)
- Suíte `dados/teste_genealogia.py`: ✅ (0.07s)
- Suíte `dados/teste_grafo.py`: ✅ (0.08s)
- Suíte `dados/teste_guarda_mencao.py`: ✅ (0.03s)
- Suíte `dados/teste_memoria.py`: ✅ (0.07s)
- Suíte `dados/teste_qualidade.py`: ✅ (0.05s)
- Suíte `dados/teste_torre.py`: ✅ (0.08s)
- Suíte `dados/teste_treino.py`: ✅ (0.07s)
- Suíte `dados/teste_validade.py`: ✅ (0.06s)

### 🟢 diagnostico

- Import-test: 2/2 módulos
- Suíte `diagnostico/teste_diagnostico.py`: ✅ (0.1s)

### 🟢 diretorio

- Import-test: 2/2 módulos
- Suíte `diretorio/teste_linguas.py`: ✅ (0.04s)

### 🟡 documentos

- Import-test: 3/3 módulos
- Suíte `documentos/teste_documentos.py`: ✅ (0.04s)
- 🟡 padrão salva.py: `documentos/corrida.py:201` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `documentos/corrida.py:205` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `documentos/corrida.py:225` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `documentos/corrida.py:228` — write_text() de texto sem encoding declarado

### 🟢 faxina

- Import-test: 2/2 módulos
- Suíte `faxina/teste_faxina.py`: ✅ (0.07s)

### 🔴 guardiao

- Import-test: 1/1 módulos
- Suíte `guardiao/teste_guardiao.py`: 🔴 (0.09s)
  - prova: Traceback (most recent call last): | ModuleNotFoundError: No module named 'guardiao.guardiao'; 'guardiao' is not a package
- 🟡 padrão salva.py: `guardiao/teste_guardiao.py:31` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `guardiao/teste_guardiao.py:81` — write_text() de texto sem encoding declarado

### 🟡 jornal

- Import-test: 2/2 módulos
- Suíte `jornal/teste_jornal.py`: ✅ (0.27s)
- 🟡 padrão salva.py: `jornal/teste_jornal.py:234` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:287` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:185` — read_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:198` — read_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:202` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:207` — read_text() de texto sem encoding declarado

### 🟢 jvgt

- Import-test: 4/4 módulos
- Suíte `jvgt/teste_carteiro.py`: ✅ (0.06s)
- Suíte `jvgt/teste_juiz.py`: ✅ (0.15s)

### 🟢 leitor

- Import-test: 7/7 módulos
- Suíte `leitor/teste_leitor.py`: ✅ (0.08s)
- Suíte `leitor/teste_piloto_marcadores.py`: ✅ (0.07s)

### 🟢 papel

- Import-test: 2/2 módulos
- Suíte `papel/teste_papel.py`: ✅ (1.03s)

### 🟢 procedimentos

- Import-test: 8/8 módulos
- Suíte `procedimentos/teste_fabrica.py`: ✅ (0.14s)
- Suíte `procedimentos/teste_procedimentos.py`: ✅ (0.58s)
- Suíte `procedimentos/teste_sondas.py`: ✅ (0.41s)
- Suíte `procedimentos/teste_toquio.py`: ✅ (0.09s)

### 🟢 raiz

- Import-test: 27/27 módulos
- Suíte `test_armadilhas.py`: ✅ (3.93s)
- Suíte `test_dificeis.py`: ✅ (0.16s)
- Suíte `test_licoes.py`: ✅ (0.07s)
- Suíte `test_montagem.py`: ✅ (0.06s)
- Suíte `test_pacote_b.py`: ✅ (4.26s)
- Suíte `test_recaca_exclusao.py`: ✅ (0.15s)
- Suíte `test_vigia_reparos.py`: ✅ (2.65s)
- Suíte `teste_coletores.py`: ✅ (0.16s)
- Suíte `teste_leitura_texto.py`: ✅ (0.07s)
- Suíte `teste_molde.py`: ✅ (32.3s)
- Suíte `teste_parser.py`: ✅ (30.51s)
- Suíte `teste_salva.py`: ✅ (0.24s)
- Suíte `teste_seo.py`: ✅ (0.15s)
- Script de entrada (fora do portão de importação, por desenho): `intake.py`

### 🟢 releitor

- Import-test: 2/2 módulos
- Suíte `releitor/teste_releitor.py`: ✅ (0.04s)

### 🟢 revisor

- Import-test: 2/2 módulos
- Suíte `revisor/teste_revisor.py`: ✅ (0.1s)

### 🟢 seguranca

- Import-test: 1/1 módulos
- Suíte `seguranca/teste_zelador.py`: ✅ (0.06s)

### 🟢 sentinela

- Import-test: 2/2 módulos
- Suíte `sentinela/teste_sentinela.py`: ✅ (0.06s)

### 🟢 sonda-fachada

- Import-test: 1/1 módulos
- Suíte `sonda-fachada/teste_sonda.py`: ✅ (0.07s)

### 🟢 visao

- Import-test: 4/4 módulos
- Suíte `visao/teste_ativacao_pictogramas.py`: ✅ (0.04s)
- Suíte `visao/teste_visao.py`: ✅ (0.16s)

---
Método: os quatro portões do vigia — YAML com parser de verdade,
import-test real (não só compilação), suítes de todas as famílias
e o padrão dos incidentes nomeados (ver codigo/README.md).
O vigia nunca apaga nada e só escreve codigo/RELATORIO.md e
codigo/resultado.json.
