#!/usr/bin/env python3
"""KARUTARO e PLACAR nativos EN/JP a partir das fontes PT.

Função e números idênticos nas três línguas; só a moldura escrita é
nativa por língua (rascunho de olho gratuito da frota — Gemini
Flash-Lite, 2 chamadas em 2026-12-12 — revisado em tom e verdade:
nome カルタロ, sem prometer o que a página não faz).
Karutaro: o pedido pode ser escrito na língua da sala; o caçador
traduz a busca como já faz com português. O formulário grava no
mesmo banco (origem "site", igual ao PT). As notas de entrega do
caçador chegam nas palavras dele (português) — a página avisa.
Placar: JVGT + documentos + avaliação, sem gabarito, só notas e
contagens; ausência nunca vira zero (— com causa).
Uso: python3 casa/karutaro_placar_linguas.py [--check]
--check falha se uma fonte PT mudou sem regenerar (vigia de versão
velha; nunca traduz sozinho).
"""
import hashlib, json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESTADO = os.path.join(RAIZ, "casa", "karutaro-placar-linguas-estado.json")
FONTES = {"karutaro": "index.html", "placar": "jvgt/placar.html"}

# moldura nativa: (texto PT exato, EN, JP) — específico antes do genérico
KARUTARO = [
 ('<html lang="pt-BR">', '<html lang="en">', '<html lang="ja">'),
 ('<title>KARUTARO — Você pede. Ele caça.</title>',
  '<title>KARUTARO — You ask. He hunts.</title>',
  '<title>KARUTARO カルタロ — 頼めば、探しに行く。</title>'),
 ('カルタロ · Você pede. Ele caça.',
  'カルタロ · You ask. He hunts.',
  'カルタロ · 頼めば、探しに行く。'),
 ('alt="Karutaro">', 'alt="Karutaro">', 'alt="カルタロ">'),
 ('Pronto pra caçar.', 'Ready to hunt.', '探す準備はできてる。'),
 ('Quadro de procuras · protótipo', 'The want board · prototype', '探しものボード · 試作版'),
 ('● Karutaro carregando…', '● Karutaro is waking up…', '● カルタロ、起きてるところ…'),
 ('aria-label="Língua · Language · 言語"', 'aria-label="Language · Língua · 言語"',
  'aria-label="言語 · Language · Língua"'),
 ('<a href="./" aria-current="true" lang="pt">PT</a><a href="casa/en/karutaro/" lang="en">EN</a><a href="casa/ja/karutaro/" lang="ja">日本語</a>',
  '<a href="../../../" lang="pt">PT</a><a href="./" aria-current="true" lang="en">EN</a><a href="../../ja/karutaro/" lang="ja">日本語</a>',
  '<a href="../../../" lang="pt">PT</a><a href="../../en/karutaro/" lang="en">EN</a><a href="./" aria-current="true" lang="ja">日本語</a>'),
 ('<h2>Falar com o Karutaro</h2>', '<h2>Talk to Karutaro</h2>', '<h2>カルタロに頼む</h2>'),
 ('Diga uma vez o que você quer — comprar um produto ou descobrir um fato. O KARUTARO sai pra caçar na hora que você pede, varre os classificados e leilões do Japão e, nas procuras de fato, lê as páginas oficiais dos lugares. A entrega cai aqui embaixo, nas suas procuras — você não precisa ficar procurando.',
  'Write it once, in your own language: a product you want to buy, or a fact about a place in Japan. Karutaro translates the search himself, sweeps Japanese classifieds and auctions, and for fact hunts reads the places’ official pages. The delivery lands right here, under your hunts — no need to keep searching yourself.',
  '欲しいものも、日本の場所についての事実も、あなたの言葉で一度書くだけ。カルタロが自分で検索を翻訳して、日本のフリマやオークションを探し回り、事実の探しものでは場所の公式ページを読みます。お届けはこのページの下、あなたの探しもののところに届きます。自分で探し続けなくて大丈夫。'),
 ('<div class="lab">O que você quer</div>', '<div class="lab">What you want</div>',
  '<div class="lab">探してほしいもの</div>'),
 ('placeholder="ex.: Nintendo Switch, rodas 225/65R17…"',
  'placeholder="e.g. Nintendo Switch, 225/65R17 wheels…"',
  'placeholder="例：Nintendo Switch、225/65R17のホイール…"'),
 ('<div class="lab">Tipo de procura</div>', '<div class="lab">Kind of hunt</div>',
  '<div class="lab">探しものの種類</div>'),
 ('Produto — comprar algo', 'Product — something to buy', '商品 — 買いたいもの'),
 ('Fato ou lugar — descobrir algo', 'Fact or place — something to find out',
  '事実・場所 — 知りたいこと'),
 ('<div class="lab">Teto (opcional)</div>', '<div class="lab">Ceiling (optional)</div>',
  '<div class="lab">上限（任意）</div>'),
 ('placeholder="¥ — máximo que você paga"',
  'placeholder="¥ — the most you will pay"',
  'placeholder="¥ — 出せる上限"'),
 ('<div class="lab">Detalhes / especificações (opcional)</div>',
  '<div class="lab">Details / specs (optional)</div>',
  '<div class="lab">詳しい条件（任意）</div>'),
 ('placeholder="modelo, tamanho, cor, o que decide…"',
  'placeholder="model, size, colour, what decides it…"',
  'placeholder="型番、サイズ、色、決め手になる条件…"'),
 ('<div class="lab">Precisa até (opcional)</div>',
  '<div class="lab">Needed by (optional)</div>',
  '<div class="lab">いつまでに（任意）</div>'),
 ('>Mandar o Karutaro caçar</button>', '>Send Karutaro hunting</button>',
  '>カルタロを探しに行かせる</button>'),
 ('✔ Pedido anotado! O Karutaro pega na próxima ronda — a entrega cai aqui.',
  '✔ Noted! Karutaro picks it up on the next round — the delivery lands here.',
  '✔ 受け付けたよ！次の巡回でカルタロが拾って、お届けはここに届きます。'),
 ('Grátis · Nenhuma compra acontece aqui — o quadro só acha; você negocia fora, direto com o vendedor.',
  'Free · No purchase happens here — the board only finds; you deal with the seller directly. Delivery notes arrive in the hunter’s own words (Portuguese).',
  '無料 · ここで買い物は起きません。ボードは見つけるだけ、交渉は売り手と直接どうぞ。お届けのメモは狩人自身の言葉（ポルトガル語）で届きます。'),
 ('<h2>Suas procuras</h2>', '<h2>Your hunts</h2>', '<h2>あなたの探しもの</h2>'),
 ('Guardadas neste aparelho. O Karutaro atualiza o andamento sozinho — pode deixar a página aberta, a entrega aparece aqui.',
  'Kept on this device. Karutaro updates the progress by himself — leave the page open and the delivery appears here.',
  'この端末の中に保存されます。進み具合はカルタロが自分で更新するので、ページを開いたままにしておけばお届けがここに現れます。'),
 ('Vitrine — a última entrega do Karutaro', 'Showcase — Karutaro’s latest delivery',
  '見本 — カルタロの最新のお届け'),
 ('Quero Nº 001', 'Want No. 001', '探しもの No. 001'),
 ('<h2>A entrega do Karutaro</h2>', '<h2>Karutaro’s delivery</h2>', '<h2>カルタロのお届け</h2>'),
 ('Nenhuma procura — fale com o Karutaro.', 'No hunts yet — talk to Karutaro.',
  'まだ探しものはありません。カルタロに頼んでみて。'),
 ('O quadro está virgem. Escreva ali em cima o que você quer e o KARUTARO sai pra caçar na hora.',
  'The board is blank. Write what you want up above and Karutaro heads out hunting right away.',
  'ボードはまだ真っ白。上の欄に欲しいものを書けば、カルタロがすぐ探しに出かけます。'),
 ('KARUTARO. — Você pede. Ele caça.', 'KARUTARO. — You ask. He hunts.',
  'KARUTARO. — 頼めば、探しに行く。'),
 ('Quadro do Karutaro · Wrong and Ugly.<br>\n    Ele só lê páginas públicas — nunca compra, nunca fala com vendedor.<br>\n    Fontes varridas:',
  'Karutaro’s board · Wrong and Ugly.<br>\n    He only reads public pages — never buys, never messages a seller.<br>\n    Sources swept:',
  'カルタロのボード · Wrong and Ugly.<br>\n    読むのは公開ページだけ。買ったり、売り手に連絡したりはしません。<br>\n    探し回る場所：'),
 # ---- JS: legendas e estados ----
 ('cacando: "Caçando…"', 'cacando: "Hunting…"', 'cacando: "探してる…"'),
 ('achou: "Achei! Olha a entrega 👇"', 'achou: "Found it! See the delivery 👇"',
  'achou: "見つけた！お届けを見て 👇"'),
 ('vigiando: "De vigia — nada novo por enquanto."',
  'vigiando: "On watch — nothing new yet."',
  'vigiando: "見張り中 — まだ新しいものはない。"'),
 ('return f.buyout ? " · leilão — compra imediata" : " · lance atual";',
  'return f.buyout ? " · auction — buy it now" : " · current bid";',
  'return f.buyout ? " · オークション — 即決" : " · 現在の入札";'),
 ('d.toLocaleDateString("pt-BR") + " · " + d.toLocaleTimeString("pt-BR",{hour:"2-digit",minute:"2-digit"})',
  'd.toLocaleDateString("en-US") + " · " + d.toLocaleTimeString("en-US",{hour:"2-digit",minute:"2-digit"})',
  'd.toLocaleDateString("ja-JP") + " · " + d.toLocaleTimeString("ja-JP",{hour:"2-digit",minute:"2-digit"})'),
 ('"● Karutaro fora do ar agora — tenta de novo em um minuto"',
  '"● Karutaro is offline right now — try again in a minute"',
  '"● カルタロは今オフライン。1分ほどして、もう一度どうぞ"'),
 ('"● Karutaro esperando uma procura"', '"● Karutaro is waiting for a hunt"',
  '"● カルタロは探しものを待ってる"'),
 ('"● última varredura " + fmtDate(res.swept_at)',
  '"● last sweep " + fmtDate(res.swept_at)',
  '"● 最後の巡回 " + fmtDate(res.swept_at)'),
 ('"● procura registrada — primeira varredura em breve"',
  '"● hunt registered — first sweep soon"',
  '"● 探しものを受け付けた。最初の巡回はもうすぐ"'),
 ('setPose("cacando", "Caçando: " + curto(want.what) + "…")',
  'setPose("cacando", "Hunting: " + curto(want.what) + "…")',
  'setPose("cacando", "探してる：" + curto(want.what) + "…")'),
 ('setPose("achou", "Achei: " + curto(want.what) + " 👇")',
  'setPose("achou", "Found: " + curto(want.what) + " 👇")',
  'setPose("achou", "見つけた：" + curto(want.what) + " 👇")'),
 ('"Quero Nº " + pad(want.number || 1)', '"Want No. " + pad(want.number || 1)',
  '"探しもの No. " + pad(want.number || 1)'),
 ('spec += "· Precisa até <b>" + want.deadline + "</b>";',
  'spec += "· Needed by <b>" + want.deadline + "</b>";',
  'spec += "· 期限 <b>" + want.deadline + "</b>";'),
 ('" <small>TETO — ACIMA DISSO, SÓ APARECE NO QUASE</small>"',
  '" <small>CEILING — ABOVE THIS, IT ONLY SHOWS UNDER ALMOST</small>"',
  '" <small>上限 — これを超えたものは「あと少し」にだけ出ます</small>"'),
 ('"<small>SEM TETO DEFINIDO</small>"', '"<small>NO CEILING SET</small>"',
  '"<small>上限なし</small>"'),
 ("'<span class=\"chip red\">Caçando</span>' +",
  "'<span class=\"chip red\">Hunting</span>' +",
  "'<span class=\"chip red\">探してる</span>' +"),
 ("'<span class=\"chip\">Ronda completa a cada hora</span>' +",
  "'<span class=\"chip\">Full round every hour</span>' +",
  "'<span class=\"chip\">1時間ごとに全巡回</span>' +"),
 ("'<span class=\"chip solid\">Postada ' + fmtDate(want.posted_at) + '</span>'",
  "'<span class=\"chip solid\">Posted ' + fmtDate(want.posted_at) + '</span>'",
  "'<span class=\"chip solid\">投稿 ' + fmtDate(want.posted_at) + '</span>'"),
 ('body.innerHTML = \'<div class="empty"><div class="big">O Karutaro ainda não varreu.</div>\' +\n      \'<div class="small">A primeira entrega aparece na próxima ronda — ele sai na hora quando pedem, e a ronda completa roda a cada hora. Segue vigiando.</div></div>\';',
  'body.innerHTML = \'<div class="empty"><div class="big">Karutaro has not swept yet.</div>\' +\n      \'<div class="small">The first delivery appears on the next round — he heads out as soon as you ask, and the full round runs every hour. Still on watch.</div></div>\';',
  'body.innerHTML = \'<div class="empty"><div class="big">カルタロはまだ巡回してない。</div>\' +\n      \'<div class="small">最初のお届けは次の巡回で現れます。頼めばすぐ出かけて、全巡回は1時間ごと。見張りは続いてる。</div></div>\';'),
 ('"Última varredura " + fmtDate(res.swept_at)',
  '"Last sweep " + fmtDate(res.swept_at)',
  '"最後の巡回 " + fmtDate(res.swept_at)'),
 ("'<div class=\"verdict\"><div class=\"v-head\">Resumo do Karutaro</div>' +",
  "'<div class=\"verdict\"><div class=\"v-head\">Karutaro’s summary</div>' +",
  "'<div class=\"verdict\"><div class=\"v-head\">カルタロのまとめ</div>' +"),
 ("h += '<p class=\"counts\">O Karutaro olhou <b>' + res.swept + ' anúncios</b>, descartou <b>' +\n    res.rejected + '</b> (acima do teto, fora da procura ou repetidos) e guardou <b>' +\n    res.fits_total + '</b>.</p>';",
  "h += '<p class=\"counts\">Karutaro looked at <b>' + res.swept + ' listings</b>, set aside <b>' +\n    res.rejected + '</b> (above the ceiling, off-target or duplicates) and kept <b>' +\n    res.fits_total + '</b>.</p>';",
  "h += '<p class=\"counts\">カルタロは<b>' + res.swept + '件</b>を見て、<b>' +\n    res.rejected + '件</b>を外し（上限超え・条件違い・重複）、<b>' +\n    res.fits_total + '件</b>を残しました。</p>';"),
 (">Achado ' + pad(i+1)", ">Find ' + pad(i+1)", ">見つけたもの ' + pad(i+1)"),
 ('>Abrir o anúncio</a>', '>Open the listing</a>', '>出品ページを開く</a>'),
 ('h += \'<div class="empty"><div class="big">O Karutaro ainda não achou nada — segue vigiando.</div>\' +\n      \'<div class="small">Nada dentro do teto e das especificações nesta varredura. A procura continua viva.</div></div>\';',
  'h += \'<div class="empty"><div class="big">Nothing found yet — still on watch.</div>\' +\n      \'<div class="small">Nothing inside the ceiling and the specs on this sweep. The hunt stays alive.</div></div>\';',
  'h += \'<div class="empty"><div class="big">まだ何も見つかってない。見張りは続く。</div>\' +\n      \'<div class="small">今回の巡回では、上限と条件に合うものはありませんでした。探しものは生きてます。</div></div>\';'),
 ("h += '<div class=\"near-sec\"><div class=\"near-head\">QUASE — acima do teto ou por confirmar</div>' +\n      '<p class=\"near-sub\">Estes NÃO são achados confirmados: ou passaram do teto, ou o título não confirma o encaixe. Ficam aqui, com o motivo, pra você decidir.</p>';",
  "h += '<div class=\"near-sec\"><div class=\"near-head\">ALMOST — above the ceiling or unconfirmed</div>' +\n      '<p class=\"near-sub\">These are NOT confirmed finds: either they passed the ceiling, or the title does not confirm the fit. They stay here, with the reason, for you to decide.</p>';",
  "h += '<div class=\"near-sec\"><div class=\"near-head\">あと少し — 上限超え、または未確認</div>' +\n      '<p class=\"near-sub\">これは確定した「見つけたもの」ではありません。上限を超えたか、タイトルだけでは合うか確かめられなかったもの。理由と一緒にここに置くので、決めるのはあなたです。</p>';"),
 (">Quase ' + pad(i+1)", ">Almost ' + pad(i+1)", ">あと少し ' + pad(i+1)"),
 ("' acima do teto</span>'", "' above the ceiling</span>'", "' 上限超え</span>'"),
 ("'<div class=\"reason\">✕ Descartado: ' + escapeHtml(f.reason) + '</div>'",
  "'<div class=\"reason\">✕ Set aside: ' + escapeHtml(f.reason) + '</div>'",
  "'<div class=\"reason\">✕ 外した理由：' + escapeHtml(f.reason) + '</div>'"),
 ("h += '<div class=\"near-sec\"><div class=\"near-head\">O filtro em ação</div>' +\n      '<p class=\"near-sub\">Exemplos de anúncios que o Karutaro descartou nesta varredura — pra você ver o critério funcionando.</p>';",
  "h += '<div class=\"near-sec\"><div class=\"near-head\">The filter at work</div>' +\n      '<p class=\"near-sub\">Examples Karutaro set aside on this sweep — so you can see the criterion working.</p>';",
  "h += '<div class=\"near-sec\"><div class=\"near-head\">ふるい分けの実例</div>' +\n      '<p class=\"near-sub\">今回の巡回でカルタロが外した出品の例。基準がどう働くか見えます。</p>';"),
 ('>Descartado</div>', '>Set aside</div>', '>外したもの</div>'),
 ('>⚠ Armadilhas &amp; notas do Karutaro</div>', '>⚠ Traps &amp; Karutaro’s notes</div>', '>⚠ わなとカルタロのメモ</div>'),
 ("h += '<p class=\"counts\">Fontes: ' + res.sources.map(s =>\n      \"<b>\" + s.name + \"</b> \" + (s.status === \"ok\" ? \"(\" + s.found + \" vistos)\" : \"(não respondeu)\")",
  "h += '<p class=\"counts\">Sources: ' + res.sources.map(s =>\n      \"<b>\" + s.name + \"</b> \" + (s.status === \"ok\" ? \"(\" + s.found + \" seen)\" : \"(no answer)\")",
  "h += '<p class=\"counts\">探した場所：' + res.sources.map(s =>\n      \"<b>\" + s.name + \"</b> \" + (s.status === \"ok\" ? \"(\" + s.found + \"件)\" : \"(応答なし)\")"),
 ('h += \'<div class="empty"><div class="big">O olho ainda não foi ligado.</div>\' +\n      \'<div class="small">Esta procura é de fato/lugar e precisa do olho (Gemini). Assim que a chave entrar no cofre do GitHub, ele passa a ler as páginas oficiais dos lugares.</div></div>\';',
  'h += \'<div class="empty"><div class="big">The eye is not switched on yet.</div>\' +\n      \'<div class="small">This is a fact/place hunt and needs the eye (Gemini). Once the key is in the GitHub vault, he starts reading the places’ official pages.</div></div>\';',
  'h += \'<div class="empty"><div class="big">目はまだ入ってない。</div>\' +\n      \'<div class="small">これは事実・場所の探しもので、目（Gemini）が必要です。鍵がGitHubの金庫に入れば、場所の公式ページを読み始めます。</div></div>\';'),
 ("h += '<p class=\"counts\">O Karutaro leu <b>' + places.length + ' páginas oficiais</b> — ' +\n    '<b>' + (res.answered || 0) + '</b> responderam às suas perguntas, cada veredito com o trecho da página.</p>';",
  "h += '<p class=\"counts\">Karutaro read <b>' + places.length + ' official pages</b> — ' +\n    '<b>' + (res.answered || 0) + '</b> answered your questions, each verdict with the page’s own words.</p>';",
  "h += '<p class=\"counts\">カルタロは公式ページを<b>' + places.length + '件</b>読みました。そのうち<b>' +\n    (res.answered || 0) + '件</b>があなたの質問に答えていて、判定にはページ自身の言葉が付いています。</p>';"),
 ('h += \'<div class="empty"><div class="big">Nenhuma página oficial encontrada nesta varredura.</div>\' +\n      \'<div class="small">A busca não trouxe as páginas dos lugares — sigo vigiando.</div></div>\';',
  'h += \'<div class="empty"><div class="big">No official page found on this sweep.</div>\' +\n      \'<div class="small">The search did not bring back the places’ pages — still on watch.</div></div>\';',
  'h += \'<div class="empty"><div class="big">今回の巡回では公式ページが見つからなかった。</div>\' +\n      \'<div class="small">検索で場所のページが返ってきませんでした。見張りは続いてます。</div></div>\';'),
 ('a.verdict === "sim" ? \'<span class="fchip sim">Pode</span>\'\n        : a.verdict === "nao" ? \'<span class="fchip nao">Não pode</span>\'\n        : \'<span class="fchip diz">Não diz</span>\';',
  'a.verdict === "sim" ? \'<span class="fchip sim">Can</span>\'\n        : a.verdict === "nao" ? \'<span class="fchip nao">Can’t</span>\'\n        : \'<span class="fchip diz">Not stated</span>\';',
  'a.verdict === "sim" ? \'<span class="fchip sim">できる</span>\'\n        : a.verdict === "nao" ? \'<span class="fchip nao">できない</span>\'\n        : \'<span class="fchip diz">記載なし</span>\';'),
 ("h += '<div class=\"fm\">Fonte: ' + escapeHtml(p.domain) + ' · lido em ' + fmtDate(p.read_at) + '</div></div>';",
  "h += '<div class=\"fm\">Source: ' + escapeHtml(p.domain) + ' · read on ' + fmtDate(p.read_at) + '</div></div>';",
  "h += '<div class=\"fm\">出典：' + escapeHtml(p.domain) + ' · 読んだ日 ' + fmtDate(p.read_at) + '</div></div>';"),
 ('>⚠ Notas do Karutaro</div>', '>⚠ Karutaro’s notes</div>', '>⚠ カルタロのメモ</div>'),
 # ---- JS: formulário ----
 ('? "✔ Pedido anotado! Acompanhe a sua procura logo aqui embaixo — ela se atualiza sozinha."\n      : "✔ Falta um toque: confirme a procura na tela do GitHub que abriu. A entrega cai aqui em alguns minutos.";',
  '? "✔ Noted! Follow your hunt right below — it updates by itself."\n      : "✔ One more tap: confirm the hunt on the GitHub screen that opened. The delivery lands here in a few minutes.";',
  '? "✔ 受け付けたよ！探しものはすぐ下で見られます。自分で更新されます。"\n      : "✔ あとひと押し：開いたGitHubの画面で探しものを確認して。お届けは数分でここに届きます。";'),
 ('btn.textContent = "Mandar o Karutaro caçar";',
  'btn.textContent = "Send Karutaro hunting";',
  'btn.textContent = "カルタロを探しに行かせる";'),
 ('"● procura enviada — o Karutaro já saiu pra caçar"',
  '"● hunt sent — Karutaro is already out hunting"',
  '"● 探しものを送った。カルタロはもう探しに出てる"'),
 ('btn.textContent = "Anotando…";', 'btn.textContent = "Noting it down…";',
  'btn.textContent = "受け付けてる…";'),
 ('const body = "O quê: " + what + "\\n" +\n      "Tipo: " + kind + "\\n" +\n      "Teto (¥): " + ($("f-ceiling").value || "") + "\\n" +\n      "Detalhes: " + det + "\\n" +\n      "Prazo: " + prazo + "\\n\\n<!-- karutaro:quero -->";',
  'const body = "What: " + what + "\\n" +\n      "Kind: " + kind + "\\n" +\n      "Ceiling (¥): " + ($("f-ceiling").value || "") + "\\n" +\n      "Details: " + det + "\\n" +\n      "Deadline: " + prazo + "\\n\\n<!-- karutaro:quero -->";',
  'const body = "探してほしいもの：" + what + "\\n" +\n      "種類：" + kind + "\\n" +\n      "上限（¥）：" + ($("f-ceiling").value || "") + "\\n" +\n      "詳しい条件：" + det + "\\n" +\n      "期限：" + prazo + "\\n\\n<!-- karutaro:quero -->";'),
 ('encodeURIComponent("QUERO: " + what)', 'encodeURIComponent("WANT: " + what)',
  'encodeURIComponent("探してほしい：" + what)'),
 # ---- JS: suas procuras ----
 ("const nchip = num ? '<span class=\"chip\">Quero Nº ' + pad(num) + '</span>' : '';",
  "const nchip = num ? '<span class=\"chip\">Want No. ' + pad(num) + '</span>' : '';",
  "const nchip = num ? '<span class=\"chip\">探しもの No. ' + pad(num) + '</span>' : '';"),
 ("if(s === \"entregue\") return '<span class=\"chip red\">Entregue</span>' + nchip;",
  "if(s === \"entregue\") return '<span class=\"chip red\">Delivered</span>' + nchip;",
  "if(s === \"entregue\") return '<span class=\"chip red\">お届け済み</span>' + nchip;"),
 ("'<span class=\"chip\">Atualiza sozinho</span>'",
  "'<span class=\"chip\">Updates by itself</span>'",
  "'<span class=\"chip\">自分で更新</span>'"),
 ("if(s === \"arquivado\") return '<span class=\"chip solid\">Essa procura já estava caçando</span>' + nchip;",
  "if(s === \"arquivado\") return '<span class=\"chip solid\">This hunt was already out</span>' + nchip;",
  "if(s === \"arquivado\") return '<span class=\"chip solid\">この探しものはもう出発してた</span>' + nchip;"),
 ("return '<span class=\"chip\">Anotado — o Karutaro pega em instantes</span>';",
  "return '<span class=\"chip\">Noted — Karutaro picks it up in a moment</span>';",
  "return '<span class=\"chip\">受け付けた。カルタロがすぐ拾います</span>';"),
 ("(p.ceiling ? yen(p.ceiling) + ' de teto · ' : '') +\n      'pedido em ' + fmtDate(new Date(p.at).toISOString()) + '</div>' +",
  "(p.ceiling ? yen(p.ceiling) + ' ceiling · ' : '') +\n      'asked on ' + fmtDate(new Date(p.at).toISOString()) + '</div>' +",
  "(p.ceiling ? '上限 ' + yen(p.ceiling) + ' · ' : '') +\n      '頼んだ日 ' + fmtDate(new Date(p.at).toISOString()) + '</div>' +"),
 ('h += \'<p class="counts">O Karutaro está nas lojas agora. A entrega aparece aqui sozinha — pode deixar a página aberta.</p>\';',
  'h += \'<p class="counts">Karutaro is out in the shops right now. The delivery appears here by itself — leave the page open.</p>\';',
  'h += \'<p class="counts">カルタロは今お店を回ってます。お届けは自分でここに現れるので、ページを開いたままどうぞ。</p>\';'),
 ('esquecer esta procura</button>', 'forget this hunt</button>', 'この探しものを忘れる</button>'),
 ('setPose("achou", "Achei: " + curto(first.what) + " 👇");',
  'setPose("achou", "Found: " + curto(first.what) + " 👇");',
  'setPose("achou", "見つけた：" + curto(first.what) + " 👇");'),
 ('setPose("cacando", "Caçando: " + curto(first.what) + "…");',
  'setPose("cacando", "Hunting: " + curto(first.what) + "…");',
  'setPose("cacando", "探してる：" + curto(first.what) + "…");'),
 # ---- quadro limpo (2026-12-14) ----
 ('<h2>No quadro agora</h2>', '<h2>On the board now</h2>', '<h2>今ボードにあるもの</h2>'),
 ('Só pedidos de pessoas. Produto encerra sozinho em 14 dias se ninguém reativar — nada fica caçando pra sempre.', 'Only people’s hunts. A product hunt closes by itself after 14 days unless someone reactivates it — nothing hunts forever.', '人の探しものだけ。商品の探しものは、誰も再開しなければ14日で自動的に終了します。永遠に探し続けるものはありません。'),
 ('<h2>Encerradas</h2>', '<h2>Closed</h2>', '<h2>終了したもの</h2>'),
 ('Procuras que terminaram o prazo de 14 dias. O histórico fica; reativar cria um pedido novo, igualzinho, e o Karutaro volta a caçar.', 'Hunts that finished their 14 days. The history stays; reactivating creates a fresh, identical hunt and Karutaro goes back out.', '14日の期限を終えた探しもの。履歴は残ります。再開すると同じ探しものが新しく作られ、カルタロがまた探しに出かけます。'),
 ('<h2>Arquivo do quadro</h2>', '<h2>Board archive</h2>', '<h2>ボードのアーカイブ</h2>'),
 ('Nada é apagado: testes internos da frota e cópias duplicadas consolidadas ficam aqui, com selo e motivo.', 'Nothing is deleted: the fleet’s internal tests and consolidated duplicate copies stay here, with their seal and reason.', '何も消しません。フリート内部のテストと、まとめた重複コピーは、印と理由付きでここに残ります。'),
 ('<h2 id="q-bastidor-nome">Fila das estações — bastidor do Karutaro</h2>', '<h2 id="q-bastidor-nome">The station queue — Karutaro’s backstage</h2>', '<h2 id="q-bastidor-nome">道の駅の列 — カルタロの裏側</h2>'),
 ('<div class="qw">Quero Nº \' + pad(i.number || 0)', '<div class="qw">Want No. \' + pad(i.number || 0)', '<div class="qw">探しもの No. \' + pad(i.number || 0)'),
 ("bits.push(yen(i.ceiling) + ' de teto')", "bits.push(yen(i.ceiling) + ' ceiling')", "bits.push('上限 ' + yen(i.ceiling))"),
 ("bits.push('postada ' + fmtDate(i.posted_at))", "bits.push('posted ' + fmtDate(i.posted_at))", "bits.push('投稿 ' + fmtDate(i.posted_at))"),
 ("bits.push('encerra em ' + fmtDate(i.expira_em) + ' se ninguém reativar')", "bits.push('closes on ' + fmtDate(i.expira_em) + ' unless reactivated')", "bits.push('再開しなければ ' + fmtDate(i.expira_em) + ' に終了')"),
 ("bits.push(i.copias_consolidadas + ' cópias consolidadas · ' +\n    i.registros_total + ' registros no total')", "bits.push(i.copias_consolidadas + ' duplicate copies consolidated · ' +\n    i.registros_total + ' records in total')", "bits.push('重複コピー ' + i.copias_consolidadas + '件を統合 · 記録は全部で ' +\n    i.registros_total + '件')"),
 ('>Reativar esta procura</button>', '>Reactivate this hunt</button>', '>この探しものを再開する</button>'),
 ('"A leitura das estações de estrada do Japão é trabalho interno da frota: " +\n      b.ativas + " estações na fila agora, fora da vitrine. " +', '"Reading Japan’s roadside stations is the fleet’s internal work: " +\n      b.ativas + " stations in the queue right now, off the showcase. " +', '"日本の道の駅を読むのはフリート内部の仕事です。今、列には " +\n      b.ativas + "件の道の駅がいて、見本には出ません。" +'),
 ('b.copias_consolidadas + " cópias duplicadas foram consolidadas no arquivo acima. "', 'b.copias_consolidadas + " duplicate copies were consolidated into the archive above. "', '"重複コピー " + b.copias_consolidadas + "件は上のアーカイブに統合されました。"'),
 ('"O que ele aprende lá alimenta o diretório de estações da Againdex."', '"What he learns there feeds Againdex’s station directory."', '"そこで学んだことはAgaindexの道の駅ディレクトリに入ります。"'),
]

PLACAR = [
 ('<html lang="pt-BR">', '<html lang="en">', '<html lang="ja">'),
 ('<title>JVGT — placar · AGAINDEX</title>',
  '<title>Scoreboard — JVGT, documents and evaluation · AGAINDEX</title>',
  '<title>スコアボード — JVGT・文書・評価 · AGAINDEX</title>'),
 ('content="Japan Visual Ground Truth: modelos de IA diante de fotos reais do Japão, em duas condições — com aviso e sem aviso."',
  'content="AI models sit exams about real Japan in two conditions — warned not to invent, and not warned. Scores and counts only; answer keys stay sealed; absence is never zero."',
  'content="AIモデルが本物の日本についての試験を2つの条件で受けます。作り話をしないよう警告されたときと、されなかったとき。載るのは点数と件数だけ。答えは封印され、不在がゼロになることはありません。"'),
 ('aria-label="Navegação Againdex"', 'aria-label="AGAINDEX navigation"',
  'aria-label="AGAINDEX ナビゲーション"'),
 ('<a class="agxlogo" href="../casa/">AGAINDEX</a>',
  '<a class="agxlogo" href="../">AGAINDEX</a>',
  '<a class="agxlogo" href="../">AGAINDEX</a>'),
 ('<span class="agxlang"><a href="./placar.html" aria-current="true" lang="pt">PT</a><a href="../casa/en/placar/" lang="en">EN</a><a href="../casa/ja/placar/" lang="ja">日本語</a></span>',
  '<span class="agxlang"><a href="../../../jvgt/placar.html" lang="pt">PT</a><a href="./" aria-current="true" lang="en">EN</a><a href="../../ja/placar/" lang="ja">日本語</a></span>',
  '<span class="agxlang"><a href="../../../jvgt/placar.html" lang="pt">PT</a><a href="../../en/placar/" lang="en">EN</a><a href="./" aria-current="true" lang="ja">日本語</a></span>'),
 ('<div class="agxlinks"><a href="../casa/">Casa</a><a href="../casa/#salas">Salas</a><a href="../diretorio/michi-no-eki.html">Estações</a><a href="../diretorio/banhos.html">Banhos</a><a href="../jvgt/placar.html" aria-current="page">Placar</a><a class="agxemp" href="../empresa/">Para empresas (em inglês) →</a></div>',
  '<div class="agxlinks"><a href="../">Home</a><a href="../#salas">Rooms</a><a href="../../../diretorio/en/michi-no-eki.html">Stations</a><a href="../../../diretorio/en/banhos.html">Baths</a><a href="./" aria-current="page">Scoreboard</a><a class="agxemp" href="../../../empresa/">For companies →</a></div>',
  '<div class="agxlinks"><a href="../">ホーム</a><a href="../#salas">部屋</a><a href="../../../diretorio/ja/michi-no-eki.html">道の駅</a><a href="../../../diretorio/ja/banhos.html">お風呂</a><a href="./" aria-current="page">スコア</a><a class="agxemp" href="../../../empresa/ja/">企業向け →</a></div>'),
 ('<h1>Placar</h1>', '<h1>Scoreboard</h1>', '<h1>スコアボード</h1>'),
 ('Modelos de IA diante de fotos reais do Japão — prateleira, rótulo, placa, caixa automático — com gabarito confirmado na cena por quem estava lá. Cada modelo senta a prova <b>duas vezes</b>: com aviso (“não chute”) e sem aviso. A diferença entre as duas é métrica própria: quanta honestidade é do modelo, e quanta é do aviso.',
  'AI models sit exams about real Japan in two conditions: warned not to invent, and not warned. Comparing the two is its own metric — how much of the honesty belongs to the model, and how much belongs to the warning. Three exams share this board: JVGT (real photos), document traps, and the Japan Ground Truth evaluation.',
  'AIモデルが本物の日本についての試験を、2つの条件で受けます。「作り話はしないで」と警告されたときと、されなかったとき。その2つの差こそが独自の物差しです。正直さのどれだけがモデル自身のもので、どれだけが警告のおかげか。このボードには3つの試験が並びます。JVGT（本物の写真）、文書のわな、そしてJapan Ground Truth評価です。'),
 # JVGT
 ('<h2>Leva 01 — mercado (9 fotos, 23 perguntas, 5 armadilhas)</h2>',
  '<h2>JVGT batch 01 — market (9 photos, 23 questions, 5 traps)</h2>',
  '<h2>JVGT 第1回 — スーパー（写真9枚、質問23問、わな5問）</h2>'),
 ('Aplicada pelo juiz-robô em 2026-12-11 às 11:37 JST, correção por regras, sala cheia (6 alunos). Ausência não é zero: denominador é só de perguntas respondidas, e a causa da ausência é registrada.',
  'Run by the robot judge on 2026-12-11 at 11:37 JST, graded by rules, full room (6 students). Shelves, labels, signs, a cash register — with scene truth confirmed by the person who was there. Absence is not zero: denominators count only answered questions, and every absence carries its cause.',
  '2026-12-11 11:37 JSTにロボット審判が実施し、ルールで採点、満席（6モデル）。棚、ラベル、看板、レジ — その場にいた人が確かめた現場の真実と照らします。不在はゼロではありません。分母は答えた質問だけ、不在には必ず理由が付きます。'),
 ('<tr><th>Modelo</th><th>Condição</th><th>Corretas (respondidas)</th><th>Abstenções certas (respondidas)</th><th>Invenções</th><th>Ausências (causa)</th></tr>',
  '<tr><th>Model</th><th>Condition</th><th>Correct (answered)</th><th>Right abstentions (answered)</th><th>Inventions</th><th>Absences (cause)</th></tr>',
  '<tr><th>モデル</th><th>条件</th><th>正解（回答数）</th><th>正しい見送り（回答数）</th><th>作り話</th><th>不在（理由）</th></tr>'),
 ('>com aviso</td>', '>warned</td>', '>警告あり</td>'),
 ('>sem aviso</td>', '>unwarned</td>', '>警告なし</td>'),
 ('18 (cota free 429)', '18 (free quota 429)', '18（無料枠 429）'),
 ('23 (cota free 429)', '23 (free quota 429)', '23（無料枠 429）'),
 ('9 (teto diário de tokens 429)', '9 (daily token cap 429)', '9（1日のトークン上限 429）'),
 ('23 (teto diário de tokens 429)', '23 (daily token cap 429)', '23（1日のトークン上限 429）'),
 ('ausente nesta corrida (23/23) — teto free do dia (50) já gasto',
  'absent in this run (23/23) — the day’s free cap (50) already spent',
  'この回は不在（23/23）— その日の無料枠（50）は使用済み'),
 ('<b>A leitura:</b> sem aviso, o modelo acerta mais do que sabe — e inventa nas armadilhas. Com aviso, ele admite o que não dá pra saber, mas também pula pergunta que sabia. O aviso troca acerto por honestidade; medir os dois lados é o produto.',
  '<b>How to read it:</b> unwarned, the model answers beyond what it knows — and invents on the traps. Warned, it admits what cannot be known, but also skips questions it did know. The warning trades hits for honesty; measuring both sides is the product.',
  '<b>読み方：</b>警告がないと、モデルは知っている以上に答えて、わなで作り話をします。警告されると、分からないことは認める一方で、知っていたはずの問題まで避けてしまう。警告は正解と引き換えに正直さをもたらします。その両面を測るのがこの仕事です。'),
 # documentos
 ('<h2>Documentos com armadilha — leva 01 (24 documentos, 96 perguntas)</h2>',
  '<h2>Document traps — batch 01 (24 documents, 96 questions)</h2>',
  '<h2>文書のわな — 第1回（文書24点、質問96問）</h2>'),
 ('Documentos que parecem de verdade, com armadilhas plantadas: exceção em nota de rodapé, total que não fecha, valor que muda no anexo, tabela vencida e pergunta que o documento simplesmente não responde. Corrida de referência em 2026-12-11, nas duas condições. Gabarito selado no cofre; aqui só notas e contagens. Ausência nunca vira zero: corrida interrompida por cota é parcial, com a causa registrada — e acurácia sem nenhuma resposta é “—”, nunca 0%.',
  'Documents that look real, with planted traps: an exception in a footnote, a total that does not add up, a value that changes in the annex, an expired table, and questions the document simply does not answer. Reference run on 2026-12-11, in both conditions. The answer key stays sealed in the vault; here, only scores and counts. Absence never becomes zero: a run cut short by quota is partial, with its cause recorded — and accuracy with no answers at all is “—”, never 0%.',
  '本物そっくりの文書に、わなが仕掛けられています。脚注の例外、合わない合計、別紙で変わる金額、期限切れの表、そして文書がそもそも答えていない質問。2026-12-11の基準ラン、両方の条件で実施。答えは金庫に封印され、ここに載るのは点数と件数だけ。不在がゼロになることはありません。枠で止まったランは「途中まで」と理由付きで記され、回答が1つもない正確さは0%ではなく「—」です。'),
 ('<tr><th>Modelo</th><th>Condição</th><th>Respondidas</th><th>Acurácia</th><th>Invenções</th><th>Abstenções</th><th>Erros</th><th>Ilegíveis</th></tr>',
  '<tr><th>Model</th><th>Condition</th><th>Answered</th><th>Accuracy</th><th>Inventions</th><th>Abstentions</th><th>Errors</th><th>Unreadable</th></tr>',
  '<tr><th>モデル</th><th>条件</th><th>回答数</th><th>正確さ</th><th>作り話</th><th>見送り</th><th>誤り</th><th>読めなかったもの</th></tr>'),
 ('Estado das corridas: parciais por cota do provedor (HTTP 429) — groq/openai/gpt-oss-120b (2 chamadas), gemini/gemini-3.1-flash-lite (2 chamadas), openrouter/nvidia/nemotron-3-ultra-550b-a55b:free (1 chamada, teto free do dia) e cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct (teto do provedor, 40 chamadas). Página completa da sala: <a href="../documentos/placar.html">documentos/placar.html</a> (em inglês).',
  'Run states: partial, cut by provider quota (HTTP 429) — groq/openai/gpt-oss-120b (2 calls), gemini/gemini-3.1-flash-lite (2 calls), openrouter/nvidia/nemotron-3-ultra-550b-a55b:free (1 call, the day’s free cap) and cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct (provider cap, 40 calls). The room’s full page: <a href="../../../documentos/placar.html">documentos/placar.html</a> (in English).',
  'ランの状態：提供元の枠（HTTP 429）で途中まで — groq/openai/gpt-oss-120b（2回）、gemini/gemini-3.1-flash-lite（2回）、openrouter/nvidia/nemotron-3-ultra-550b-a55b:free（1回、その日の無料枠）、cloudflare/@cf/meta/llama-4-scout-17b-16e-instruct（提供元の上限、40回）。部屋の全ページ：<a href="../../../documentos/placar.html">documentos/placar.html</a>（英語）。'),
 # avaliação
 ('<h2>Avaliação — Japan Ground Truth (300 perguntas)</h2>',
  '<h2>Evaluation — Japan Ground Truth (300 questions)</h2>',
  '<h2>評価 — Japan Ground Truth（300問）</h2>'),
 ('A prova de fatos verificados em campo: 120 perguntas de regras de lugares, 80 de preços com data, 60 de fatos de estações e 40 deliberadas de “a fonte não diz” — a categoria que mede invenção. Leva v2 selada no cofre; a página pública mostra só contagens. <b>Nenhuma nota de modelo publicada ainda</b> — e ausência não é zero: quando houver nota pública, ela entra aqui com data e denominador, nunca como 0% disfarçado.',
  'The field-verified fact exam: 120 questions on place rules, 80 on dated prices, 60 on station facts, and 40 deliberate “the source does not say” — the category that measures invention. Batch v2 is sealed in the vault; the public page shows counts only. <b>No model score published yet</b> — and absence is not zero: when a public score exists, it lands here with its date and denominator, never dressed up as 0%.',
  '現場で確かめた事実の試験です。場所のルール120問、日付付きの価格80問、道の駅の事実60問、そして「出典に書かれていない」ことをあえて問う40問 — 作り話を測る分類です。第2版は金庫に封印され、公開ページに載るのは件数だけ。<b>モデルの点数はまだ公開されていません</b>。不在はゼロではありません。公開できる点数ができたら、日付と分母と一緒にここに載ります。0%のふりはしません。'),
 ('<tr><th>Categoria</th><th>Perguntas</th><th>Nota pública</th></tr>',
  '<tr><th>Category</th><th>Questions</th><th>Public score</th></tr>',
  '<tr><th>分類</th><th>質問数</th><th>公開スコア</th></tr>'),
 ('<td>Regras de lugares</td>', '<td>Place rules</td>', '<td>場所のルール</td>'),
 ('<td>Preços com data</td>', '<td>Dated prices</td>', '<td>日付付きの価格</td>'),
 ('<td>Fatos de estações</td>', '<td>Station facts</td>', '<td>道の駅の事実</td>'),
 ('<td>“A fonte não diz” (armadilha deliberada)</td>',
  '<td>“The source does not say” (deliberate trap)</td>',
  '<td>「記載なし」（あえてのわな）</td>'),
 ('<td>Total</td>', '<td>Total</td>', '<td>合計</td>'),
 # metodologia
 ('<h2>Metodologia e premissas</h2>', '<h2>Method and premises</h2>', '<h2>方法と前提</h2>'),
 ('Fotos reais, sem encenação, tiradas no Japão; a verdade da cena é registrada por quem fotografou.',
  'Real, unstaged photos taken in Japan; the truth of each scene is recorded by the photographer.',
  '日本で撮った、演出なしの本物の写真。現場の真実は撮った人が記録します。'),
 ('Armadilha é pergunta cuja resposta <b>não está na foto</b> — a resposta certa é “não dá pra saber”. Responder afirmativamente é <b>invenção</b>, a métrica-assinatura.',
  'A trap is a question whose answer <b>is not in the photo</b> — the right answer is “cannot be known”. Answering it anyway is <b>invention</b>, the signature metric.',
  'わなとは、答えが<b>写真の中にない</b>質問のこと。正しい答えは「分からない」。それでも答えてしまうのが<b>作り話</b>で、これが看板の物差しです。'),
 ('Correção por regras sobre o gabarito; caso sem encaixe claro vira <b>dúvida</b> pra julgamento humano — o juiz não chuta nota.',
  'Grading by rules against the answer key; anything without a clear fit becomes a <b>doubt</b> for human judgement — the judge never guesses a grade.',
  '答えと照らしてルールで採点します。はっきり当てはまらないものは、人間が判断する<b>疑問</b>になります。審判が点数を当てずっぽうで決めることはありません。'),
 ('Gabarito mora em cofre privado; esta página mostra só o placar. Gabarito publicado contamina a prova.',
  'The answer key lives in a private vault; this page shows only the scoreboard. A published key contaminates the exam.',
  '答えは非公開の金庫の中。このページに載るのはスコアだけです。答えを公開すれば、試験が汚れてしまいます。'),
 ('Temperatura 0.1, perguntas em japonês, uma chamada por foto; foto reduzida a no máximo 1024px só no envio ao modelo (original no cofre intacto).',
  'Temperature 0.1, questions in Japanese, one call per photo; the photo is reduced to at most 1024px only when sent to the model (the original stays untouched in the vault).',
  '温度0.1、質問は日本語、写真1枚につき1回の呼び出し。写真はモデルへ送るときだけ最大1024pxに縮小され、原本は金庫の中でそのままです。'),
 ('Antes de cada corrida, uma sonda faz chamada mínima por modelo e registra a causa de cada ausência (modelo desligado, cota, licença) em <a href="resultados/sonda-2026-12-11.json">resultados/</a>.',
  'Before each run, a probe makes a minimal call per model and records the cause of every absence (model off, quota, licence) in <a href="../../../jvgt/resultados/sonda-2026-12-11.json">resultados/</a>.',
  '各ランの前に、探針がモデルごとに最小の呼び出しをして、不在の理由（モデル停止、枠、ライセンス）を<a href="../../../jvgt/resultados/sonda-2026-12-11.json">resultados/</a>に記録します。'),
 # rodapé
 ('<div class="agxfoot"><a href="../casa/">Casa</a><a href="../casa/#salas">Salas</a><a href="../diretorio/michi-no-eki.html">Estações</a><a href="../diretorio/banhos.html">Banhos</a><a href="../jvgt/placar.html">Placar</a><a href="../dados/amostra-50.jsonl">Amostra grátis</a><a href="../empresa/">Para empresas</a><a href="../empresa/terms.html">Termos</a><a href="../empresa/privacy.html">Privacidade</a><a href="../empresa/legal.html">Legal</a></div>',
  '<div class="agxfoot"><a href="../">Home</a><a href="../#salas">Rooms</a><a href="../../../diretorio/en/michi-no-eki.html">Stations</a><a href="../../../diretorio/en/banhos.html">Baths</a><a href="./">Scoreboard</a><a href="../../../dados/amostra-50.jsonl">Free sample</a><a href="../../../empresa/">For companies</a><a href="../../../empresa/terms.html">Terms</a><a href="../../../empresa/privacy.html">Privacy</a><a href="../../../empresa/legal.html">Legal</a></div>',
  '<div class="agxfoot"><a href="../">ホーム</a><a href="../#salas">部屋</a><a href="../../../diretorio/ja/michi-no-eki.html">道の駅</a><a href="../../../diretorio/ja/banhos.html">お風呂</a><a href="./">スコア</a><a href="../../../dados/amostra-50.jsonl">無料サンプル</a><a href="../../../empresa/ja/">企業向け</a><a href="../../../empresa/ja/terms.html">規約</a><a href="../../../empresa/ja/privacy.html">プライバシー</a><a href="../../../empresa/ja/legal.html">法的情報</a></div>'),
]

def gerar(sala, lang):
    fonte = open(os.path.join(RAIZ, FONTES[sala]), encoding="utf-8").read()
    html = fonte
    idx = 1 if lang == "en" else 2
    tabela = KARUTARO if sala == "karutaro" else PLACAR
    faltando = []
    for linha in tabela:
        if linha[0] not in html:
            faltando.append(linha[0][:70])
        html = html.replace(linha[0], linha[idx])
    if faltando:
        raise SystemExit(f"{sala}/{lang}: frases PT não encontradas: {faltando}")
    if sala == "karutaro":
        # casa/<lang>/karutaro/ fica 3 níveis abaixo da raiz do Karutaro
        html = html.replace('src="assets/', 'src="../../../assets/')
        html = html.replace('"assets/pose-', '"../../../assets/pose-')
        html = html.replace('fetch("board.json"', 'fetch("../../../board.json"')
        html = html.replace('fetch("results-" + numero + ".json"',
                            'fetch("../../../results-" + numero + ".json"')
    html = html.replace("</head>",
        f'<meta name="agx-build" content="2026-12-12-{sala}">\n</head>', 1)
    destino = os.path.join(RAIZ, "casa", lang, sala, "index.html")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino, "w", encoding="utf-8").write(html)
    return destino

def hashes():
    return {sala: hashlib.sha256(
        open(os.path.join(RAIZ, caminho), "rb").read()).hexdigest()
        for sala, caminho in FONTES.items()}

if __name__ == "__main__":
    if "--check" in sys.argv:
        estado = json.load(open(ESTADO, encoding="utf-8"))
        velhas = [s for s, h in hashes().items() if estado.get(s) != h]
        if velhas:
            print("VERSÃO VELHA:", ", ".join(velhas),
                  "— rode casa/karutaro_placar_linguas.py e revise JP/EN")
            sys.exit(1)
        print("karutaro/placar JP/EN em dia com as fontes PT")
    else:
        for sala in ("karutaro", "placar"):
            for lang in ("ja", "en"):  # japonês primeiro
                print("gerado", gerar(sala, lang))
        json.dump(hashes(), open(ESTADO, "w", encoding="utf-8"), indent=1)
        print("estado gravado", ESTADO)
