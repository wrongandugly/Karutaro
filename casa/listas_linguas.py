#!/usr/bin/env python3
"""WEEKLY LISTS (LISTAS) nativo EN/JP a partir da mesma fonte PT.

Itens, citações, fonte e data idênticos nas três línguas; só a moldura
escrita é nativa por língua (rascunho de olho gratuito da frota,
revisado em tom/verdade — 12/12/2026, 2 chamadas: 1 EN + 1 JP).
NÃO DIZ vira NOT STATED / 記載なし, nunca "não tem".
Uso: python3 casa/listas_linguas.py [--check]
--check falha se a fonte PT mudou sem regenerar (vigia de versão velha;
nunca traduz sozinho — quem revisa é gente).
"""
import hashlib, json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
import pwa_salas  # noqa: E402  versão do ícone mora lá (VERSAO_ICONE)
FONTE = os.path.join(RAIZ, "casa", "listas", "index.html")
ESTADO = os.path.join(RAIZ, "casa", "listas-linguas-estado.json")

# moldura nativa: (texto PT exato, EN, JP) — frases longas primeiro
TEXTOS = [
 ('<html lang="pt-BR">',
  '<html lang="en">',
  '<html lang="ja">'),
 ('content="Cinco listas cortadas do banco provado da Againdex: Tóquio tem 1 michi-no-eki e Hokkaido 128; dormir no carro onde é oficial e onde é proibido por escrito; tatuagem no onsen; o leite 77% mais caro em Naha; a carta de ¥1,69 milhão que virou ¥663 mil. Cada número com fonte e data."',
  'content="Five lists cut from the Againdex proven bank: Tokyo has 1 michi-no-eki and Hokkaido 128; sleeping in the car where it is official and where it is banned in writing; tattoos at onsen; milk 77% pricier in Naha; the ¥1.69 million card that became ¥663k. Every number with source and date."',
  'content="Againdexの確かめたデータから切り出した5つのリスト：東京の道の駅は1つ、北海道は128。車中泊が公式な場所と書面で禁止の場所。温泉のタトゥー。那覇の牛乳は77%高い。169万円のカードが66万3千円に。すべての数字に出典と日付つき。"'),
 ('content="WEEKLY LISTS — seis listas do banco provado | AGAINDEX"',
  'content="WEEKLY LISTS — six lists from the proven bank | AGAINDEX"',
  'content="WEEKLY LISTS — 確かめたデータからの6つのリスト | AGAINDEX"'),
 ('<link rel="canonical" href="https://wrongandugly.github.io/Karutaro/casa/listas/">',
  '<link rel="canonical" href="https://wrongandugly.github.io/Karutaro/casa/en/weekly-lists/">',
  '<link rel="canonical" href="https://wrongandugly.github.io/Karutaro/casa/ja/weekly-lists/">'),
 ('<meta property="og:url" content="https://wrongandugly.github.io/Karutaro/casa/listas/">',
  '<meta property="og:url" content="https://wrongandugly.github.io/Karutaro/casa/en/weekly-lists/">',
  '<meta property="og:url" content="https://wrongandugly.github.io/Karutaro/casa/ja/weekly-lists/">'),
 ('<meta property="og:locale" content="pt_BR">',
  '<meta property="og:locale" content="en_US">',
  '<meta property="og:locale" content="ja_JP">'),
 (f'href="../../pwa/listas-pt.webmanifest?v={pwa_salas.VERSAO_ICONE}"',
  f'href="../../../pwa/listas-en.webmanifest?v={pwa_salas.VERSAO_ICONE}"',
  f'href="../../../pwa/listas-ja.webmanifest?v={pwa_salas.VERSAO_ICONE}"'),
 (f'href="../../icons/salas/listas-apple-{pwa_salas.VERSAO_ICONE}.png"',
  f'href="../../../icons/salas/listas-apple-{pwa_salas.VERSAO_ICONE}.png"',
  f'href="../../../icons/salas/listas-apple-{pwa_salas.VERSAO_ICONE}.png"'),
 ("register('../../sw.js',",
  "register('../../../sw.js',",
  "register('../../../sw.js',"),
 ('apple-mobile-web-app-title" content="Listas"',
  'apple-mobile-web-app-title" content="Weekly Lists"',
  'apple-mobile-web-app-title" content="今週のリスト"'),
 ('<nav class="agxnav agxnav-v3" aria-label="Navegação Againdex"><a class="agxlogo" href="../../casa/">AGAINDEX <small>← casa</small></a><span class="agxnav-dir"><a class="agxemp-destaque" href="../../empresa/">Empresas ↗</a><span class="agxlang" aria-label="Língua"><a href="./" aria-current="true" lang="pt">PT</a><a href="../en/weekly-lists/" lang="en">EN</a><a href="../ja/weekly-lists/" lang="ja">日本語</a></span></span></nav>',
  '<nav class="agxnav agxnav-v3" aria-label="AGAINDEX navigation"><a class="agxlogo" href="../">AGAINDEX <small>← home</small></a><span class="agxnav-dir"><a class="agxemp-destaque" href="../../../empresa/">Companies ↗</a><span class="agxlang" aria-label="Language"><a href="../../listas/" lang="pt">PT</a><a href="./" aria-current="true" lang="en">EN</a><a href="../../ja/weekly-lists/" lang="ja">日本語</a></span></span></nav>',
  '<nav class="agxnav agxnav-v3" aria-label="AGAINDEX ナビゲーション"><a class="agxlogo" href="../">AGAINDEX <small>← ホーム</small></a><span class="agxnav-dir"><a class="agxemp-destaque" href="../../../empresa/ja/">企業向け ↗</a><span class="agxlang" aria-label="言語"><a href="../../listas/" lang="pt">PT</a><a href="../../en/weekly-lists/" lang="en">EN</a><a href="./" aria-current="true" lang="ja">日本語</a></span></span></nav>'),
 ('<img src="../capas/weekly-lists.webp" alt="Capa WEEKLY LISTS">',
  '<img src="../../capas/weekly-lists.webp" alt="WEEKLY LISTS cover">',
  '<img src="../../capas/weekly-lists.webp" alt="WEEKLY LISTSの表紙">'),
 ('var L={"next": "Próxima curiosidade", "share": "Compartilhar", "copied": "Link copiado!", "progress": "da sala lida", "district": "Distrito", "muni": "Município", "pref": "Prefeitura", "nd": "NÃO DIZ na fonte", "src": "Fonte oficial: Guarda Costeira do Japão · lido em 13/12/2026 · PDL1.0"};',
  'var L={"next": "Next curiosity", "share": "Share", "copied": "Link copied!", "progress": "of the room read", "district": "District", "muni": "Municipality", "pref": "Prefecture", "nd": "NOT STATED in the source", "src": "Official source: Japan Coast Guard · read Dec 13, 2026 · PDL1.0"};',
  'var L={"next": "次の好奇心", "share": "共有", "copied": "リンクをコピーしました", "progress": "読了", "district": "管区", "muni": "市町村", "pref": "都道府県", "nd": "公式一覧に記載なし", "src": "公式出典：海上保安庁 · 2026年12月13日確認 · PDL1.0"};'),
 ('Registro oficial MLIT (4/9/2026): 1.234 michi-no-eki; Hokkaido 128, Tóquio 1 (Hachioji Takiyama, 2005); 112 nasceram em 1993. Das 772 fichas de estação lidas pela casa, 14 provam pelo trecho que dormir no carro é oficial e 2 provam proibição escrita. De 118 onsen lidos, 2 aceitam tatuagem com adesivo pelo trecho, 6 proíbem por escrito e 109 não dizem. Preços oficiais de out/2026 (81 cidades × 5 itens): leite ¥374 em Naha contra ¥211 em Kawaguchi (+77,3%). Catálogo de cartas da casa: Shanks PSA 10 caiu de ¥1.688.888 (12/7/2026) para ¥663.000 (4/12/2026), −60,7% — ranking do catálogo, não do mercado. Guarda Costeira do Japão (lido em 13/12/2026): 64 faróis da era Meiji ainda em função, de cerca de 120 construídos em 45 anos.',
  'Official MLIT registry (Sep 4, 2026): 1,234 michi-no-eki; Hokkaido 128, Tokyo 1 (Hachioji Takiyama, 2005); 112 were born in 1993. Of the 772 station cards the house has read, 14 prove by their quoted passage that sleeping in the car is official and 2 prove a written ban. Of 118 onsen read, 2 accept tattoos covered by a sticker by their passage, 6 ban them in writing and 109 are NOT STATED. Official Oct 2026 prices (81 cities × 5 items): milk ¥374 in Naha vs ¥211 in Kawaguchi (+77.3%). House card catalog: Shanks PSA 10 fell from ¥1,688,888 (Jul 12, 2026) to ¥663,000 (Dec 4, 2026), −60.7% — a catalog ranking, not the market’s. Japan Coast Guard (read Dec 13, 2026): 64 Meiji-era lighthouses still in service, of about 120 built over 45 years.',
  '国土交通省の公式登録（2026年9月4日）：道の駅1,234。北海道128、東京1（八王子滝山、2005年）。1993年生まれが112。家が読んだ772の駅カードのうち、引用文で車中泊が公式だと証明できるのは14、書面の禁止を証明できるのは2。読んだ118の温泉のうち、シールで隠せばタトゥー可を引用文で証明できるのは2、書面で禁止が6、記載なしが109。2026年10月の公式価格（81都市×5品目）：牛乳は那覇374円、川口211円（+77.3%）。家のカードカタログ：シャンクスPSA10は1,688,888円（2026年7月12日）から663,000円（2026年12月4日）へ、−60.7%。市場の順位ではなくカタログ内の順位です。海上保安庁（2026年12月13日確認）：明治期灯台64基がいまも機能中、築造は45年間で約120基。'),
 ('Universo: as <b>772 fichas de estação montadas</b> pela casa (27 prefeituras, lidas de 30/11 a 13/12/2026) das 1.234 do registro. Régua: só entra quem o <b>trecho citado prova</b>. Resultado provado: <b>14 oficiais</b> (RV Park ou permissão escrita) e <b>2 proibições escritas</b> da própria estação, mais 1 orientação geral citada. O resto é <b>NÃO DIZ</b>: 743 fichas sem veredito e 462 estações ainda sem ficha. <b>Prática real não foi medida — isto é só a regra escrita.</b>',
  'Universe: the <b>772 station cards assembled</b> by the house (27 prefectures, read Nov 30–Dec 13, 2026) out of the registry’s 1,234. Ruler: only stations whose <b>quoted passage proves it</b> enter. Proven result: <b>14 official</b> (RV Park or written permission) and <b>2 written bans</b> by the station itself, plus 1 cited general guidance. The rest <b>NOT STATED</b>: 743 cards with no verdict and 462 stations with no card yet. <b>Real-world practice was not measured — this is only the written rule.</b>',
  '母集団：登録1,234のうち、家が組み立てた<b>772の駅カード</b>（27都道府県、2026年11月30日〜12月13日に読取）。物差し：<b>引用文が証明する</b>駅だけ入ります。証明できた結果：<b>公式が14</b>（RVパークまたは書面の許可）、駅自身の<b>書面禁止が2</b>、引用された一般的案内が1。残りは<b>記載なし</b>：判定なし743カード、カード自体がまだない駅462。<b>実際の慣行は測っていません。これは書かれたルールだけです。</b>'),
 ('Cinco listas cortadas do banco provado da Againdex: Tóquio tem 1 michi-no-eki e Hokkaido 128; dormir no carro onde é oficial e onde é proibido por escrito; tatuagem no onsen; o leite 77% mais caro em Naha; a carta de ¥1,69 milhão que virou ¥663 mil. Cada número com fonte e data. Na Againdex, cada fato publicado carrega fonte e data; quando a fonte não diz, a página diz que não diz, em vez de chutar. Para citar, use o endereço desta página.',
  'Five lists cut from the Againdex proven bank: Tokyo has 1 michi-no-eki and Hokkaido 128; sleeping in the car where it is official and where it is banned in writing; tattoos at onsen; milk 77% pricier in Naha; the ¥1.69 million card that became ¥663k. Every number with source and date. At Againdex, every published fact carries its source and date; when the source doesn’t say, the page says so instead of guessing. To cite, use this page’s address.',
  'Againdexの確かめたデータから切り出した5つのリスト：東京の道の駅は1つ、北海道は128。車中泊が公式な場所と書面で禁止の場所。温泉のタトゥー。那覇の牛乳は77%高い。169万円のカードが66万3千円に。すべての数字に出典と日付つき。Againdexでは、公開されるすべての事実に出典と日付がつきます。出典にないことは、推測せず「記載なし」と言います。引用にはこのページのアドレスを使ってください。'),
 ('Universo fechado: a <b>lista oficial da Guarda Costeira do Japão （海上保安庁）</b>, lida em <b>13/12/2026</b>. Na era Meiji (45 anos) foram construídos <b>cerca de 120 faróis</b>; <b>64 ainda funcionam</b> como sinal de navegação — cerca de metade. Toque num ponto do mapa: cada ponto é um farol da lista. O mapa é <b>esquemático por distrito</b> da Guarda Costeira, não coordenada exata — a fonte publica nome, prefeitura e município, não posição.',
  'Closed universe: the <b>official Japan Coast Guard （海上保安庁） list</b>, read on <b>13 Dec 2026</b>. About <b>120 lighthouses</b> were built in the Meiji era (45 years); <b>64 still work</b> as navigation aids — about half. Tap a dot on the map: each dot is one lighthouse from the list. The map is <b>schematic by Coast Guard district</b>, not exact coordinates — the source publishes name, prefecture and municipality, not position.',
  '閉じた母集団：<b>海上保安庁の公式一覧</b>（<b>2026年12月13日</b>に確認）。明治時代の45年間に築かれた灯台は<b>約120基</b>、いまも航路標識として機能しているのは<b>64基</b>、およそ半分。地図の点をタップしてください。1点が一覧の灯台1基です。地図は<b>管区ごとの模式図</b>で、正確な座標ではありません。公式一覧にあるのは名称・都道府県・市町村で、位置ではありません。'),
 ('112 das 1.234 nasceram em 1993, o primeiro ano do registro — o ano seguinte na fila é 1999, com 81. O nome mais longo tem <b>26 caracteres</b>: むつざわスマートウェルネスタウン・道の駅・つどいの郷 (Chiba). Nome de 2 caracteres: <b>147</b> no cadastro oficial; de 1 caractere, só 2: 和 (Kyoto) e 錦 (Kumamoto). Divergência declarada: o resumo aprovado dizia 77 nomes de 2 caracteres — 77 é a contagem de estações nascidas em 1997; vale o banco.',
  '112 of the 1,234 were born in 1993, the registry’s first year — next in line is 1999, with 81. The longest name has <b>26 characters</b>: むつざわスマートウェルネスタウン・道の駅・つどいの郷 (Chiba). Two-character names: <b>147</b> in the official registry; one-character names, only 2: 和 (Kyoto) and 錦 (Kumamoto). Declared divergence: the approved summary said 77 two-character names — 77 is the count of stations born in 1997; the bank wins.',
  '1,234のうち112が登録初年の1993年生まれ。次は1999年の81。最も長い名前は<b>26文字</b>：むつざわスマートウェルネスタウン・道の駅・つどいの郷（千葉県）。2文字の名前は公式登録で<b>147</b>。1文字は2つだけ：和（京都府）と錦（熊本県）。食い違いの明記：承認済み要約は「2文字が77」としていましたが、77は1997年生まれの駅数です。データが正です。'),
 ('Universo fechado: o <b>catálogo da casa — 19 cartas, 15 com preço/fonte/data e 5 com histórico</b> de mais de um ponto. Régua única: variação do primeiro ao último ponto do histórico. <b>Selo declarado: isto é ranking do nosso catálogo, não do mercado.</b> As 4 cartas sem preço conferido ficam fora — nunca ¥0 fingindo preço.',
  'Closed universe: the <b>house catalog — 19 cards, 15 with price/source/date and 5 with a history</b> of more than one point. One ruler: change from the history’s first to last point. <b>Declared up front: this is our catalog’s ranking, not the market’s.</b> The 4 cards with no checked price stay out — never a fake ¥0.',
  '閉じた母集団：<b>家のカタログ——19枚、価格・出典・日付つきが15枚、履歴が2点以上あるのが5枚</b>。物差しは一つ：履歴の最初から最後までの変化。<b>明記：これは市場の順位ではなく、家のカタログ内の順位です。</b>価格を確認できていない4枚は外します。価格のふりをした0円は出しません。'),
 ('Fora da conta, com motivo: 5 fichas marcadas “pode” cujo trecho não prova (神鍋高原 fala de camping vizinho; Ｒ２９０とちお, de etiqueta noturna; 湯西川, de camping; 湧水の郷しおや e 花かげの郷まきおか citam trecho de outra estação) e 7 marcadas “proibido” sem trecho que prove (ひろさき、奥入瀬、上ノ国もんじゅ、流氷街道網走、ちくさ、白馬、川口・あんぎょう). Quando a releitura provar, entram.',
  'Out of the count, with reasons: 5 cards marked “can” whose passage doesn’t prove it (神鍋高原 mentions a neighboring campground; Ｒ２９０とちお, night etiquette; 湯西川, a campground; 湧水の郷しおや and 花かげの郷まきおか quote another station’s passage) and 7 marked “banned” with no proving passage (ひろさき, 奥入瀬, 上ノ国もんじゅ, 流氷街道網走, ちくさ, 白馬, 川口・あんぎょう). When a re-read proves them, they enter.',
  '理由つきで数から外したもの：「可」マークだが引用文が証明しない5件（神鍋高原は近くのキャンプ場、Ｒ２９０とちおは夜間のマナー、湯西川はキャンプ場、湧水の郷しおやと花かげの郷まきおかは別の駅の引用）と、「禁止」マークだが証明する引用がない7件（ひろさき、奥入瀬、上ノ国もんじゅ、流氷街道網走、ちくさ、白馬、川口・あんぎょう）。再読で証明できたら入ります。'),
 ('Universo: os <b>118 onsen de uso diurno lidos</b> pela casa (7–10/12/2026, seis prefeituras). Régua: o que está escrito na página oficial. <b>3 têm veredito “aceita com adesivo” no banco, mas só 2 provam pelo trecho</b>; <b>6 proíbem</b> por escrito; <b>109 NÃO DIZEM</b> — e nenhum diz “entra livre”. NÃO DIZ não é “pode”.',
  'Universe: the <b>118 day-use onsen read</b> by the house (Dec 7–10, 2026, six prefectures). Ruler: what is written on the official page. <b>3 carry a “sticker OK” verdict in the bank, but only 2 prove it by their passage</b>; <b>6 ban</b> in writing; <b>109 are NOT STATED</b> — and none says “come on in”. NOT STATED is not a “can”.',
  '母集団：家が読んだ<b>日帰り温泉118</b>（2026年12月7〜10日、6県）。物差し：公式ページに書かれていること。<b>データ上「シールで可」の判定は3件、しかし引用文で証明できるのは2件</b>。<b>書面で禁止が6</b>、<b>記載なしが109</b>。「自由に入れる」と言う所は一つもありません。「記載なし」は「可」ではありません。'),
 ('A terceira casa com veredito de adesivo, 湯の華銭湯 瑞祥 上山田本館 (Nagano), ficou fora: o trecho citado (“大小問わず刺青、タトゥーのある方(シールも含む)”) é ambíguo — pode ser lista de proibição. Até a releitura provar, não conta como “aceita”. Pra tatuagem grande demais pro adesivo, a rota provada é banho privativo — ver o arquivo das listas de banho.',
  'The third house with a sticker verdict, 湯の華銭湯 瑞祥 上山田本館 (Nagano), stayed out: its quoted passage (“大小問わず刺青、タトゥーのある方(シールも含む)”) is ambiguous — it may be a ban list. Until a re-read proves it, it does not count as “accepts”. For a tattoo too big for a sticker, the proven route is a private bath — see the bath-lists archive.',
  'シール可の判定がある3件目、湯の華銭湯 瑞祥 上山田本館（長野県）は外しました。引用文（「大小問わず刺青、タトゥーのある方(シールも含む)」）があいまいで、禁止リストの可能性があります。再読で証明できるまで「受け入れ」とは数えません。シールに収まらない大きなタトゥーの証明済みの道は貸切風呂です。お風呂リストのアーカイブを見てください。'),
 ('12 dos 64 não trazem município na lista oficial e 37 não trazem prefeitura na linha — a página da fonte agrupa por distrito e omite o que se repete. Onde a fonte não diz, escrevemos NÃO DIZ, sem completar de memória. Nenhum farol de Okinawa ou do interior: farol é coisa de costa, e a lista desenha o litoral do Japão.',
  '12 of the 64 have no municipality in the official list and 37 have no prefecture on their line — the source page groups by district and omits repeats. Where the source does not say, we write NOT STATED instead of filling from memory. No lighthouse in Okinawa or inland: lighthouses belong to the coast, and the list draws Japan’s shoreline.',
  '64基のうち12基は公式一覧に市町村がなく、37基は行に都道府県がありません。一覧は管区ごとにまとめられ、繰り返しは省略されています。出典が言わないところは、記憶で埋めず「記載なし」と書きます。沖縄にも内陸にもありません。灯台は海岸のもの。一覧が日本の海岸線を描いています。'),
 ('Universo fechado: <b>405 preços oficiais</b> — 81 cidades × 5 itens, <b>outubro de 2026</b>, Pesquisa de Preços de Varejo do Escritório de Estatística (via e-Stat), coletados pela casa em 30/11/2026. Régua única: razão entre a cidade mais cara e a mais barata de cada item. <b>Um mês só: não sustenta tendência.</b>',
  'Closed universe: <b>405 official prices</b> — 81 cities × 5 items, <b>October 2026</b>, Statistics Bureau Retail Price Survey (via e-Stat), collected by the house on Nov 30, 2026. One ruler: ratio between each item’s priciest and cheapest city. <b>One month only: it cannot support a trend.</b>',
  '閉じた母集団：<b>公式価格405</b>——81都市×5品目、<b>2026年10月</b>、総務省統計局・小売物価統計調査（e-Stat経由）、家が2026年11月30日に収集。物差しは一つ：品目ごとに最も高い都市と最も安い都市の比率。<b>1か月だけなので、傾向は言えません。</b>'),
 ('Divergência declarada: no catálogo, o campo “preço” do Shanks diz ¥666.000 e o último ponto do histórico diz ¥663.000 (mesma data, 4/12/2026). A variação usa a série do histórico, ponta a ponta. Fonte de cada carta está no item; preço de carta muda todo dia — confira antes de decidir.',
  'Declared divergence: in the catalog, Shanks’ “price” field says ¥666,000 and the history’s last point says ¥663,000 (same date, Dec 4, 2026). The change uses the history series, end to end. Each card’s source is on its item; card prices move daily — check before deciding.',
  '食い違いの明記：カタログではシャンクスの「価格」欄が666,000円、履歴の最後の点が663,000円です（同じ2026年12月4日）。変化率は履歴の系列を端から端まで使っています。各カードの出典は項目にあります。カード価格は毎日動くので、決める前に確認してください。'),
 ('Naha é a cidade mais cara em 3 dos 5 itens (leite, arroz não-Koshihikari e gasolina). A gasolina é o item mais igual do país nesta foto: 13% de ponta a ponta. Declarado: o arroz de ¥4.514 é o <b>não-Koshihikari</b>, comparado com Fukui (¥2.817) — não com Kawaguchi.',
  'Naha is the priciest city in 3 of the 5 items (milk, non-Koshihikari rice and gasoline). Gasoline is the most equal item in the country in this snapshot: 13% end to end. Declared: the ¥4,514 rice is the <b>non-Koshihikari</b>, compared with Fukui (¥2,817) — not Kawaguchi.',
  '那覇は5品目中3品目（牛乳、コシヒカリ以外の米、ガソリン）で最も高い都市です。ガソリンはこの写真で全国一均一な品目：端から端まで13%。明記：4,514円の米は<b>コシヒカリ以外</b>で、比較相手は福井（2,817円）です。川口ではありません。'),
 ('Lista nova entra uma por semana, cortada do banco ou de fonte pública com licença conferida antes da leitura. Item só entra se o trecho prova; trecho ambíguo fica fora com o motivo escrito. As listas antigas de banho continuam inteiras no arquivo, sem perder dado.',
  'A new list arrives once a week, cut from the bank or from a public source whose license is checked before reading. An item only enters if its quoted passage proves it; an ambiguous passage stays out with the reason written. The old bath lists remain whole in the archive, with no data lost.',
  '新しいリストは週に1つ、データか、読む前にライセンスを確認した公開出典から切り出します。項目は引用文が証明するときだけ入り、あいまいな引用は理由を書いて外します。古いお風呂リストはデータを失わず、アーカイブにそのまま残ります。'),
 ('Nada aqui é opinião nem número de memória. Cada lista tem <b>universo fechado</b> (o denominador está escrito), <b>uma régua só</b> de ranking e <b>fonte + data em cada número</b>. Quando a fonte não diz, a lista escreve <b>NÃO DIZ</b> — nunca chuta.',
  'Nothing here is opinion or a number from memory. Each list has a <b>closed universe</b> (the denominator is written down), <b>a single ranking ruler</b>, and <b>source + date on every number</b>. When the source does not say, the list writes <b>NOT STATED</b> — it never guesses.',
  'ここにあるのは意見でも記憶の数字でもありません。各リストには<b>閉じた母集団</b>（分母を明記）、<b>順位の物差しは一つ</b>、そして<b>すべての数字に出典と日付</b>があります。出典が言っていないことは<b>「記載なし」</b>と書きます。推測はしません。'),
 ('Universo fechado: o <b>registro oficial do MLIT, 1.234 michi-no-eki</b> (base da casa gerada em 27/11/2026 da lista oficial de 4/9/2026). Régua única: estações por prefeitura. A única de Tóquio é <b>八王子滝山 (Hachioji Takiyama), registrada em 2005</b>.',
  'Closed universe: the <b>official MLIT registry, 1,234 michi-no-eki</b> (house base generated Nov 27, 2026 from the official list of Sep 4, 2026). One ruler: stations per prefecture. Tokyo’s only one is <b>八王子滝山 (Hachioji Takiyama), registered in 2005</b>.',
  '閉じた母集団：<b>国土交通省の公式登録、道の駅1,234</b>（家の基礎データは2026年9月4日の公式一覧から2026年11月27日に生成）。物差しは一つ、都道府県ごとの駅数。東京の唯一の駅は<b>八王子滝山、2005年登録</b>です。'),
 ('As cinco listas geradas das 132 fichas de banho (banho privativo, tatuagem e adesivo, café com chuveiro grátis, banho até ¥650, fora de hora) seguem publicadas como arquivo declarado, do jeito que foram geradas em 11/12/2026.',
  'The five lists generated from the 132 bath cards (private baths, tattoo stickers, free-shower cafés, baths up to ¥650, off-hours baths) stay published as a declared archive, exactly as generated on Dec 11, 2026.',
  '132のお風呂カードから生成した5つのリスト（貸切風呂、タトゥーとシール、シャワー無料カフェ、650円までのお風呂、早朝・深夜のお風呂）は、2026年12月11日に生成したまま、宣言済みアーカイブとして公開を続けます。'),
 ('Página gerada em <b>13 de dez de 2026</b> dos arquivos do banco da casa. Número que divergiu do resumo aprovado foi corrigido pelo banco e a divergência está declarada na lista.',
  'Page generated on <b>Dec 13, 2026</b> from the house bank files. Any number that diverged from the approved summary was corrected by the bank, and the divergence is declared in the list.',
  'このページは<b>2026年12月13日</b>に家のデータファイルから生成しました。承認済みの要約と食い違った数字はデータに合わせて直し、食い違いはリスト内に明記しています。'),
 ('<b>Orientação geral citada</b> na página da cidade: o MLIT pede para não usar estacionamento comum como hospedagem. Não é proibição da estação.',
  '<b>General guidance cited</b> on the city page: MLIT asks people not to use ordinary parking lots as lodging. Not a ban by the station.',
  '市のページに引用された<b>一般的案内</b>：国土交通省は一般駐車場を宿泊目的で使わないよう案内しています。駅の禁止ではありません。'),
 ('<b>PODE, oficial</b> — provado no trecho abaixo. RV Park <b>¥3.500</b>/noite com energia e Wi-Fi; o onsen da estação fica a 1 min a pé.',
  '<b>CAN, official</b> — proven by the passage below. RV Park <b>¥3,500</b>/night with power and Wi-Fi; the station onsen is a 1-minute walk.',
  '<b>可、公式</b>——下の引用文で証明。RVパーク1泊<b>3,500円</b>、電源とWi-Fiつき。駅の温泉まで徒歩1分。'),
 ('<b>-40,0%</b> — de ¥600.000 (2026-11-21) a ¥360.000 (2026-11-25), condição A (美品). A queda inteira em <b>4 dias</b> (21→25/11/2026).',
  '<b>-40.0%</b> — from ¥600,000 (2026-11-21) to ¥360,000 (2026-11-25), condition A (美品). The whole fall in <b>4 days</b> (Nov 21→25, 2026).',
  '<b>-40.0%</b>——¥600,000（2026-11-21）から¥360,000（2026-11-25）へ、状態A (美品)。下落の全部が<b>4日間</b>（2026年11月21→25日）。'),
 ('<b>PODE, oficial</b> — provado no trecho abaixo. RV Park: <b>¥1.530</b> sem energia, ¥2.550 com energia, reserva obrigatória.',
  '<b>CAN, official</b> — proven by the passage below. RV Park: <b>¥1,530</b> without power, ¥2,550 with power, reservation required.',
  '<b>可、公式</b>——下の引用文で証明。RVパーク：電源なし<b>1,530円</b>、電源あり2,550円、要予約。'),
 ('<b>¥4.297</b> em Hachioji (八王子市) contra <b>¥2.949</b> em Miyazaki (宮崎市) — <b>+45,7%</b> de ponta a ponta.',
  '<b>¥4,297</b> in Hachiōji (八王子市) vs <b>¥2,949</b> in Miyazaki (宮崎市) — <b>+45.7%</b> end to end.',
  '八王子市で<b>¥4,297</b>、宮崎市で<b>¥2,949</b>——端から端まで<b>+45.7%</b>。'),
 ('Tatuagem <b>não entra</b> — proibição escrita. A proibição inclui <b>selo de tatuagem e body paint</b>.',
  'Tattoos <b>can’t enter</b> — written ban. The ban includes <b>tattoo stickers and body paint</b>.',
  'タトゥーは<b>入れません</b>——書面の禁止。禁止には<b>タトゥーシールとボディペイント</b>も含まれます。'),
 ('Tatuagem <b>pode entrar coberta com adesivo</b>. Condição: cobrir com <b>até 8 selos</b> designados.',
  'Tattoos <b>can enter covered by a sticker</b>. Condition: cover it with <b>up to 8</b> designated seals.',
  'タトゥーは<b>シールで隠せば入れます</b>。条件：指定のカバーシール<b>8枚まで</b>で隠せること。'),
 ('<b>PODE, oficial</b> — provado no trecho abaixo. A página escreve que <b>não é proibido</b> aqui.',
  '<b>CAN, official</b> — proven by the passage below. The page writes that it is <b>not banned</b> here.',
  '<b>可、公式</b>——下の引用文で証明。ページには、ここでは<b>禁止されていない</b>と書かれています。'),
 ('<b>¥374</b> em Naha (那覇市) contra <b>¥211</b> em Kawaguchi (川口市) — <b>+77,3%</b> de ponta a ponta.',
  '<b>¥374</b> in Naha (那覇市) vs <b>¥211</b> in Kawaguchi (川口市) — <b>+77.3%</b> end to end.',
  '那覇市で<b>¥374</b>、川口市で<b>¥211</b>——端から端まで<b>+77.3%</b>。'),
 ('<b>¥371</b> em Oita (大分市) contra <b>¥225</b> em Hachinohe (八戸市) — <b>+64,9%</b> de ponta a ponta.',
  '<b>¥371</b> in Ōita (大分市) vs <b>¥225</b> in Hachinohe (八戸市) — <b>+64.9%</b> end to end.',
  '大分市で<b>¥371</b>、八戸市で<b>¥225</b>——端から端まで<b>+64.9%</b>。'),
 ('<b>¥4.514</b> em Naha (那覇市) contra <b>¥2.817</b> em Fukui (福井市) — <b>+60,2%</b> de ponta a ponta.',
  '<b>¥4,514</b> in Naha (那覇市) vs <b>¥2,817</b> in Fukui (福井市) — <b>+60.2%</b> end to end.',
  '那覇市で<b>¥4,514</b>、福井市で<b>¥2,817</b>——端から端まで<b>+60.2%</b>。'),
 ('<b>¥184</b> em Naha (那覇市) contra <b>¥163</b> em Urayasu (浦安市) — <b>+12,9%</b> de ponta a ponta.',
  '<b>¥184</b> in Naha (那覇市) vs <b>¥163</b> in Urayasu (浦安市) — <b>+12.9%</b> end to end.',
  '那覇市で<b>¥184</b>、浦安市で<b>¥163</b>——端から端まで<b>+12.9%</b>。'),
 ('<b>1</b> estação: 八王子滝山 (Hachioji Takiyama), em Hachioji, registrada em agosto de 2005.',
  '<b>1</b> station: 八王子滝山 (Hachioji Takiyama), in Hachioji, registered August 2005.',
  '駅は<b>1</b>つ：八王子滝山（八王子市）、2005年8月登録。'),
 ('<b>-60,7%</b> — de ¥1.688.888 (2026-07-12) a ¥663.000 (2026-12-04), condição PSA 10.',
  '<b>-60.7%</b> — from ¥1,688,888 (2026-07-12) to ¥663,000 (2026-12-04), condition PSA 10.',
  '<b>-60.7%</b>——¥1,688,888（2026-07-12）から¥663,000（2026-12-04）へ、状態PSA 10。'),
 ('<b>-16,3%</b> — de ¥215.000 (2026-09-28) a ¥179.999 (2026-11-23), condição PSA 10.',
  '<b>-16.3%</b> — from ¥215,000 (2026-09-28) to ¥179,999 (2026-11-23), condition PSA 10.',
  '<b>-16.3%</b>——¥215,000（2026-09-28）から¥179,999（2026-11-23）へ、状態PSA 10。'),
 ('<b>+26,7%</b> — de ¥450.000 (2026-09-23) a ¥570.000 (2026-11-19), condição PSA 10.',
  '<b>+26.7%</b> — from ¥450,000 (2026-09-23) to ¥570,000 (2026-11-19), condition PSA 10.',
  '<b>+26.7%</b>——¥450,000（2026-09-23）から¥570,000（2026-11-19）へ、状態PSA 10。'),
 ('<b>+27,8%</b> — de ¥1.080 (2026-11-27) a ¥1.380 (2026-12-11), condição A (美品).',
  '<b>+27.8%</b> — from ¥1,080 (2026-11-27) to ¥1,380 (2026-12-11), condition A (美品).',
  '<b>+27.8%</b>——¥1,080（2026-11-27）から¥1,380（2026-12-11）へ、状態A (美品)。'),
 ('<b>NÃO PODE</b> — proibição escrita da estação, no trecho abaixo.',
  '<b>CAN’T</b> — the station’s written ban, in the passage below.',
  '<b>不可</b>——駅の書面禁止、下の引用文。'),
 ('<b>PODE, oficial</b> — provado no trecho abaixo.',
  '<b>CAN, official</b> — proven by the passage below.',
  '<b>可、公式</b>——下の引用文で証明。'),
 ('Tatuagem <b>pode entrar coberta com adesivo</b>.',
  'Tattoos <b>can enter covered by a sticker</b>.',
  'タトゥーは<b>シールで隠せば入れます</b>。'),
 ('Tatuagem <b>não entra</b> — proibição escrita.',
  'Tattoos <b>can’t enter</b> — written ban.',
  'タトゥーは<b>入れません</b>——書面の禁止。'),
 ('<b>128</b> estações registradas.',
  '<b>128</b> registered stations.',
  '登録駅は<b>128</b>。'),
 ('<b>55</b> estações registradas.',
  '<b>55</b> registered stations.',
  '登録駅は<b>55</b>。'),
 ('<b>54</b> estações registradas.',
  '<b>54</b> registered stations.',
  '登録駅は<b>54</b>。'),
 ('<b>42</b> estações registradas.',
  '<b>42</b> registered stations.',
  '登録駅は<b>42</b>。'),
 ('<b>39</b> estações registradas.',
  '<b>39</b> registered stations.',
  '登録駅は<b>39</b>。'),
 ('<b>11</b> estações registradas.',
  '<b>11</b> registered stations.',
  '登録駅は<b>11</b>。'),
 ('<b>10</b> estações registradas.',
  '<b>10</b> registered stations.',
  '登録駅は<b>10</b>。'),
 ('<b>6</b> estações registradas.',
  '<b>6</b> registered stations.',
  '登録駅は<b>6</b>。'),
 ('<title>WEEKLY LISTS — seis listas do banco provado | AGAINDEX</title>',
  '<title>WEEKLY LISTS — six lists from the proven bank | AGAINDEX</title>',
  '<title>WEEKLY LISTS — 確かめたデータからの6つのリスト | AGAINDEX</title>'),
 ('<p class="kicker">SALA DAS LISTAS · WEEKLY LISTS</p>',
  '<p class="kicker">THE LISTS ROOM · WEEKLY LISTS</p>',
  '<p class="kicker">リストの部屋 · WEEKLY LISTS</p>'),
 ('<h1>Seis listas que nascem do banco provado</h1>',
  '<h1>Six lists born from the proven bank</h1>',
  '<h1>確かめたデータから生まれた6つのリスト</h1>'),
 ('<h2>Resumo citável (o que esta página prova)</h2>',
  '<h2>Citable summary (what this page proves)</h2>',
  '<h2>引用できる要約（このページが証明すること）</h2>'),
 ('<h2>Tóquio tem UMA estação de estrada. Hokkaido tem 128.</h2>',
  '<h2>Tokyo has ONE roadside station. Hokkaido has 128.</h2>',
  '<h2>東京の道の駅は1つだけ。北海道は128。</h2>'),
 ('<h2>Dormir no carro: onde é oficial, onde é proibido por escrito</h2>',
  '<h2>Sleeping in the car: where it is official, where it is banned in writing</h2>',
  '<h2>車中泊：公式な場所と、書面で禁止の場所</h2>'),
 ('<h2>Tatuagem no onsen: de 118 banhos, só 9 dizem alguma coisa</h2>',
  '<h2>Tattoos at onsen: of 118 baths, only 9 say anything</h2>',
  '<h2>温泉のタトゥー：118のお風呂で、何か言っているのは9だけ</h2>'),
 ('<h2>O leite custa 77% mais em Naha do que em Kawaguchi</h2>',
  '<h2>Milk costs 77% more in Naha than in Kawaguchi</h2>',
  '<h2>牛乳は川口より那覇で77%高い</h2>'),
 ('<h2>A carta de ¥1,69 milhão que virou ¥663 mil</h2>',
  '<h2>The ¥1.69 million card that became ¥663k</h2>',
  '<h2>169万円のカードが66万3千円になった</h2>'),
 ('<h2>64 faróis da era Meiji ainda guiam navios</h2>',
  '<h2>64 Meiji-era lighthouses still guide ships</h2>',
  '<h2>明治の灯台64基が、いまも船を導いている</h2>'),
 ('<h2>Arquivo: as listas de banho</h2>',
  '<h2>Archive: the bath lists</h2>',
  '<h2>アーカイブ：お風呂のリスト</h2>'),
 ('<h2>A regra da sala</h2>',
  '<h2>The room’s rule</h2>',
  '<h2>この部屋のルール</h2>'),
 ('<div class="item-top"><h3>Hokkaido</h3><span class="lugar">北海道</span></div>',
  '<div class="item-top"><h3>Hokkaido</h3><span class="lugar">北海道</span></div>',
  '<div class="item-top"><h3>北海道</h3></div>'),
 ('<div class="item-top"><h3>Gifu</h3><span class="lugar">岐阜県</span></div>',
  '<div class="item-top"><h3>Gifu</h3><span class="lugar">岐阜県</span></div>',
  '<div class="item-top"><h3>岐阜県</h3></div>'),
 ('<div class="item-top"><h3>Nagano</h3><span class="lugar">長野県</span></div>',
  '<div class="item-top"><h3>Nagano</h3><span class="lugar">長野県</span></div>',
  '<div class="item-top"><h3>長野県</h3></div>'),
 ('<div class="item-top"><h3>Niigata</h3><span class="lugar">新潟県</span></div>',
  '<div class="item-top"><h3>Niigata</h3><span class="lugar">新潟県</span></div>',
  '<div class="item-top"><h3>新潟県</h3></div>'),
 ('<div class="item-top"><h3>Iwate</h3><span class="lugar">岩手県</span></div>',
  '<div class="item-top"><h3>Iwate</h3><span class="lugar">岩手県</span></div>',
  '<div class="item-top"><h3>岩手県</h3></div>'),
 ('<div class="item-top"><h3>Saga</h3><span class="lugar">佐賀県</span></div>',
  '<div class="item-top"><h3>Saga</h3><span class="lugar">佐賀県</span></div>',
  '<div class="item-top"><h3>佐賀県</h3></div>'),
 ('<div class="item-top"><h3>Osaka</h3><span class="lugar">大阪府</span></div>',
  '<div class="item-top"><h3>Osaka</h3><span class="lugar">大阪府</span></div>',
  '<div class="item-top"><h3>大阪府</h3></div>'),
 ('<div class="item-top"><h3>Okinawa</h3><span class="lugar">沖縄県</span></div>',
  '<div class="item-top"><h3>Okinawa</h3><span class="lugar">沖縄県</span></div>',
  '<div class="item-top"><h3>沖縄県</h3></div>'),
 ('<div class="item-top"><h3>Kanagawa</h3><span class="lugar">神奈川県</span></div>',
  '<div class="item-top"><h3>Kanagawa</h3><span class="lugar">神奈川県</span></div>',
  '<div class="item-top"><h3>神奈川県</h3></div>'),
 ('<div class="item-top"><h3>Tóquio</h3><span class="lugar">東京都</span></div>',
  '<div class="item-top"><h3>Tokyo</h3><span class="lugar">東京都</span></div>',
  '<div class="item-top"><h3>東京都</h3></div>'),
 ('<h3 class="sub">E onde é proibido por escrito</h3>',
  '<h3 class="sub">And where it is banned in writing</h3>',
  '<h3 class="sub">そして書面で禁止の場所</h3>'),
 ('<h3 class="sub">E onde é proibido por escrito (6)</h3>',
  '<h3 class="sub">And where it is banned in writing (6)</h3>',
  '<h3 class="sub">そして書面で禁止の場所（6）</h3>'),
 ('<h3>Leite (caixa)</h3>',
  '<h3>Milk (carton)</h3>',
  '<h3>牛乳（紙パック）</h3>'),
 ('<h3>Ovos</h3>',
  '<h3>Eggs</h3>',
  '<h3>鶏卵</h3>'),
 ('<h3>Arroz 5 kg (não-Koshihikari)</h3>',
  '<h3>Rice 5 kg (non-Koshihikari)</h3>',
  '<h3>うるち米5kg（コシヒカリ以外）</h3>'),
 ('<h3>Arroz 5 kg (Koshihikari)</h3>',
  '<h3>Rice 5 kg (Koshihikari)</h3>',
  '<h3>うるち米5kg（コシヒカリ）</h3>'),
 ('<h3>Gasolina 1 L</h3>',
  '<h3>Gasoline 1 L</h3>',
  '<h3>ガソリン1L</h3>'),
 ('<h3>Mapa esquemático por distrito — toque num farol</h3>',
  '<h3>Schematic map by district — tap a lighthouse</h3>',
  '<h3>管区ごとの模式地図 — 灯台をタップ</h3>'),
 ('<h3>Todos os 64, por distrito</h3>',
  '<h3>All 64, by district</h3>',
  '<h3>全64基、管区ごと</h3>'),
 ('01 · Uma estação em Tóquio',
  '01 · One station in Tokyo',
  '01 · 東京に1つだけ'),
 ('02 · Dormir no carro',
  '02 · Sleeping in the car',
  '02 · 車中泊'),
 ('03 · Tatuagem no onsen',
  '03 · Tattoos at onsen',
  '03 · 温泉のタトゥー'),
 ('04 · O leite de Naha',
  '04 · Naha’s milk',
  '04 · 那覇の牛乳'),
 ('05 · A carta que caiu',
  '05 · The card that fell',
  '05 · 下がったカード'),
 ('06 · Faróis Meiji',
  '06 · Meiji lighthouses',
  '06 · 明治期灯台'),
 ('Arquivo · listas de banho',
  'Archive · bath lists',
  'アーカイブ · お風呂リスト'),
 ('<a href="https://www.kaiho.mlit.go.jp/soshiki/koutsuu/top.html">Fonte oficial: Guarda Costeira do Japão · lido em 13/12/2026 · PDL1.0 →</a>',
  '<a href="https://www.kaiho.mlit.go.jp/soshiki/koutsuu/top.html">Official source: Japan Coast Guard · read Dec 13, 2026 · PDL1.0 →</a>',
  '<a href="https://www.kaiho.mlit.go.jp/soshiki/koutsuu/top.html">公式出典：海上保安庁 · 2026年12月13日確認 · PDL1.0 →</a>'),
 ('<a href="../../diretorio/michi-no-eki.html">ver no diretório de estações →</a>',
  '<a href="../../../diretorio/en/michi-no-eki.html">see in the station directory →</a>',
  '<a href="../../../diretorio/ja/michi-no-eki.html">駅ディレクトリで見る →</a>'),
 ('ver a ficha no diretório de banhos →',
  'see the card in the bath directory →',
  'お風呂ディレクトリでカードを見る →'),
 ('ver no catálogo de cartas →',
  'see in the card catalog →',
  'カードカタログで見る →'),
 ('<a href="arquivo-banhos.html">abrir o arquivo das listas de banho →</a>',
  '<a href="bath-archive.html">open the bath-lists archive →</a>',
  '<a href="bath-archive.html">お風呂リストのアーカイブを開く →</a>'),
 ('>fonte</a>',
  '>source</a>',
  '>出典</a>'),
 ('registro oficial MLIT · base da casa 27/11/2026',
  'official MLIT registry · house base Nov 27, 2026',
  '国土交通省公式登録 · 家の基礎データ2026年11月27日'),
 ('preço oficial out/2026 · coletado 30/11/2026',
  'official price Oct 2026 · collected Nov 30, 2026',
  '2026年10月の公式価格 · 2026年11月30日収集'),
 ('Fonte oficial: Guarda Costeira do Japão · lido em 13/12/2026 · PDL1.0',
  'Official source: Japan Coast Guard · read Dec 13, 2026 · PDL1.0',
  '公式出典：海上保安庁 · 2026年12月13日確認 · PDL1.0'),
 ('SNKRDUNK — vendas recentes PSA10 · 2026-12-04',
  'SNKRDUNK — recent PSA10 sales · 2026-12-04',
  'SNKRDUNK — PSA10の最近の売買 · 2026-12-04'),
 ('SNKRDUNK —相場 geral, ranking 25/11 · 2026-11-25',
  'SNKRDUNK — general market price （相場）, Nov 25 ranking · 2026-11-25',
  'SNKRDUNK — 相場全般、11月25日のランキング · 2026-11-25'),
 ('SNKRDUNK — última venda PSA10 · 2026-11-23',
  'SNKRDUNK — latest PSA10 sale · 2026-11-23',
  'SNKRDUNK — PSA10の直近の売買 · 2026-11-23'),
 ('SNKRDUNK — vendas PSA10 · 2026-11-19',
  'SNKRDUNK — PSA10 sales · 2026-11-19',
  'SNKRDUNK — PSA10の売買 · 2026-11-19'),
 ('Card Rush via Tokyo Card Report — preço de venda em loja japonesa, com imposto, listagem padrão sem tag de condição, estoque 1 · 2026-12-11',
  'Card Rush via Tokyo Card Report — Japanese shop selling price, tax included, standard listing with no condition tag, stock 1 · 2026-12-11',
  'Card Rush（Tokyo Card Report経由）— 日本の店舗販売価格、税込、状態タグなしの通常出品、在庫1 · 2026-12-11'),
 ('<span>ainda em função</span>',
  '<span>still in service</span>',
  '<span>いまも機能中</span>'),
 ('<span>construídos na era Meiji</span>',
  '<span>built in the Meiji era</span>',
  '<span>明治期に築造</span>'),
 ('<span>anos de era Meiji</span>',
  '<span>years of Meiji</span>',
  '<span>明治の年数</span>'),
 ('<span>distritos da Guarda Costeira</span>',
  '<span>Coast Guard districts</span>',
  '<span>海上保安庁の管区</span>'),
 ('<p>Toque num ponto do mapa pra abrir a ficha.</p>',
  '<p>Tap a dot on the map to open its card.</p>',
  '<p>地図の点をタップするとカードが開きます。</p>'),
 ('aria-label="Mapa esquemático por distrito — toque num farol"',
  'aria-label="Schematic map by district — tap a lighthouse"',
  'aria-label="管区ごとの模式地図 — 灯台をタップ"'),
 ('Buscar farol ou cidade…',
  'Search lighthouse or town…',
  '灯台名・市町村で検索…'),
 ('<span class="provado">lido em ',
  '<span class="provado">read on ',
  '<span class="provado">読取日 '),
 ('NÃO DIZ na fonte',
  'NOT STATED in the source',
  '公式一覧に記載なし'),
 ('>Distrito ',
  '>District ',
  '>管区 '),
]

# SEM COBERTURA / OBSERVAÇÕES (não são entradas de TEXTOS):
# - Rodapé: a página PT atual não tem elemento .agxfoot no corpo (só o CSS);
#   não há texto de rodapé para traduzir aqui. O bloco de rodapé do gerador
#   velho (regex + assert) precisa ser ajustado/removido fora de TEXTOS,
#   senão a geração quebra mesmo com este dicionário.
# - hrefs de banhos (../../diretorio/banhos.html#...) ficam para o gerador,
#   que já reescreve para ../../../diretorio/<lang>/banhos.html#...; o texto
#   do link está traduzido acima. Os demais hrefs relativos que mudam de
#   nível (manifest, ícones, sw.js, capa, diretório de estações, arquivo)
#   estão nas tuplas. ../cards/ vale igual nos três níveis e não entra.
#   sw.js: a tupla deixa register('../../sw.js'); o pós-processamento do
#   gerador velho troca isso por '../../../sw.js' (raiz do repo, onde o
#   sw.js existe) — se esse pós-processamento sair, ajustar a tupla.
# - Comentários HTML/CSS em português (SEO, menu v2/v3, mapa farois) e nomes
#   de classe/id/data-* não são texto visível e ficam como estão.
# - Citações japonesas dos trechos, nomes japoneses de estações/onsen/faróis,
#   municípios/prefeituras em japonês e data-busca ficam idênticos nas três
#   línguas, por desenho (citação/fonte não se traduz).
# - Divergência herdada da fonte, traduzida fielmente sem corrigir fato:
#   título/h1 dizem "seis listas", mas meta description e resumo GEO dizem
#   "Cinco listas" (five / 5つ). Quem decide o número é a página PT.
# - Números/valores idênticos; só o formato é nativo (1.234 -> 1,234;
#   +77,3% -> +77.3%; ¥1.688.888 -> ¥1,688,888; datas 4/9/2026 ->

MESES = {"jan":1,"fev":2,"mar":3,"abr":4,"mai":5,"jun":6,"jul":7,"ago":8,
         "set":9,"out":10,"nov":11,"dez":12}
MESES_EN = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

def datas_nativas(html, lang):
    def troca(m):
        d, mes, ano = int(m.group(1)), MESES[m.group(2)], m.group(3)
        if lang == "en":
            return f"{MESES_EN[mes-1]} {d}, {ano}"
        return f"{ano}年{mes}月{d}日"
    return re.sub(r"(\d{1,2}) de (jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez) de (\d{4})",
                  troca, html)

def gerar(lang):
    html = open(FONTE, encoding="utf-8").read()
    idx = 1 if lang == "en" else 2
    faltando = []
    for linha in TEXTOS:
        if linha[0] not in html:
            faltando.append(linha[0][:70])
        html = html.replace(linha[0], linha[idx])
    if faltando:
        raise SystemExit(f"listas/{lang}: frases PT não encontradas: {faltando}")
    html = datas_nativas(html, lang)
    # valor igual, separador da língua: ¥1.100 -> ¥1,100
    html = re.sub(r"¥(\d)\.(\d{3})", r"¥\1,\2", html)
    # caminhos: casa/listas/ -> casa/<lang>/weekly-lists/ (mesmo nível)
    html = html.replace('href="../../icons/', 'href="../../../icons/')
    html = html.replace('src="../capas/', 'src="../../capas/')
    html = html.replace('href="../../diretorio/banhos.html#',
                        f'href="../../../diretorio/{lang}/banhos.html#')
    # rodapé nativo
    if lang == "en":
        foot = ('<div class="agxfoot"><a href="../">Home</a><a href="../#salas">Rooms</a>'
                '<a href="../../../diretorio/en/michi-no-eki.html">Stations</a>'
                '<a href="../../../diretorio/en/banhos.html">Baths</a>'
                '<a href="../placar/">Scoreboard</a>'
                '<a href="../../../dados/amostra-50.jsonl">Free sample</a>'
                '<a href="../../../empresa/">For companies</a>'
                '<a href="../../../empresa/terms.html">Terms</a>'
                '<a href="../../../empresa/privacy.html">Privacy</a>'
                '<a href="../../../empresa/legal.html">Legal</a></div>')
    else:
        foot = ('<div class="agxfoot"><a href="../">ホーム</a><a href="../#salas">部屋</a>'
                '<a href="../../../diretorio/ja/michi-no-eki.html">道の駅</a>'
                '<a href="../../../diretorio/ja/banhos.html">お風呂</a>'
                '<a href="../placar/">スコア</a>'
                '<a href="../../../dados/amostra-50.jsonl">無料サンプル</a>'
                '<a href="../../../empresa/ja/">企業向け</a>'
                '<a href="../../../empresa/ja/terms.html">規約</a>'
                '<a href="../../../empresa/ja/privacy.html">プライバシー</a>'
                '<a href="../../../empresa/ja/legal.html">法務</a></div>')
    html, n = re.subn(r'<div class="agxfoot">.*?</div>', foot, html, count=1, flags=re.S)
    # pagina PT nova nao tem rodape no corpo (15/12): n pode ser 0
    html = html.replace("</head>",
                        '<meta name="agx-build" content="2026-12-15-listas">\n</head>', 1)
    destino = os.path.join(RAIZ, "casa", lang, "weekly-lists", "index.html")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino, "w", encoding="utf-8").write(html)
    return destino

def hash_fonte():
    return {"listas": hashlib.sha256(open(FONTE, "rb").read()).hexdigest()}

if __name__ == "__main__":
    if "--check" in sys.argv:
        estado = json.load(open(ESTADO, encoding="utf-8"))
        if estado.get("listas") != hash_fonte()["listas"]:
            print("VERSÃO VELHA: listas — rode casa/listas_linguas.py e revise JP/EN")
            sys.exit(1)
        print("listas JP/EN em dia com a fonte PT")
    else:
        for lang in ("ja", "en"):  # japonês primeiro
            print("gerado", gerar(lang))
        json.dump(hash_fonte(), open(ESTADO, "w", encoding="utf-8"), indent=1)
        print("estado gravado", ESTADO)
