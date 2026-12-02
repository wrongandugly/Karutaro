# Zelador — robô de segurança de fachada

## O que ele é
Um conferidor determinístico (zero chamadas de olho) que olha um site
**só por fora**, como um navegador comum ao visitar a página inicial, e
grava um relatório datado: certificado, redirecionamento, cabeçalhos de
segurança, bandeiras dos cookies e o estado de uma lista fixa de
caminhos sensíveis clássicos.

## A REGRA DE OURO (o desenho aprovado)
Só leitura de fachada pública. **PROIBIDO, escrito no desenho e no código:**
- tentar login ou qualquer credencial;
- submeter formulário;
- fuzzing de parâmetros ou de caminhos (a lista de caminhos é FIXA e curta);
- varredura de portas;
- crawlear além da página inicial + a lista fixa;
- explorar qualquer achado.

Ritmo de visitante: **no máximo 15 requisições HTTP por alvo**, user-agent
de navegador comum, uma única passada.

Nos caminhos sensíveis, **o corpo da resposta é descartado sem ler** —
o relatório guarda só {caminho, status, content-type, tamanho declarado}.
Status 200 ali vira veredito **"indício de exposição"** (indício, nunca
confirmação): é sinal pra conferência manual de quem é dono do site.

Dos cookies, só nome + bandeiras (Secure/HttpOnly/SameSite) entram no
relatório — **valores nunca**.

## Como pedir uma análise nova
Acrescente a URL raiz canônica do alvo em `ALVOS` no topo de
`zelador.py`, rode `python3 zelador.py` e faça push em `seguranca/**`
(o workflow roda os testes). Saem dois arquivos por corrida:
`relatorio-<host>-<data>.json` (completo) e `SEGURANCA.md` (resumo legível).

## v1 e o futuro
A v1 roda o alvo pedido (2026-12-02: eupreciso.com.br, site de terceiros,
só fachada pública). A **vigilância semanal dos sites do próprio Fabricio**
é a evolução prevista no pacote de publicação — fora desta v1.
