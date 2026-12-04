# Vigia de código — ronda de saúde do código da frota

Gerado em 2026-12-05 05:41 JST · commit `b89dced652` · determinístico, zero LLM/olho.

## Placar da frota

- **Famílias: 16** — 🟢 12 verdes · 🟡 2 amarelas · 🔴 2 vermelhas
- **Workflows YAML: 46/46 válidos** (yaml.safe_load em todos)
- **Import-test: 98/98 módulos importam**
- **Suítes: 37/39 verdes**
- **Achados do padrão salva.py (texto sem encoding): 6**

Leitura: 🟢 tudo passa e sem achados · 🟡 portões passam, mas há achado de codificação ou a família não tem suíte · 🔴 import ou suíte falhou. O vigia **não conserta código alheio** — aponta o vermelho com a prova; conserto é trabalho despachado.

## Por família

### 🟢 analise

- Import-test: 18/18 módulos
- Suíte `analise/teste_motor.py`: ✅ (0.05s)
- Suíte `analise/teste_reparos.py`: ✅ (0.1s)

### 🟢 arrumador

- Import-test: 2/2 módulos
- Suíte `arrumador/teste_arrumador.py`: ✅ (0.16s)

### 🟢 avaliacao

- Import-test: 6/6 módulos
- Suíte `avaliacao/ab/teste_ab.py`: ✅ (0.06s)
- Suíte `avaliacao/teste_avaliacao.py`: ✅ (0.06s)

### 🟢 codigo

- Import-test: 2/2 módulos
- Suíte `codigo/teste_vigia.py`: ✅ (0.15s)

### 🟢 dados

- Import-test: 15/15 módulos
- Suíte `dados/teste_dados.py`: ✅ (0.05s)
- Suíte `dados/teste_genealogia.py`: ✅ (0.05s)
- Suíte `dados/teste_grafo.py`: ✅ (0.07s)
- Suíte `dados/teste_guarda_mencao.py`: ✅ (0.03s)
- Suíte `dados/teste_memoria.py`: ✅ (0.07s)
- Suíte `dados/teste_qualidade.py`: ✅ (0.04s)
- Suíte `dados/teste_torre.py`: ✅ (0.07s)
- Suíte `dados/teste_treino.py`: ✅ (0.06s)
- Suíte `dados/teste_validade.py`: ✅ (0.05s)

### 🔴 diagnostico

- Import-test: 2/2 módulos
- Suíte `diagnostico/teste_diagnostico.py`: 🔴 (0.08s)
  - prova:   FALHA evidência: vivo 544/26 × fixture 648/0 {'falha': 'B2/116: results-116 gravado confirma 648 varridos / 0 fits', 'vivo_results_116': {'swept': 553, 'fits_total': 24, 'swept_at': '2026-12-05T04:40:11+09:00'}, 'fixture_auditoria': {'swept': 648, 'fits_total': 0, 'swept_at': '2026-11-30T12:16:19+09:00'}} | 1 FALHA(S): ['evidência: vivo 544/26 × fixture 648/0']

### 🟢 faxina

- Import-test: 2/2 módulos
- Suíte `faxina/teste_faxina.py`: ✅ (0.06s)

### 🟡 jornal

- Import-test: 2/2 módulos
- Suíte `jornal/teste_jornal.py`: ✅ (0.51s)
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
- Suíte `papel/teste_papel.py`: ✅ (2.02s)

### 🟢 procedimentos

- Import-test: 8/8 módulos
- Suíte `procedimentos/teste_fabrica.py`: ✅ (0.09s)
- Suíte `procedimentos/teste_procedimentos.py`: ✅ (0.54s)
- Suíte `procedimentos/teste_sondas.py`: ✅ (0.39s)
- Suíte `procedimentos/teste_toquio.py`: ✅ (0.08s)

### 🔴 raiz

- Import-test: 26/26 módulos
- Suíte `test_armadilhas.py`: ✅ (3.88s)
- Suíte `test_dificeis.py`: ✅ (0.14s)
- Suíte `test_licoes.py`: ✅ (0.06s)
- Suíte `test_montagem.py`: ✅ (0.04s)
- Suíte `test_pacote_b.py`: 🔴 (4.11s)
  - prova: 1 FALHA(S):
- Suíte `test_vigia_reparos.py`: ✅ (2.62s)
- Suíte `teste_coletores.py`: ✅ (0.13s)
- Suíte `teste_leitura_texto.py`: ✅ (0.06s)
- Suíte `teste_molde.py`: ✅ (24.66s)
- Suíte `teste_parser.py`: ✅ (20.92s)
- Suíte `teste_salva.py`: ✅ (0.21s)
- Script de entrada (fora do portão de importação, por desenho): `intake.py`

### 🟢 revisor

- Import-test: 2/2 módulos
- Suíte `revisor/teste_revisor.py`: ✅ (0.08s)

### 🟢 seguranca

- Import-test: 1/1 módulos
- Suíte `seguranca/teste_zelador.py`: ✅ (0.06s)

### 🟢 visao

- Import-test: 3/3 módulos
- Suíte `visao/teste_visao.py`: ✅ (0.14s)

---
Método: os quatro portões do vigia — YAML com parser de verdade,
import-test real (não só compilação), suítes de todas as famílias
e o padrão dos incidentes nomeados (ver codigo/README.md).
O vigia nunca apaga nada e só escreve codigo/RELATORIO.md e
codigo/resultado.json.
