# Guardião — expirações + idade do banco

Robô leve da frota, complementar ao **sentinela** (que já avisa as
2 validades conhecidas em ≤ 30 dias e o silêncio das famílias).
O guardião mantém o **inventário completo** e o **frescor do banco**:

1. **Inventário de secrets** — varre `.github/workflows/*.yml` e
   lista todo NOME de secret referenciado (valor nunca existe no
   repo e nunca é escrito em arquivo/log/issue). Cruza com
   `inventario.json` (editável à mão) e classifica cada um:
   vencido · ≤ 7 dias · ≤ 30 dias · ok · **desconhecida**.
   **Deriva vira alerta:** secret novo sem entrada no inventário,
   ou entrada que nenhum workflow usa mais.
2. **Idade do banco** — a partir dos dados públicos
   `dados/validade.json` + `dados/metricas.json` (sem cofre):
   faixas fresco/vencendo/vencido/sem data, % dentro da validade,
   fato mais antigo, fila de revisita. Arquivo ausente = limitação
   declarada no relatório, nunca chute.

## Como registrar uma expiração

Editar `inventario.json`: campo `expira` no formato `AAAA-MM-DD`
(ou `null` = desconhecida). Entrada com `"manual": true` é chave
que não vive em workflow (ex.: PAT do Jarbas).

## Alerta

Issue única `[guardiao]`, aberta/atualizada só quando há algo
acionável: vencido, vencendo em ≤ 30 dias, ou deriva de
inventário. Expiração desconhecida fica listada no relatório
(não abre issue sozinha, senão ela nunca fecharia).

## Rodar

- Suíte: `python3 -m guardiao.teste_guardiao`
- Corrida: `python3 -m guardiao.guardiao` → grava
  `relatorio.md` + `estado.json` nesta pasta.
- Workflow: `.github/workflows/guardiao.yml`, semanal
  (segunda 07:30 JST = domingo 22:30 UTC) + push na pasta.
  Só `GITHUB_TOKEN`.
