-- Schema do Supabase Againdex (ref epfntdlcewejocymrmxh)
-- Gerado por introspecção em 2026-12-11 (auditoria: schema vivia
-- só no painel, sem backup). Reconstrução fiel de tabelas,
-- RLS, policies, índices e buckets; sem segredo nenhum.

create table if not exists public.jornal_pedidos (
  id uuid default gen_random_uuid() not null,
  data_nasc date not null,
  criado_em timestamp with time zone default now() not null,
  pronto boolean default false not null
);
create table if not exists public.jvgt_envios (
  id bigint not null,
  envio_id uuid not null,
  tipo text not null,
  foto_path text,
  categoria text,
  verdade text,
  nao_da text,
  criado_em timestamp with time zone default now() not null
);
create table if not exists public.pedidos (
  id uuid default gen_random_uuid() not null,
  criado_em timestamp with time zone default now() not null,
  o_que text not null,
  tipo text default 'produto'::text not null,
  teto_yen integer,
  detalhes text,
  prazo text,
  status text default 'novo'::text not null,
  origem text default 'site'::text not null,
  numero integer
);
create table if not exists public.precos_relatos (
  id uuid default gen_random_uuid() not null,
  criado_em timestamp with time zone default now() not null,
  item text not null,
  preco_yen numeric not null,
  cidade text,
  rotulo text default 'relato-nao-conferido'::text not null
);
create table if not exists public.precos_resumo (
  item text,
  relatos bigint,
  media_yen numeric,
  mediana_yen numeric,
  min_yen numeric,
  max_yen numeric,
  recente timestamp with time zone
);
create table if not exists public.relatos_lugar (
  id uuid default gen_random_uuid() not null,
  criado_em timestamp with time zone default now() not null,
  estacao_chave text not null,
  banho text,
  cachorro text,
  dormiu text,
  quando date default (date_trunc('month'::text, now()))::date not null,
  origem text default 'diretorio'::text not null
);
create table if not exists public.relatos_resumo (
  estacao_chave text,
  relatos bigint,
  banho_sim bigint,
  banho_nao bigint,
  cachorro_sim bigint,
  cachorro_nao bigint,
  dormiu_sim bigint,
  dormiu_nao bigint,
  recente date
);
create table if not exists public.votos (
  id uuid default gen_random_uuid() not null,
  criado_em timestamp with time zone default now() not null,
  dilema text not null,
  escolha text not null,
  sessao text
);
create table if not exists public.votos_resumo (
  dilema text,
  escolha text,
  total bigint
);
alter table public.jornal_pedidos enable row level security;
alter table public.jvgt_envios enable row level security;
alter table public.pedidos enable row level security;
alter table public.precos_relatos enable row level security;
alter table public.relatos_lugar enable row level security;
alter table public.votos enable row level security;

-- policy jornal_pedidos_insert_visitante em jornal_pedidos: INSERT roles={anon}
create policy "jornal_pedidos_insert_visitante" on public.jornal_pedidos for insert
  with check ((pronto = false));
-- policy jvgt_envios_insert_anon em jvgt_envios: INSERT roles={anon}
create policy "jvgt_envios_insert_anon" on public.jvgt_envios for insert
  with check ((((tipo = 'foto'::text) AND (foto_path IS NOT NULL)) OR ((tipo = 'gabarito'::text) AND (verdade IS NOT NULL) AND (length(verdade) > 0))));
-- policy pedidos_insert_visitante em pedidos: INSERT roles={anon}
create policy "pedidos_insert_visitante" on public.pedidos for insert
  with check (((status = 'novo'::text) AND (origem = 'site'::text)));
-- policy precos_insert_visitante em precos_relatos: INSERT roles={anon}
create policy "precos_insert_visitante" on public.precos_relatos for insert
  with check ((rotulo = 'relato-nao-conferido'::text));
-- policy relatos_insert_visitante em relatos_lugar: INSERT roles={anon}
create policy "relatos_insert_visitante" on public.relatos_lugar for insert
  with check ((origem = 'diretorio'::text));
-- policy votos_insert_visitante em votos: INSERT roles={anon}
create policy "votos_insert_visitante" on public.votos for insert
  with check (true);

CREATE UNIQUE INDEX jornal_pedidos_data_nasc_key ON public.jornal_pedidos USING btree (data_nasc);
CREATE UNIQUE INDEX jvgt_envios_envio_tipo_unico ON public.jvgt_envios USING btree (envio_id, tipo);

-- bucket dados-cofre: public=False limite=None mime=None
insert into storage.buckets (id,name,public) values ('dados-cofre','dados-cofre',false) on conflict (id) do nothing;
-- bucket jvgt-arquivo: public=False limite=None mime=None
insert into storage.buckets (id,name,public) values ('jvgt-arquivo','jvgt-arquivo',false) on conflict (id) do nothing;
-- bucket jvgt-fotos: public=False limite=None mime=None
insert into storage.buckets (id,name,public) values ('jvgt-fotos','jvgt-fotos',false) on conflict (id) do nothing;
-- bucket jvgt-provas: public=False limite=None mime=None
insert into storage.buckets (id,name,public) values ('jvgt-provas','jvgt-provas',false) on conflict (id) do nothing;

-- Canal seguro da chave do cliente (corrida paga, 2026-12-11):
-- anon so INSERE; juiz le via service_role e apaga ao fim.
create table if not exists public.corrida_chaves (
  id uuid primary key default gen_random_uuid(),
  corrida_token_hash text not null check (corrida_token_hash ~ '^[0-9a-f]{64}$'),
  provedor text not null check (provedor in ('gemini','groq','openrouter','cloudflare','openai','anthropic','outro')),
  modelo text not null check (char_length(modelo) between 1 and 120),
  chave text not null check (char_length(chave) between 10 and 500),
  criado_em timestamptz not null default now()
);
alter table public.corrida_chaves enable row level security;
create policy "corrida_chaves_insert_anon" on public.corrida_chaves
  for insert to anon with check (true);
revoke all on public.corrida_chaves from anon, authenticated;
grant insert on public.corrida_chaves to anon;
grant select, delete on public.corrida_chaves to service_role;
