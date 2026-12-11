# Vigia de código — ronda de saúde do código da frota

Gerado em 2026-12-11 11:38 JST · commit `9b0f450efb` · determinístico, zero LLM/olho.

## Placar da frota

- **Famílias: 19** — 🟢 18 verdes · 🟡 1 amarelas · 🔴 0 vermelhas
- **Workflows YAML: 53/53 válidos** (yaml.safe_load em todos)
- **Import-test: 118/118 módulos importam**
- **Suítes: 52/52 verdes**
- **Achados do padrão salva.py (texto sem encoding): 6**

Leitura: 🟢 tudo passa e sem achados · 🟡 portões passam, mas há achado de codificação ou a família não tem suíte · 🔴 import ou suíte falhou. O vigia **não conserta código alheio** — aponta o vermelho com a prova; conserto é trabalho despachado.

## Por família

### 🟢 analise

- Import-test: 18/18 módulos
- Suíte `analise/teste_motor.py`: ✅ (0.06s)
- Suíte `analise/teste_reparos.py`: ✅ (0.12s)

### 🟢 arrumador

- Import-test: 2/2 módulos
- Suíte `arrumador/teste_arrumador.py`: ✅ (0.09s)

### 🟢 avaliacao

- Import-test: 6/6 módulos
- Suíte `avaliacao/ab/teste_ab.py`: ✅ (0.07s)
- Suíte `avaliacao/teste_avaliacao.py`: ✅ (0.08s)

### 🟢 banhos

- Import-test: 10/10 módulos
- Suíte `banhos/teste_banhos.py`: ✅ (0.11s)
- Suíte `banhos/teste_cafes.py`: ✅ (0.13s)
- Suíte `banhos/teste_montagem.py`: ✅ (0.04s)
- Suíte `banhos/teste_preco_imagem.py`: ✅ (0.12s)
- Suíte `banhos/teste_preco_json.py`: ✅ (0.12s)
- Suíte `banhos/teste_repescagem.py`: ✅ (0.11s)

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
- Suíte `diagnostico/teste_diagnostico.py`: ✅ (0.09s)

### 🟢 faxina

- Import-test: 2/2 módulos
- Suíte `faxina/teste_faxina.py`: ✅ (0.07s)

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

- Import-test: 3/3 módulos
- Suíte `jvgt/teste_carteiro.py`: ✅ (0.06s)
- Suíte `jvgt/teste_juiz.py`: ✅ (0.14s)

### 🟢 leitor

- Import-test: 7/7 módulos
- Suíte `leitor/teste_leitor.py`: ✅ (0.08s)
- Suíte `leitor/teste_piloto_marcadores.py`: ✅ (0.07s)

### 🟢 papel

- Import-test: 2/2 módulos
- Suíte `papel/teste_papel.py`: ✅ (1.09s)

### 🟢 procedimentos

- Import-test: 8/8 módulos
- Suíte `procedimentos/teste_fabrica.py`: ✅ (0.14s)
- Suíte `procedimentos/teste_procedimentos.py`: ✅ (0.57s)
- Suíte `procedimentos/teste_sondas.py`: ✅ (0.41s)
- Suíte `procedimentos/teste_toquio.py`: ✅ (0.09s)

### 🟢 raiz

- Import-test: 26/26 módulos
- Suíte `test_armadilhas.py`: ✅ (3.93s)
- Suíte `test_dificeis.py`: ✅ (0.16s)
- Suíte `test_licoes.py`: ✅ (0.06s)
- Suíte `test_montagem.py`: ✅ (0.05s)
- Suíte `test_pacote_b.py`: ✅ (4.25s)
- Suíte `test_recaca_exclusao.py`: ✅ (0.15s)
- Suíte `test_vigia_reparos.py`: ✅ (2.65s)
- Suíte `teste_coletores.py`: ✅ (0.16s)
- Suíte `teste_leitura_texto.py`: ✅ (0.07s)
- Suíte `teste_molde.py`: ✅ (31.81s)
- Suíte `teste_parser.py`: ✅ (31.73s)
- Suíte `teste_salva.py`: ✅ (0.24s)
- Script de entrada (fora do portão de importação, por desenho): `intake.py`

### 🟢 revisor

- Import-test: 2/2 módulos
- Suíte `revisor/teste_revisor.py`: ✅ (0.09s)

### 🟢 seguranca

- Import-test: 1/1 módulos
- Suíte `seguranca/teste_zelador.py`: ✅ (0.06s)

### 🟢 sentinela

- Import-test: 2/2 módulos
- Suíte `sentinela/teste_sentinela.py`: ✅ (0.06s)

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
