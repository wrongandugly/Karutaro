# Supabase Againdex — schema versionado e backup

Auditoria 2026-12-11: o schema vivia só no painel, sem backup.
`schema.sql` é a reconstrução por introspecção (tabelas, RLS,
policies, índices, buckets) do projeto `epfntdlcewejocymrmxh`
em 2026-12-11. Sem segredo nenhum neste arquivo.

## Inventário (2026-12-11)

- 9 tabelas públicas, RLS ligado, 6 policies (anon só INSERT
  nas tabelas de entrada; leitura pública só por views).
- 4 buckets: `jvgt-fotos`, `jvgt-arquivo`, `jvgt-provas`,
  `dados-cofre` — todos privados.
- 1 edge function: `acorda-karutaro` (ACTIVE, verify_jwt=false).
  O corpo volta da API em formato eszip (não é zip comum) e não
  foi recuperado nesta rodada — pendente: exportar o fonte pelo
  painel/CLI e versionar em `supabase/functions/`.

## Restaurar num projeto novo

1. Criar projeto Supabase (gesto do Fabricio) e rodar
   `schema.sql` no SQL editor.
2. Recriar os buckets privados (o SQL já insere os registros).
3. Republicar a edge function e os secrets da frota
   (`SUPABASE_AGAINDEX_SECRET` no GitHub) — gesto do Fabricio.
4. Dados: o cofre `dados-cofre` e as provas `jvgt-provas`
   precisam de cópia própria; schema não é backup de dados.

## Pendente dele

- Exportar o fonte da `acorda-karutaro` (painel → Edge
  Functions → código) pra versionar aqui.
- Decidir backup periódico dos dados dos buckets (hoje: cópia
  única no Supabase free).
