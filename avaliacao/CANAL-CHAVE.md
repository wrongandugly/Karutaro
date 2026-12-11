# Canal seguro pra chave do cliente

Nunca chave por e-mail ou chat. O fluxo:

1. Vendida a corrida, geramos um token aleatório e mandamos ao
   cliente o link privado `empresa/chave.html?t=<token>`.
2. A página calcula o sha256 do token no navegador e deposita
   {hash, provedor, modelo, chave} na tabela `corrida_chaves`
   (Supabase, RLS: anon só INSERE — sem select/update/delete;
   provado 2026-12-11: insert 201, select anon 401).
3. O workflow `corrida-cliente.yml` (dispatch manual com o hash,
   nunca o token) busca a chave via service_role
   (`avaliacao/chave_cliente.py`), mascara no log, roda as duas
   condições e APAGA a linha ao fim — mesmo se a corrida falhar.
4. Relatório sai como artefato privado da corrida (30 dias);
   entrega ao cliente é manual assistida nesta fase.

Limites honestos: a chave fica em texto puro na tabela entre o
depósito e o apagamento (protegida por RLS + service_role, HTTPS
no transporte); criptografia em repouso com chave nossa é o
próximo degrau antes de volume. Provedores que o juiz já fala:
gemini, groq, openrouter, cloudflare. OpenAI/Anthropic entram
com cliente novo em provedores.py (obra pequena, sem gesto dele).
Linhas órfãs (depósito sem corrida) devem ser purgadas por idade
— faxina manual por ora, sentinela depois.
