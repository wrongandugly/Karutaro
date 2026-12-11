# Guardião — expirações e idade do banco (2026-12-11)

Sem alerta acionável: nada vencido, nada vencendo em 30 dias, nenhuma deriva de inventário.

## Inventário de secrets (só nomes, nunca valores)

| secret | expira | faixa | workflows | nota |
|---|---|---|---|---|
| ⚪ `CLOUDFLARE_ACCOUNT_ID` | desconhecida | desconhecida | 12 |  |
| ⚪ `CLOUDFLARE_API_TOKEN` | desconhecida | desconhecida | 12 |  |
| ⚪ `EBAY_CLIENT_ID` | desconhecida | desconhecida | 3 |  |
| ⚪ `EBAY_CLIENT_SECRET` | desconhecida | desconhecida | 3 |  |
| ⚪ `ESTAT_APP_ID` | desconhecida | desconhecida | 2 |  |
| ⚪ `GEMINI_API_KEY` | desconhecida | desconhecida | 15 |  |
| ⚪ `GITHUB_TOKEN` | desconhecida | desconhecida | 11 | automático do Actions, nasce e morre na corrida |
| ⚪ `GROQ_API_KEY` | desconhecida | desconhecida | 15 |  |
| ⚪ `JINA_API_KEY` | desconhecida | desconhecida | 10 |  |
| ⚪ `MLIT_API_KEY` | desconhecida | desconhecida | 1 |  |
| ⚪ `MONTAGEM_DISPATCH_TOKEN` | desconhecida | desconhecida | 3 | token de dispatch da montagem — conferir se é PAT com validade |
| ⚪ `NASA_FIRMS_KEY` | desconhecida | desconhecida | 1 |  |
| ⚪ `OPENROUTER_API_KEY` | desconhecida | desconhecida | 12 |  |
| 🟢 `PAT_GITHUB_JARBAS` | 2027-02-19 | ok | 0 | PAT fine-grained do Jarbas (fora dos workflows; sentinela também avisa) |
| ⚪ `RAKUTEN_APP_ID` | desconhecida | desconhecida | 3 |  |
| ⚪ `SUPABASE_AGAINDEX_SECRET` | desconhecida | desconhecida | 8 | chave secreta do projeto Againdex |
| ⚪ `TAVILY_API_KEY` | desconhecida | desconhecida | 3 |  |
| 🟢 `TOKEN_SUPABASE_JARBAS` | 2027-02-28 | ok | 0 | token de gestão Supabase do Jarbas, data aproximada (fora dos workflows) |

Expiração desconhecida: 16 de 18 — registrar em `guardiao/inventario.json` quando souber (campo `expira`, formato AAAA-MM-DD).

## Idade do banco (dados públicos, sem cofre)

- Fatos: 6798 (validade gerada em 2026-12-11T13:01:48+09:00)
- Fresco 6798 · vencendo 0 · vencido 0 · sem data 0
- Dentro da validade: 100.0%
- Fato mais antigo: 14 dias (fato_estacao, verificado em 2026-11-27)
- Fila de revisita: 0 fato(s)
- Janelas por categoria (dias): {"preco_datado": 30, "politica_local": 180, "nao_diz": 180, "fato_estacao": 365, "procedimento": 365}
- Com citação verbatim: 43.0%
