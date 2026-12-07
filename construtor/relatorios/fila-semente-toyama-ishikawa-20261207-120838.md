# Relatório do construtor — fila-semente-toyama-ishikawa

- Receita: `construtor/receitas/fila-semente-toyama-ishikawa.md` (classe fila-semente)
- Título: Fila-semente de banhos de Toyama + Ishikawa (listas oficiais de turismo)
- Início: 2026-12-07T12:08:38+09:00 · Fim: 2026-12-07T12:12:59+09:00
- **Desfecho: PRONTO**

## Fontes e portão de termos
- **とやま観光ナビ (富山県観光連盟 公式サイト)** (www.info-toyama.com): aprovada — robots sem proibição pras entradas (robots.txt: HTTP 200)
- **ほっと石川旅ねっと (石川県観光連盟 公式サイト)** (www.hot-ishikawa.jp): aprovada — robots.txt status 404 (sem regras declaradas) (robots.txt: HTTP 404)

## Olho
- cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct: 21 chamada(s)
- Total: 28 chamada(s) (teto 28)
- falha: groq/openai/gpt-oss-120b: Limite: HTTP 429: {"error":{"message":"Rate limit reached for model `openai/gpt-oss-120b` in organization `org_01m8g16wpjedpv8vjd8z89fqvt` service tier `on_demand` on tokens per 
- falha: groq/qwen/qwen3.8-27b: Limite: HTTP 429: {"error":{"message":"Request too large for model `qwen/qwen3.8-27b` in organization `org_01m8g16wpjedpv8vjd8z89fqvt` service tier `on_demand` on output tokens p
- falha: groq/openai/gpt-oss-20b: Limite: HTTP 429: {"error":{"message":"Rate limit reached for model `openai/gpt-oss-20b` in organization `org_01m8g16wpjedpv8vjd8z89fqvt` service tier `on_demand` on tokens per d
- falha: gemini/gemini-3.1-flash-lite: Limite: HTTP 429: {
  "error": {
    "code": 429,
    "message": "You exceeded your current quota, please check your plan and billing details. For more information on this error,
- falha: gemini/gemini-2.5-flash-lite: Indisponivel: HTTP 404: {
  "error": {
    "code": 404,
    "message": "This model models/gemini-2.5-flash-lite is no longer available to new users. Please update your code to use mode
- falha: gemini/gemini-3.8-flash: ErroProvedor: rede: TimeoutError: The read operation timed out
- falha: openrouter/nvidia/nemotron-3-ultra-550b-a55b:free: Limite: HTTP 429: {"error":{"message":"Rate limit exceeded: free-models-per-day. Add 10 credits to unlock 1000 free model requests per day: https://openrouter.ai/settings/credits

## Limites
- Páginas buscadas: 32 (teto 40)
- Candidatos julgados: 24 (teto 24)
- Tempo máximo da receita: 1500s

## Confirmados
- **黒部・宇奈月温泉 やまのは** — 黒部市 (富山県) · oficial: https://yamanoha.orixhotelsandresorts.com/ · lista: https://www.info-toyama.com/attractions/103252
- **神通峡春日温泉 富の環（旧：ゆ～とりあ越中）** — 富山市 (富山県) · oficial: https://tominowa.jp/ · lista: https://www.info-toyama.com/attractions/102895
- **小川温泉元湯ホテルおがわ** — 下新川郡朝日町 (富山県) · oficial: http://www.ogawaonsen.co.jp/ · lista: https://www.info-toyama.com/attractions/80003
- **雨晴温泉 磯はなび** — 高岡市 (富山県) · oficial: https://www.isohanabi.jp/ · lista: https://www.info-toyama.com/attractions/90124
- **和倉温泉総湯** — 七尾市 (石川県) · oficial: http://www.wakura.or.jp · lista: https://www.hot-ishikawa.jp/spot/detail_6802.html
- **辰口温泉総湯 里山の湯** — 能美市 (石川県) · oficial: http://www.city.nomi.ishikawa.jp/toshi/satoyamanoyu.html · lista: https://www.hot-ishikawa.jp/spot/detail_5757.html
- **粟津温泉総湯** — 小松市 (石川県) · oficial: http://www.komatsuguide.jp/index.php/spot/detail/76/5/1/ · lista: https://www.hot-ishikawa.jp/spot/detail_10912.html
- **ねぶた温泉 海游 能登の庄** — 輪島市 (石川県) · oficial: http://www.notonosho.co.jp/ · lista: https://www.hot-ishikawa.jp/spot/detail_6072.html
- **珠洲温泉 のとじ荘** — 珠洲市 (石川県) · oficial: http://www.notojiso.com · lista: https://www.hot-ishikawa.jp/spot/detail_5634.html
- **湯涌温泉** — 金沢市 (石川県) · oficial: http://www.yuwaku.gr.jp/ · lista: https://www.hot-ishikawa.jp/spot/detail_6721.html
- **千里浜なぎさ温泉 里湯ちりはま** — 羽咋郡宝達志水町 (石川県) · oficial: https://www.hodatsushimizu.jp/kanko/kanko/2/1462.html · lista: https://www.hot-ishikawa.jp/spot/detail_21337.html

## Excluídos (com motivo)
- https://www.info-toyama.com/attractions/80001: olho: não é uma casa concreta (Página de região de onsen, não de uma casa de banho específica)
- https://www.info-toyama.com/attractions/103349: olho: não é uma casa concreta (Página de uma instalação concreta, mas não menciona日帰り入浴)
- https://www.info-toyama.com/attractions/80004: sem âncora 公式 externa válida — URL oficial não confirmada, não entra
- https://www.info-toyama.com/attractions/80009: olho: não é uma casa concreta (Página de região de onsen, não de uma casa de banho específica)
- https://www.info-toyama.com/attractions/80029: olho: não é uma casa concreta (Não é uma casa de banho de uso diurno, mas sim um resort com opções de hospedagem e spa)
- https://www.info-toyama.com/attractions/21025: olho: não é uma casa concreta (Página de região/área de onsen inteira, não é uma casa de banho específica)
- https://www.info-toyama.com/attractions/80005: sem âncora 公式 externa válida — URL oficial não confirmada, não entra
- https://www.info-toyama.com/attractions/41112: olho: sem evidência de uso diurno (não menciona日帰り入浴)
- https://www.info-toyama.com/attractions/41018: olho: não é uma casa concreta (Página de uma atração turística, não é uma casa de banho específica)
- https://www.hot-ishikawa.jp/spot/detail_18425.html: olho: não é uma casa concreta (Página não descreve uma casa de banho de uso diurno, mas sim um local com uma atração de Pokémon; não há menção a 日帰り入浴)
- https://www.hot-ishikawa.jp/spot/detail_6670.html: olho: não é uma casa concreta (Página de apresentação de uma área/região de onsen, não de uma casa de banho específica; e não há menção a 日帰り入浴)
- https://www.hot-ishikawa.jp/spot/detail_5569.html: sem âncora 公式 externa válida — URL oficial não confirmada, não entra
- https://www.hot-ishikawa.jp/spot/detail_6656.html: olho: não é uma casa concreta (Página de região de onsen, não de uma casa de banho específica)
- https://www.hot-ishikawa.jp/spot/detail_21182.html: fora do teto de candidatos da receita (não julgado)
- https://www.hot-ishikawa.jp/spot/detail_4958.html: fora do teto de candidatos da receita (não julgado)
- https://www.hot-ishikawa.jp/spot/detail_6505.html: fora do teto de candidatos da receita (não julgado)
- https://www.hot-ishikawa.jp/spot/detail_6539.html: fora do teto de candidatos da receita (não julgado)
- https://www.hot-ishikawa.jp/spot/detail_20225.html: fora do teto de candidatos da receita (não julgado)
- https://www.hot-ishikawa.jp/spot/detail_21233.html: fora do teto de candidatos da receita (não julgado)
- https://www.hot-ishikawa.jp/spot/detail_5191.html: fora do teto de candidatos da receita (não julgado)
- https://www.hot-ishikawa.jp/spot/detail_4553.html: fora do teto de candidatos da receita (não julgado)
- https://www.hot-ishikawa.jp/spot/detail_6722.html: fora do teto de candidatos da receita (não julgado)
- https://www.hot-ishikawa.jp/spot/detail_4855.html: fora do teto de candidatos da receita (não julgado)
- https://www.hot-ishikawa.jp/spot/detail_10943.html: fora do teto de candidatos da receita (não julgado)
- https://www.hot-ishikawa.jp/spot/detail_6658.html: fora do teto de candidatos da receita (não julgado)
- https://www.hot-ishikawa.jp/spot/detail_6342.html: fora do teto de candidatos da receita (não julgado)
- https://www.hot-ishikawa.jp/spot/detail_5684.html: fora do teto de candidatos da receita (não julgado)

## Entrega
- `banhos/fila-toyama-ishikawa.json` gravada com 11 lugar(es).
