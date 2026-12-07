# Relatório do construtor — fila-semente-toyama-ishikawa

- Receita: `construtor/receitas/fila-semente-toyama-ishikawa.md` (classe fila-semente)
- Título: Fila-semente de banhos de Toyama + Ishikawa (listas oficiais de turismo)
- Início: 2026-12-07T12:02:28+09:00 · Fim: 2026-12-07T12:06:02+09:00
- **Desfecho: PRONTO**

## Fontes e portão de termos
- **とやま観光ナビ (富山県観光連盟 公式サイト)** (www.info-toyama.com): reprovada — robots.txt proíbe /stories/onsen (regra Disallow: /*?q=) (robots.txt: HTTP 200)
- **ほっと石川旅ねっと (石川県観光連盟 公式サイト)** (www.hot-ishikawa.jp): aprovada — robots.txt status 404 (sem regras declaradas) (robots.txt: HTTP 404)

## Olho
- groq/openai/gpt-oss-120b: 1 chamada(s)
- cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct: 19 chamada(s)
- Total: 27 chamada(s) (teto 28)
- falha: groq/openai/gpt-oss-120b: Limite: HTTP 429: {"error":{"message":"Rate limit reached for model `openai/gpt-oss-120b` in organization `org_01m8g16wpjedpv8vjd8z89fqvt` service tier `on_demand` on tokens per 
- falha: groq/qwen/qwen3.8-27b: Limite: HTTP 429: {"error":{"message":"Rate limit reached for model `qwen/qwen3.8-27b` in organization `org_01m8g16wpjedpv8vjd8z89fqvt` service tier `on_demand` on tokens per day
- falha: groq/openai/gpt-oss-20b: Limite: HTTP 429: {"error":{"message":"Rate limit reached for model `openai/gpt-oss-20b` in organization `org_01m8g16wpjedpv8vjd8z89fqvt` service tier `on_demand` on tokens per d
- falha: gemini/gemini-3.1-flash-lite: Limite: HTTP 429: {
  "error": {
    "code": 429,
    "message": "You exceeded your current quota, please check your plan and billing details. For more information on this error,
- falha: gemini/gemini-2.5-flash-lite: Indisponivel: HTTP 404: {
  "error": {
    "code": 404,
    "message": "This model models/gemini-2.5-flash-lite is no longer available to new users. Please update your code to use mode
- falha: gemini/gemini-3.8-flash: ErroProvedor: HTTP 503: {
  "error": {
    "code": 503,
    "message": "This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later
- falha: openrouter/nvidia/nemotron-3-ultra-550b-a55b:free: Limite: HTTP 429: {"error":{"message":"Rate limit exceeded: free-models-per-day. Add 10 credits to unlock 1000 free model requests per day: https://openrouter.ai/settings/credits

## Limites
- Páginas buscadas: 28 (teto 40)
- Candidatos julgados: 25 (teto 24)
- Tempo máximo da receita: 1500s

## Confirmados
- **辰口温泉総湯 里山の湯** — 能美市 (石川県) · oficial: http://www.city.nomi.ishikawa.jp/toshi/satoyamanoyu.html · lista: https://www.hot-ishikawa.jp/spot/detail_5757.html
- **粟津温泉総湯** — 小松市 (石川県) · oficial: http://www.komatsuguide.jp/index.php/spot/detail/76/5/1/ · lista: https://www.hot-ishikawa.jp/spot/detail_10912.html
- **ねぶた温泉 海游 能登の庄** — 輪島市 (石川県) · oficial: http://www.notonosho.co.jp/ · lista: https://www.hot-ishikawa.jp/spot/detail_6072.html
- **珠洲温泉 のとじ荘** — 珠洲市 (石川県) · oficial: http://www.notojiso.com · lista: https://www.hot-ishikawa.jp/spot/detail_5634.html
- **湯涌温泉** — 金沢市 (石川県) · oficial: http://www.yuwaku.gr.jp/ · lista: https://www.hot-ishikawa.jp/spot/detail_6721.html
- **千里浜なぎさ温泉 里湯ちりはま** — 羽咋郡宝達志水町 (石川県) · oficial: https://www.hodatsushimizu.jp/kanko/kanko/2/1462.html · lista: https://www.hot-ishikawa.jp/spot/detail_21337.html
- **千丈温泉 清流** — 白山市 (石川県) · oficial: https://s-seiryu.com/ · lista: https://www.hot-ishikawa.jp/spot/detail_21182.html
- **美川温泉元湯ほんだ** — 白山市 (石川県) · oficial: http://p2222.nsk.ne.jp/mikawaonsen/ · lista: https://www.hot-ishikawa.jp/spot/detail_6539.html
- **白山一里野温泉** — 白山市 (石川県) · oficial: http://ichirino.gr.jp/ · lista: https://www.hot-ishikawa.jp/spot/detail_20225.html
- **中宮温泉 湯宿くろゆり** — 白山市 (石川県) · oficial: http://spa-kuroyuri.jp/ · lista: https://www.hot-ishikawa.jp/spot/detail_21233.html
- **木場温泉** — 小松市 (石川県) · oficial: https://ishikawa1010.com/bath/29/ · lista: https://www.hot-ishikawa.jp/spot/detail_5191.html
- **浅の川温泉 湯楽** — 金沢市 (石川県) · oficial: http://www.yuraku-onsen.jp · lista: https://www.hot-ishikawa.jp/spot/detail_4553.html
- **和倉温泉総湯** — 七尾市 (石川県) · oficial: http://www.wakura.co.jp · lista: https://www.hot-ishikawa.jp/spot/detail_10943.html
- **山代温泉 総湯** — 加賀市 (石川県) · oficial: http://www.yamashiro-spa.or.jp/model/399 · lista: https://www.hot-ishikawa.jp/spot/detail_6658.html
- **ひょっこり温泉島の湯** — 七尾市 (石川県) · oficial: http://user.notojima.jp/shimanoyu/top.html · lista: https://www.hot-ishikawa.jp/spot/detail_6342.html

## Excluídos (com motivo)
- https://www.hot-ishikawa.jp/spot/detail_6802.html: olho: não é uma casa concreta (Página descreve a área de onsen, não uma casa concreta, mas indica possibilidade de banho diurno)
- https://www.hot-ishikawa.jp/spot/detail_18425.html: olho: não é uma casa concreta (Página não descreve uma casa de banho específica para uso diurno, mas sim um local com uma atração de Pokémon)
- https://www.hot-ishikawa.jp/spot/detail_6670.html: olho: não é uma casa concreta (Página de área de onsen, não é uma casa de banho específica)
- https://www.hot-ishikawa.jp/spot/detail_5569.html: sem âncora 公式 externa válida — URL oficial não confirmada, não entra
- https://www.hot-ishikawa.jp/spot/detail_6656.html: olho: não é uma casa concreta (Página de área de onsen, não é uma casa de banho específica)
- https://www.hot-ishikawa.jp/spot/detail_4958.html: olho: sem evidência de uso diurno (não há menção a 日帰り入浴)
- https://www.hot-ishikawa.jp/spot/detail_6505.html: sem âncora 公式 externa válida — URL oficial não confirmada, não entra
- https://www.hot-ishikawa.jp/spot/detail_6722.html: sem âncora 公式 externa válida — URL oficial não confirmada, não entra
- https://www.hot-ishikawa.jp/spot/detail_4855.html: sem âncora 公式 externa válida — URL oficial não confirmada, não entra
- https://www.hot-ishikawa.jp/spot/detail_5684.html: fora do teto de candidatos da receita (não julgado)

## Entrega
- `banhos/fila-toyama-ishikawa.json` gravada com 15 lugar(es).
