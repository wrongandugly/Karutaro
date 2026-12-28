# Guardião — expirações e idade do banco (2026-12-28)

Sem alerta acionável: nada vencido, nada vencendo em 30 dias, nenhuma deriva de inventário.

## Inventário de secrets (só nomes, nunca valores)

| secret | expira | faixa | workflows | nota |
|---|---|---|---|---|
| ⚪ `CLOUDFLARE_ACCOUNT_ID` | desconhecida | desconhecida | 13 | NÃO DIZ expiração — registrar quando souber |
| ⚪ `CLOUDFLARE_API_TOKEN` | desconhecida | desconhecida | 13 | NÃO DIZ expiração — registrar quando souber |
| ⚪ `EBAY_CLIENT_ID` | desconhecida | desconhecida | 4 | NÃO DIZ expiração — registrar quando souber |
| ⚪ `EBAY_CLIENT_SECRET` | desconhecida | desconhecida | 4 | NÃO DIZ expiração — registrar quando souber |
| ⚪ `ESTAT_APP_ID` | desconhecida | desconhecida | 3 | NÃO DIZ expiração — registrar quando souber |
| ⚪ `GEMINI_API_KEY` | desconhecida | desconhecida | 17 | NÃO DIZ expiração — registrar quando souber |
| ⚪ `GITHUB_TOKEN` | desconhecida | desconhecida | 14 | automático do Actions, nasce e morre na corrida |
| ⚪ `GROQ_API_KEY` | desconhecida | desconhecida | 16 | NÃO DIZ expiração — registrar quando souber |
| ⚪ `JINA_API_KEY` | desconhecida | desconhecida | 10 | NÃO DIZ expiração — registrar quando souber |
| ⚪ `MLIT_API_KEY` | desconhecida | desconhecida | 1 | NÃO DIZ expiração — registrar quando souber |
| ⚪ `MONTAGEM_DISPATCH_TOKEN` | desconhecida | desconhecida | 3 | token de dispatch da montagem — conferir se é PAT com validade |
| ⚪ `NASA_FIRMS_KEY` | desconhecida | desconhecida | 1 | NÃO DIZ expiração — registrar quando souber |
| ⚪ `OPENROUTER_API_KEY` | desconhecida | desconhecida | 13 | NÃO DIZ expiração — registrar quando souber |
| 🟢 `PAT_GITHUB_JARBAS` | 2027-02-19 | ok | 0 | PAT fine-grained do Jarbas (fora dos workflows; sentinela também avisa) |
| ⚪ `RAKUTEN_APP_ID` | desconhecida | desconhecida | 4 | NÃO DIZ expiração — registrar quando souber |
| ⚪ `SUPABASE_AGAINDEX_SECRET` | desconhecida | desconhecida | 11 | chave secreta do projeto Againdex |
| ⚪ `SUPABASE_EMPRESA_SECRET` | desconhecida | desconhecida | 28 | NÃO DIZ expiração — registrar quando souber (secret do cofre da empresa, usado pela frota; entrou no inventário na revisão de 2026-12-18, era o alerta do guardião) |
| ⚪ `TAVILY_API_KEY` | desconhecida | desconhecida | 3 | NÃO DIZ expiração — registrar quando souber |
| 🟢 `TOKEN_SUPABASE_JARBAS` | 2027-02-28 | ok | 0 | token de gestão Supabase do Jarbas, data aproximada (fora dos workflows) |
| ⚪ `ZAI_API_KEY` | desconhecida | desconhecida | 4 | NÃO DIZ expiração — registrar quando souber; entrou no inventário em 2026-12-15 (antes: sem_inventario, alerta acionável) |

Expiração desconhecida: 18 de 20 — registrar em `guardiao/inventario.json` quando souber (campo `expira`, formato AAAA-MM-DD).

## Idade do banco (dados públicos, sem cofre)

- Fatos: 7627 (validade gerada em 2026-12-23T08:51:42+09:00)
- Fresco 7616 · vencendo 11 · vencido 0 · sem data 0
- Dentro da validade: 100.0%
- Fato mais antigo: 26 dias (fato_estacao, verificado em 2026-11-27)
- Fila de revisita: 0 fato(s)
- Janelas por categoria (dias): {"preco_datado": 30, "politica_local": 180, "nao_diz": 180, "fato_estacao": 365, "procedimento": 365}
- Com citação verbatim: 44.1%
