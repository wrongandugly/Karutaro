# Vigia de código — ronda de saúde do código da frota

Gerado em 2026-12-09 05:42 JST · commit `ab5f7296a5` · determinístico, zero LLM/olho.

## Placar da frota

- **Famílias: 18** — 🟢 16 verdes · 🟡 2 amarelas · 🔴 0 vermelhas
- **Workflows YAML: 48/48 válidos** (yaml.safe_load em todos)
- **Import-test: 107/107 módulos importam**
- **Suítes: 45/45 verdes**
- **Achados do padrão salva.py (texto sem encoding): 6**

Leitura: 🟢 tudo passa e sem achados · 🟡 portões passam, mas há achado de codificação ou a família não tem suíte · 🔴 import ou suíte falhou. O vigia **não conserta código alheio** — aponta o vermelho com a prova; conserto é trabalho despachado.

## Por família

### 🟢 analise

- Import-test: 18/18 módulos
- Suíte `analise/teste_motor.py`: ✅ (0.05s)
- Suíte `analise/teste_reparos.py`: ✅ (0.1s)

### 🟢 arrumador

- Import-test: 2/2 módulos
- Suíte `arrumador/teste_arrumador.py`: ✅ (0.08s)

### 🟢 avaliacao

- Import-test: 6/6 módulos
- Suíte `avaliacao/ab/teste_ab.py`: ✅ (0.06s)
- Suíte `avaliacao/teste_avaliacao.py`: ✅ (0.07s)

### 🟢 banhos

- Import-test: 5/5 módulos
- Suíte `banhos/teste_banhos.py`: ✅ (0.1s)
- Suíte `banhos/teste_cafes.py`: ✅ (0.11s)
- Suíte `banhos/teste_montagem.py`: ✅ (0.03s)

### 🟢 codigo

- Import-test: 2/2 módulos
- Suíte `codigo/teste_vigia.py`: ✅ (0.14s)

### 🟢 construtor

- Import-test: 3/3 módulos
- Suíte `construtor/teste_construtor.py`: ✅ (0.3s)

### 🟢 dados

- Import-test: 15/15 módulos
- Suíte `dados/teste_dados.py`: ✅ (0.05s)
- Suíte `dados/teste_genealogia.py`: ✅ (0.06s)
- Suíte `dados/teste_grafo.py`: ✅ (0.07s)
- Suíte `dados/teste_guarda_mencao.py`: ✅ (0.03s)
- Suíte `dados/teste_memoria.py`: ✅ (0.24s)
- Suíte `dados/teste_qualidade.py`: ✅ (0.04s)
- Suíte `dados/teste_torre.py`: ✅ (0.07s)
- Suíte `dados/teste_treino.py`: ✅ (0.06s)
- Suíte `dados/teste_validade.py`: ✅ (0.05s)

### 🟢 diagnostico

- Import-test: 2/2 módulos
- Suíte `diagnostico/teste_diagnostico.py`: ✅ (0.08s)

### 🟢 faxina

- Import-test: 2/2 módulos
- Suíte `faxina/teste_faxina.py`: ✅ (0.06s)

### 🟡 jornal

- Import-test: 2/2 módulos
- Suíte `jornal/teste_jornal.py`: ✅ (0.46s)
- 🟡 padrão salva.py: `jornal/teste_jornal.py:234` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:287` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:185` — read_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:198` — read_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:202` — write_text() de texto sem encoding declarado
- 🟡 padrão salva.py: `jornal/teste_jornal.py:207` — read_text() de texto sem encoding declarado

### 🟢 leitor

- Import-test: 7/7 módulos
- Suíte `leitor/teste_leitor.py`: ✅ (0.07s)
- Suíte `leitor/teste_piloto_marcadores.py`: ✅ (0.06s)

### 🟡 mercari-probe

- Import-test: 0/0 módulos
- Suíte: ⚠️ família sem suíte de testes
- Script de entrada (fora do portão de importação, por desenho): `mercari-probe/probe.py`

### 🟢 papel

- Import-test: 2/2 módulos
- Suíte `papel/teste_papel.py`: ✅ (0.85s)

### 🟢 procedimentos

- Import-test: 8/8 módulos
- Suíte `procedimentos/teste_fabrica.py`: ✅ (0.11s)
- Suíte `procedimentos/teste_procedimentos.py`: ✅ (0.48s)
- Suíte `procedimentos/teste_sondas.py`: ✅ (0.35s)
- Suíte `procedimentos/teste_toquio.py`: ✅ (0.08s)

### 🟢 raiz

- Import-test: 26/26 módulos
- Suíte `test_armadilhas.py`: ✅ (3.99s)
- Suíte `test_dificeis.py`: ✅ (0.29s)
- Suíte `test_licoes.py`: ✅ (0.05s)
- Suíte `test_montagem.py`: ✅ (0.04s)
- Suíte `test_pacote_b.py`: ✅ (4.52s)
- Suíte `test_recaca_exclusao.py`: ✅ (0.13s)
- Suíte `test_vigia_reparos.py`: ✅ (2.62s)
- Suíte `teste_coletores.py`: ✅ (0.13s)
- Suíte `teste_leitura_texto.py`: ✅ (0.06s)
- Suíte `teste_molde.py`: ✅ (31.31s)
- Suíte `teste_parser.py`: ✅ (27.64s)
- Suíte `teste_salva.py`: ✅ (0.42s)
- Script de entrada (fora do portão de importação, por desenho): `intake.py`

### 🟢 revisor

- Import-test: 2/2 módulos
- Suíte `revisor/teste_revisor.py`: ✅ (0.08s)

### 🟢 seguranca

- Import-test: 1/1 módulos
- Suíte `seguranca/teste_zelador.py`: ✅ (0.05s)

### 🟢 visao

- Import-test: 4/4 módulos
- Suíte `visao/teste_ativacao_pictogramas.py`: ✅ (0.04s)
- Suíte `visao/teste_visao.py`: ✅ (0.13s)

---
Método: os quatro portões do vigia — YAML com parser de verdade,
import-test real (não só compilação), suítes de todas as famílias
e o padrão dos incidentes nomeados (ver codigo/README.md).
O vigia nunca apaga nada e só escreve codigo/RELATORIO.md e
codigo/resultado.json.
