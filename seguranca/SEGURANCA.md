# Segurança de fachada — https://www.eupreciso.com.br/

Corrida: 2026-12-02 20:49 JST · requisições: 8 (teto 15) · só leitura pública, uma passada.

| Conferência | Veredito | Valor observado |
|---|---|---|
| HTTPS/TLS | não conferido | cadeia verificada; emissor e validade nao puderam ser lidos desta rede (aperto direto via Python falhou: SSLError/timeout) |
| Redirecionamento http→https | OK | status 308 → https://www.eupreciso.com.br/ |
| Página inicial | status 429 | status 429: cabeçalhos e cookies NÃO conferidos como os do site (resposta da camada de erro/proteção) |
| Cabeçalho Content-Security-Policy | não conferido | AUSENTE |
| Cabeçalho Strict-Transport-Security | não conferido | AUSENTE |
| Cabeçalho X-Content-Type-Options | não conferido | AUSENTE |
| Cabeçalho Referrer-Policy | não conferido | AUSENTE |
| Cabeçalho Proteção de frame (X-Frame-Options/frame-ancestors) | não conferido | AUSENTE |
| Cookies | não conferido | a resposta não foi a página (ver observação da página inicial) |
| Impressões digitais | informativo | server=Vercel, x-powered-by=None |
| Caminho /.env | não conferido | status 429, tipo text/html; charset=utf-8, tamanho declarado None (corpo descartado sem ler) |
| Caminho /.git/HEAD | não conferido | status 429, tipo text/html; charset=utf-8, tamanho declarado None (corpo descartado sem ler) |
| Caminho /.git/config | não conferido | status 429, tipo text/html; charset=utf-8, tamanho declarado None (corpo descartado sem ler) |
| Caminho /backup.zip | não conferido | status 429, tipo text/html; charset=utf-8, tamanho declarado None (corpo descartado sem ler) |
| Caminho /wp-config.php.bak | não conferido | status 429, tipo text/html; charset=utf-8, tamanho declarado None (corpo descartado sem ler) |
| Caminho /.DS_Store | não conferido | status 429, tipo text/html; charset=utf-8, tamanho declarado None (corpo descartado sem ler) |

## O que NÃO foi conferido
Tudo além da fachada pública: login, formulários, parâmetros, portas, páginas internas, código-fonte, banco de dados. Veredito 'indício' em caminho sensível NÃO é confirmação de exposição — é sinal pra conferência manual de quem é dono do site.
