# Vigia de código — ronda de saúde do código da frota

Gerado em 2026-12-04 10:15 JST · commit `b6a91ca325` · determinístico, zero LLM/olho.

## Placar da frota

- **Famílias: 15** — 🟢 11 verdes · 🟡 2 amarelas · 🔴 2 vermelhas
- **Workflows YAML: 44/44 válidos** (yaml.safe_load em todos)
- **Import-test: 95/95 módulos importam**
- **Suítes: 35/37 verdes**
- **Achados do padrão salva.py (texto sem encoding): 6**

Leitura: 🟢 tudo passa e sem achados · 🟡 portões passam, mas há achado de codificação ou a família não tem suíte · 🔴 import ou suíte falhou. O vigia **não conserta código alheio** — aponta o vermelho com a prova; conserto é trabalho despachado.

## Por família

### 🔴 analise

- Import-test: 18/18 módulos
- Suíte `analise/teste_motor.py`: ✅ (0.04s)
- Suíte `analise/teste_reparos.py`: 🔴 (0.07s)
  - prova: Traceback (most recent call last): |     assert cond, f"FALHOU: {nome}" | AssertionError: FALHOU: B22 regressao Yorozuya custo 2.0

### 🟢 arrumador

- Import-test: 2/2 módulos
- Suíte `arrumador/teste_arrumador.py`: ✅ (0.06s)

### 🟢 avaliacao

- Import-test: 6/6 módulos
- Suíte `avaliacao/ab/teste_ab.py`: ✅ (0.05s)
- Suíte `avaliacao/teste_avaliacao.py`: ✅ (0.07s)

### 🟢 codigo

- Import-test: 2/2 módulos
- Suíte `codigo/teste_vigia.py`: ✅ (0.12s)

### 🟢 dados

- Import-test: 15/15 módulos
- Suíte `dados/teste_dados.py`: ✅ (0.04s)
- Suíte `dados/teste_genealogia.py`: ✅ (0.04s)
- Suíte `dados/teste_grafo.py`: ✅ (0.05s)
- Suíte `dados/teste_guarda_mencao.py`: ✅ (0.02s)
- Suíte `dados/teste_memoria.py`: ✅ (0.05s)
- Suíte `dados/teste_qualidade.py`: ✅ (0.03s)
- Suíte `dados/teste_torre.py`: ✅ (0.05s)
- Suíte `dados/teste_treino.py`: ✅ (0.04s)
- Suíte `dados/teste_validade.py`: ✅ (0.04s)

### 🟢 faxina

- Import-test: 2/2 módulos
- Suíte `faxina/teste_faxina.py`: ✅ (0.13s)

### 🟡 jornal

- Import-test: 2/2 módulos
- Suíte `jornal/teste_jornal.py`: ✅ (0.18s)
- 🟡 padrão salva.py: `jornal/teste_jornal.py:234` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:287` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:185` — read_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:198` — read_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:202` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:207` — read_text() de texto sem encoding declarado

### 🟢 leitor

- Import-test: 7/7 módulos
- Suíte `leitor/teste_leitor.py`: ✅ (0.05s)
- Suíte `leitor/teste_piloto_marcadores.py`: ✅ (0.05s)

### 🟡 mercari-probe

- Import-test: 0/0 módulos
- Suíte: ⚠️ família sem suíte de testes
- Script de entrada (fora do portão de importação, por desenho): `mercari-probe/probe.py`

### 🟢 papel

- Import-test: 2/2 módulos
- Suíte `papel/teste_papel.py`: ✅ (0.84s)

### 🟢 procedimentos

- Import-test: 7/7 módulos
- Suíte `procedimentos/teste_procedimentos.py`: ✅ (0.38s)
- Suíte `procedimentos/teste_sondas.py`: ✅ (0.24s)
- Suíte `procedimentos/teste_toquio.py`: ✅ (0.06s)

### 🔴 raiz

- Import-test: 26/26 módulos
- Suíte `test_armadilhas.py`: ✅ (3.81s)
- Suíte `test_dificeis.py`: ✅ (0.12s)
- Suíte `test_licoes.py`: ✅ (0.04s)
- Suíte `test_montagem.py`: ✅ (0.03s)
- Suíte `test_pacote_b.py`: ✅ (3.92s)
- Suíte `test_vigia_reparos.py`: 🔴 (2.57s)
  - prova: 1 FALHA(S):
- Suíte `teste_coletores.py`: ✅ (0.11s)
- Suíte `teste_leitura_texto.py`: ✅ (0.05s)
- Suíte `teste_molde.py`: ✅ (26.14s)
- Suíte `teste_parser.py`: ✅ (22.05s)
- Suíte `teste_salva.py`: ✅ (0.18s)
- Script de entrada (fora do portão de importação, por desenho): `intake.py`

### 🟢 revisor

- Import-test: 2/2 módulos
- Suíte `revisor/teste_revisor.py`: ✅ (0.06s)

### 🟢 seguranca

- Import-test: 1/1 módulos
- Suíte `seguranca/teste_zelador.py`: ✅ (0.04s)

### 🟢 visao

- Import-test: 3/3 módulos
- Suíte `visao/teste_visao.py`: ✅ (0.1s)

---
Método: os quatro portões do vigia — YAML com parser de verdade,
import-test real (não só compilação), suítes de todas as famílias
e o padrão dos incidentes nomeados (ver codigo/README.md).
O vigia nunca apaga nada e só escreve codigo/RELATORIO.md e
codigo/resultado.json.
