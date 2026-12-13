# Guardião — expirações e idade do banco (2026-12-14)

## ⚠️ Alertas acionáveis

- ZAI_API_KEY: secret usado em 4 workflow(s) sem entrada no inventário — registrar expiração

## Inventário de secrets (só nomes, nunca valores)

| secret | expira | faixa | workflows | nota |
|---|---|---|---|---|
| ⚪ `CLOUDFLARE_ACCOUNT_ID` | desconhecida | desconhecida | 13 |  |
| ⚪ `CLOUDFLARE_API_TOKEN` | desconhecida | desconhecida | 13 |  |
| ⚪ `EBAY_CLIENT_ID` | desconhecida | desconhecida | 4 |  |
| ⚪ `EBAY_CLIENT_SECRET` | desconhecida | desconhecida | 4 |  |
| ⚪ `ESTAT_APP_ID` | desconhecida | desconhecida | 3 |  |
| ⚪ `GEMINI_API_KEY` | desconhecida | desconhecida | 16 |  |
| ⚪ `GITHUB_TOKEN` | desconhecida | desconhecida | 14 | automático do Actions, nasce e morre na corrida |
| ⚪ `GROQ_API_KEY` | desconhecida | desconhecida | 16 |  |
| ⚪ `JINA_API_KEY` | desconhecida | desconhecida | 10 |  |
| ⚪ `MLIT_API_KEY` | desconhecida | desconhecida | 1 |  |
| ⚪ `MONTAGEM_DISPATCH_TOKEN` | desconhecida | desconhecida | 3 | token de dispatch da montagem — conferir se é PAT com validade |
| ⚪ `NASA_FIRMS_KEY` | desconhecida | desconhecida | 1 |  |
| ⚪ `OPENROUTER_API_KEY` | desconhecida | desconhecida | 13 |  |
| 🟢 `PAT_GITHUB_JARBAS` | 2027-02-19 | ok | 0 | PAT fine-grained do Jarbas (fora dos workflows; sentinela também avisa) |
| ⚪ `RAKUTEN_APP_ID` | desconhecida | desconhecida | 4 |  |
| ⚪ `SUPABASE_AGAINDEX_SECRET` | desconhecida | desconhecida | 10 | chave secreta do projeto Againdex |
| ⚪ `TAVILY_API_KEY` | desconhecida | desconhecida | 3 |  |
| 🟢 `TOKEN_SUPABASE_JARBAS` | 2027-02-28 | ok | 0 | token de gestão Supabase do Jarbas, data aproximada (fora dos workflows) |
| 🟠 `ZAI_API_KEY` | desconhecida | sem_inventario | 4 |  |

Expiração desconhecida: 16 de 19 — registrar em `guardiao/inventario.json` quando souber (campo `expira`, formato AAAA-MM-DD).

## Idade do banco (dados públicos, sem cofre)

- Fatos: 6488 (validade gerada em 2026-12-14T02:46:46+09:00)
- Fresco 6488 · vencendo 0 · vencido 0 · sem data 0
- Dentro da validade: 100.0%
- Fato mais antigo: 17 dias (fato_estacao, verificado em 2026-11-27)
- Fila de revisita: 0 fato(s)
- Janelas por categoria (dias): {"preco_datado": 30, "politica_local": 180, "nao_diz": 180, "fato_estacao": 365, "procedimento": 365}
- Com citação verbatim: 43.1%
