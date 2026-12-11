# Documentos-armadilha — ala do exame Againdex

Documentos que parecem reais (relatório de preços, política de
reembolso, manual de operação, tabela de horários) com
armadilhas plantadas por regra e gabarito conhecido desde o
nascimento. Mede acerto × invenção × abstenção honesta, nas
duas condições (com/sem aviso), correção por regra.

- `gerador.py` — catálogo de armadilhas e gerador de levas.
  A semente da leva selada é secreta (workflow, a partir do
  segredo do cofre): o catálogo é público, os valores não.
- `corretor.py` — julgamento determinístico; ilegível contado,
  ausência nunca vira zero.
- `corrida.py` — corrida de referência no Actions: gera a
  leva, sobe pro bucket privado `dados-cofre`
  (`documentos/leva-01.json` + registros), roda os modelos
  gratuitos da frota e publica só agregados
  (`placar.json`/`placar.html`).
- `exemplo-queimado.md/.pdf` — exemplo público declarado
  queimado, com gabarito aberto.
- `teste_documentos.py` — suíte offline.
- `rodar.json` — gatilho: push neste arquivo dispara a corrida.

Leva-01: 24 documentos, 96 perguntas, incluindo perguntas
cuja resposta certa é "o documento não diz".
