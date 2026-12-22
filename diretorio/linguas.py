# -*- coding: utf-8 -*-
"""diretorio/linguas.py — moldura nativa EN/JP do diretório.

Decisão do Fabricio (2026-12-12): escrever nativamente, nunca
traduzir palavra por palavra. O DADO é um só — ficha, fonte,
data e veredito nascem dos mesmos montadores nas três línguas;
só a moldura escrita ao redor é nativa em cada língua. Este
módulo guarda essa moldura: frases escritas em inglês e em
japonês (rascunho dos olhos gratuitos da frota, revisão de tom
e verdade do Jarbas) aplicadas sobre a página PT gerada, sem
tocar em número, citação japonesa nem veredito. Dentro do
bloco DATA, a nota detalhada e a especialidade nascem em
português e saem traduzidas de diretorio/notas-traducoes.json
(robô diretorio/traduzir_notas.py; 2026-12-16, cobrança do
Fabricio: língua pela metade não vale). Nota sem tradução
guardada fica em português SEM rótulo de desculpa e a suíte
diretorio/teste_estacoes_vigia.py reprova — a montagem não
publica até o robô traduzir.

Selos: EN CAN / CAN’T / NOT STATED · JP できる / できない /
記載なし — o NÃO DIZ preservado sem inventar veredito.

VIGIA: se a moldura PT mudar (montagem.py, banhos/montagem.py,
banhos/secao_cafes.py) sem esta moldura ser revisada, a suíte
diretorio/teste_linguas.py fica vermelha — versão EN/JP marcada
velha, nunca tradução automática por cima. Depois de revisar,
registrar o novo hash: python3 -m diretorio.linguas --registrar
"""
import hashlib
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ESTADO = Path(__file__).resolve().parent / "linguas-estado.json"
FONTES_MOLDURA = ["montagem.py", "banhos/montagem.py",
                  "banhos/secao_cafes.py"]

# (PT, EN nativo, JP nativo) — aplicado do mais longo pro mais
# curto, pra "NÃO PODE" nunca virar pedaço de "PODE".
FRASES = [
    # ---- selos e vereditos ----
    ("PODE, COM CONDIÇÃO", "CAN, WITH A CONDITION", "条件つきでできる"),
    ("COM CONDIÇÃO", "WITH CONDITION", "条件つき"),
    ("NÃO PODE", "CAN’T", "できない"),
    ("NÃO DIZ", "NOT STATED", "記載なし"),
    ("NÃO TEM", "DOESN’T HAVE ONE", "なし"),
    ("PODE", "CAN", "できる"),
    ("TEM", "HAS ONE", "あり"),
    ("SEGUNDO A FONTE", "PER THE NAMED SOURCE", "出典によると"),
    ("OFICIAL", "OFFICIAL", "公式"),
    ('<div class="legenda-evidencia" style="margin:14px 0;padding:12px 14px;border:1px solid rgba(127,127,127,.35);border-radius:12px;font-size:14px;line-height:1.55"><b>Como ler os selos:</b> <b>OFICIAL</b> — informação na página oficial do estabelecimento ou órgão. <b>SEGUNDO A FONTE</b> — fonte pública nomeada, não a página oficial principal. <b>AGREGADOR</b> — portal que lista muitas casas (turismo, guia, associação de área); não é a página da casa. <b>NÃO DIZ</b> — a fonte foi lida, mas não informa o campo; não é “não pode”. <b>NÃO LIDO</b> — ficha ainda não analisada. <b>FONTE INACESSÍVEL</b> — o robô não conseguiu consultar a fonte. <b>DIVERGÊNCIA</b> — fontes ou registros conflitantes. Revisão recomendada após 90 dias da leitura.</div>',
     '<div class="legenda-evidencia" style="margin:14px 0;padding:12px 14px;border:1px solid rgba(127,127,127,.35);border-radius:12px;font-size:14px;line-height:1.55"><b>How to read the seals:</b> <b>OFFICIAL</b> — information on the establishment\'s or agency\'s official page. <b>ACCORDING TO THE SOURCE</b> — a named public source, not the main official page. <b>AGGREGATOR</b> — a portal listing many houses (tourism, guide, area association); not the house’s own page. <b>NOT STATED</b> — the source was read but doesn\'t state the field; it is not “not allowed”. <b>NOT READ YET</b> — record not analyzed yet. <b>SOURCE UNREACHABLE</b> — the robot couldn\'t consult the source. <b>DIVERGENCE</b> — conflicting sources or records. Review recommended 90 days after the reading.</div>',
     '<div class="legenda-evidencia" style="margin:14px 0;padding:12px 14px;border:1px solid rgba(127,127,127,.35);border-radius:12px;font-size:14px;line-height:1.55"><b>印の読み方：</b><b>公式</b>——施設や機関の公式ページにある情報。<b>情報源によると</b>——名前のある公開情報源で、公式ページ本体ではありません。<b>集約サイト</b>——多くの施設を載せるポータル（観光・ガイド・地域協会）。施設自身のページではありません。<b>記載なし</b>——情報源は読んだが、その項目は書かれていない。「できない」ではありません。<b>未読</b>——まだ分析していない記録。<b>情報源に到達不可</b>——ロボットが情報源を確認できなかった。<b>食い違い</b>——情報源や記録が衝突している。読了から90日後の見直しを推奨。</div>'),
    ('<div class="legenda-evidencia" style="margin:14px 0;padding:12px 14px;border:1px solid rgba(127,127,127,.35);border-radius:12px;font-size:14px;line-height:1.55"><b>Como ler os selos:</b> <b>OFICIAL</b> — informação na página oficial do estabelecimento ou órgão. <b>SEGUNDO A FONTE</b> — fonte pública nomeada, não a página oficial principal. <b>NÃO DIZ</b> — a fonte foi lida, mas não informa o campo; não é “não pode”. <b>NÃO LIDO</b> — ficha ainda não analisada. <b>FONTE INACESSÍVEL</b> — o robô não conseguiu consultar a fonte. <b>DIVERGÊNCIA</b> — fontes ou registros conflitantes. Revisão recomendada após 90 dias da leitura.</div>',
     '<div class="legenda-evidencia" style="margin:14px 0;padding:12px 14px;border:1px solid rgba(127,127,127,.35);border-radius:12px;font-size:14px;line-height:1.55"><b>How to read the seals:</b> <b>OFFICIAL</b> — information on the establishment\'s or agency\'s official page. <b>ACCORDING TO THE SOURCE</b> — a named public source, not the main official page. <b>NOT STATED</b> — the source was read but doesn\'t state the field; it is not “not allowed”. <b>NOT READ YET</b> — record not analyzed yet. <b>SOURCE UNREACHABLE</b> — the robot couldn\'t consult the source. <b>DIVERGENCE</b> — conflicting sources or records. Review recommended 90 days after the reading.</div>',
     '<div class="legenda-evidencia" style="margin:14px 0;padding:12px 14px;border:1px solid rgba(127,127,127,.35);border-radius:12px;font-size:14px;line-height:1.55"><b>印の読み方：</b><b>公式</b>——施設や機関の公式ページにある情報。<b>情報源によると</b>——名前のある公開情報源で、公式ページ本体ではありません。<b>記載なし</b>——情報源は読んだが、その項目は書かれていない。「できない」ではありません。<b>未読</b>——まだ分析していない記録。<b>情報源に到達不可</b>——ロボットが情報源を確認できなかった。<b>食い違い</b>——情報源や記録が衝突している。読了から90日後の見直しを推奨。</div>'),
    # ---- navegação e rodapé ----
    ("Navegação Againdex", "Againdex navigation", "Againdexナビゲーション"),
    ("Para empresas", "For business", "企業向け"),
    ("Empresas ↗", "Business ↗", "企業 ↗"),
    ("Amostra grátis", "Free sample", "無料サンプル"),
    ("Privacidade", "Privacy", "プライバシー"),
    ("Termos", "Terms", "利用規約"),
    ("Legal", "Legal", "特定商取引法"),
    ("Estações", "Stations", "道の駅"),
    ("Banhos", "Baths", "お風呂"),
    ("Placar", "Scoreboard", "スコア"),
    ("Salas", "Rooms", "部屋"),
    ("Casa", "House", "ホーム"),
    # ---- estações: capa ----
    ("AGAINDEX — Michi-no-eki: as 1.234 estações de estrada do Japão",
     "AGAINDEX — Michi-no-eki: Japan’s 1,234 roadside stations",
     "AGAINDEX — 道の駅：全国1,234駅の名鑑"),
    ("O painel das estações de estrada do Japão: onde fica, site oficial, pode dormir no carro? — cada ficha responde com fonte e data, no modelo PODE / NÃO PODE / NÃO DIZ.",
     "Every michi-no-eki roadside station in Japan, on one board: where it is, the official site, and whether you can sleep in your car. Every card answers with its source and the date it was checked — CAN / CAN’T / NOT STATED.",
     "全国の道の駅1,234駅を一つの名鑑に。場所、公式サイト、車中泊できるかどうか。各カードは確認した出典と日付とともに答えます — できる / できない / 記載なし。"),
    ("hoje · <b>1.234 fichas</b> · <b>",
     "today · <b>1,234 cards</b> · <b>",
     "現在 · <b>1,234件のカード</b> · <b>"),
    (" com site oficial</b> · <b>",
     " with an official site</b> · <b>",
     "件に公式サイトあり</b> · <b>"),
    (" lidas a fundo pelo Karutaro</b> · registro oficial do ministério (set/2026) · camada verificada crescendo estação a estação",
     " read in depth by Karutaro</b> · official ministry registry (Sep 2026) · the verified layer grows station by station",
     "駅をKarutaroが深く確認済み</b> · 国土交通省の公式登録（2026年9月）· 検証済みの層は駅ごとに増えています"),
    ("Preço da vida: <a href=\"../cesta/\">QUANTO TÁ? — a cesta (arroz, gasolina, diesel, lampião) e quanto o povo diz que pagou →</a>",
     "The price of living: <a href=\"../cesta/\">HOW MUCH NOW? — the basket (rice, gasoline, diesel, lamp oil) and what people say they paid (in Portuguese) →</a>",
     "暮らしの価格：<a href=\"../cesta/\">今いくら？ — 買い物かご（米・ガソリン・軽油・灯油）と、みんなが払ったという価格（ポルトガル語）→</a>"),
    ("Buscar estação, cidade ou província… (ex.: Nagano, めぬま)",
     "Search a station, town or prefecture… (e.g. Nagano, めぬま)",
     "駅名・市町村・都道府県で検索…（例：長野、めぬま）"),
    ("Províncias", "Prefectures", "都道府県"),
    ("Camada base: lista oficial do MLIT (Ministério da Terra, Infraestrutura, Transporte e Turismo), registro de 4/9/2026 — as 1.234 estações, com município, data de registro e site oficial de cada uma. As respostas de regra nacional (estacionamento e banheiro 24h, cochilo) valem para todas; banho, especialidade e cenário entram ficha a ficha, com a leitura da página oficial — onde não foi lido, a ficha diz NÃO DIZ. Página atualizada a partir das leituras, estação a estação.",
     "Base layer: the MLIT’s official list (Ministry of Land, Infrastructure, Transport and Tourism), registered 2026-09-04 — all 1,234 stations, each with its municipality, registration date and official site. The national-rule answers (24-hour parking and toilets, napping) hold everywhere; baths, local specialties and scenery are read card by card from each official page — where nothing was read, the card says NOT STATED. If the official page doesn’t say, we don’t guess.",
     "土台は国土交通省の公式一覧（2026年9月4日登録）— 全1,234駅、市町村・登録日・公式サイトつき。全国共通のルール（駐車場とトイレは24時間、仮眠）はどこでも同じ。お風呂・特産品・景色は各駅の公式ページを読んでカードごとに。読めていないところは「記載なし」。公式サイトに書かれていないことは、推測しません。"),
    ("← todas as províncias", "← all prefectures", "← 都道府県一覧へ"),
    ("Pinos no <b>município</b> (posição aproximada da cidade/vila) — o ponto exato de cada estação está no link de mapa dentro da ficha.<br><b>Legenda:</b> pino preto = estações do município já lidas a fundo · cinza escuro = parte lida · cinza claro = na fila de leitura · <span style=\"color:#0b57d0\"><b>anel azul</b></span> = tem banho · número = estações no município.",
     "Pins sit on the <b>municipality</b> (roughly the town or village) — each station’s exact spot is in the map link inside its card.<br><b>Legend:</b> black pin = the municipality’s stations read in depth · dark grey = partly read · light grey = still in the reading queue · <span style=\"color:#0b57d0\"><b>blue ring</b></span> = has a bath · number = stations in the municipality.",
     "ピンは<b>市町村</b>の位置（おおよそ）です。各駅の正確な場所はカード内の地図リンクで。<br><b>凡例：</b>黒＝深く確認済み · 濃いグレー＝一部確認済み · 薄いグレー＝確認待ち · <span style=\"color:#0b57d0\"><b>青い輪</b></span>＝お風呂あり · 数字＝市町村内の駅数。"),
    ("◎ Perto de mim: mostrar distâncias e ordenar",
     "◎ Near me: show distances and sort",
     "◎ 近くを表示：距離で並べ替え"),
    ("← província", "← prefecture", "← 県の一覧へ"),
    # ---- estações: JS ----
    (" estações</span>", " stations</span>", " 駅</span>"),
    (" lidas a fundo", " read in depth", "駅を深く確認済み"),
    (" com banho", " with a bath", "駅にお風呂あり"),
    ("Nada encontrado com esse nome.", "Nothing by that name.",
     "その名前では見つかりませんでした。"),
    (" estações (", " stations (", "駅（全国の"),
    ("% do Japão) · <b>", "% of Japan) · <b>", "%）· <b>"),
    (" lidas a fundo</b>", " read in depth</b>", "駅を深く確認済み</b>"),
    (" com banho confirmado", " with a confirmed bath", "駅にお風呂を確認"),
    (". A mais antiga é <b>", ". The oldest is <b>", "。最古は<b>"),
    ("</b> (", "</b> (", "</b>（"),
    ("); a mais nova, <b>", "); the newest, <b>", "）、最新は<b>"),
    ("+').'", "+').'", "+'）。'"),
    (" são da leva fundadora de 1993.",
     " date from the founding batch of 1993.",
     "駅は1993年の最初の登録組です。"),
    ("BANHO", "BATH", "お風呂"),
    ("LIDA", "READ", "確認済み"),
    (" · desde ", " · since ", " · 登録 "),
    ("Estacionamento", "Parking", "駐車場"),
    ("Restaurante", "Restaurant", "レストラン"),
    ("Área de piquenique", "Picnic area", "ピクニックエリア"),
    ("Banheiro", "Toilets", "トイレ"),
    ("Loja", "Shop", "売店"),
    ("ver a foto — ", "see the photo — ", "写真を見る — "),
    ("VISTO EM FOTO — NÃO É VEREDITO",
     "SEEN IN A PHOTO — NOT A VERDICT",
     "写真で確認 — 判定ではありません"),
    ("O robô de visão viu isto em fotos das páginas oficiais desta estação: a foto <b>mostra</b>, não sentencia — o que vale é a leitura oficial nos critérios acima. Toque num pictograma para ver a foto.",
     "The vision robot saw this in photos on this station’s official pages: a photo <b>shows</b>, it doesn’t rule — the official reading above is what counts. Tap a pictogram to see the photo.",
     "視覚ロボットがこの駅の公式ページの写真で見たものです。写真は<b>見せる</b>だけで、判定はしません。効くのは上の公式確認です。ピクトグラムをタップすると写真が見られます。"),
    (" · leitura: ", " · reading: ", " · 読み："),
    ("LEITURA COMPLETA", "FULL READING", "深く確認済み"),
    ("LEITURA LEVE — 1ª PASSADA", "LIGHT READING — FIRST PASS", "軽い確認 — 1回目"),
    ("LEITURA PENDENTE", "READING PENDING", "確認待ち"),
    ("a leitura desta estação foi estacionada (",
     "this station’s reading was parked (",
     "この駅の確認は保留中です（"),
    (") e está na fila de refazer — o que ainda não foi lido não vira veredito.",
     ") and is queued for a redo — what hasn’t been read doesn’t become a verdict.",
     "）。やり直しの列に入っています — 読めていないことは判定になりません。"),
    ("Onde fica?", "Where is it?", "場所は？"),
    (" — o registro oficial traz o município; o ponto exato está no mapa. ",
     " — the official registry gives the municipality; the exact spot is on the map. ",
     " — 公式登録にあるのは市町村まで。正確な場所は地図で。"),
    ("Abrir no Google Maps →", "Open in Google Maps →", "Googleマップで開く →"),
    ("Site oficial", "Official site", "公式サイト"),
    ("segundo endereço oficial", "second official address", "公式サイト（2つ目）"),
    ("Não consta no registro oficial do ministério.",
     "Not listed in the ministry’s official registry.",
     "国土交通省の公式登録には載っていません。"),
    ("Estacionamento e banheiro de madrugada?",
     "Parking and toilets overnight?", "夜中の駐車場とトイレは？"),
    (" — por regra do registro, estacionamento e banheiro são 24h e gratuitos em toda michi-no-eki.",
     " — by the registry’s rule, parking and toilets are open 24 hours and free at every michi-no-eki.",
     " — 登録のルール上、駐車場とトイレは全ての道の駅で24時間無料です。"),
    ("Cochilo no carro?", "A nap in the car?", "車での仮眠は？"),
    (" — o ministério aceita a soneca (仮眠) de quem está dirigindo.",
     " — the ministry accepts a driver’s nap (仮眠).",
     " — 運転者の仮眠は認められています。"),
    ("<b>REGRA OFICIAL:</b> a estação não é hospedagem. <b>PRÁTICA REAL:</b> dorme-se de carro em michi-no-eki no Japão inteiro, com discrição.",
     "<b>OFFICIAL RULE:</b> the station is not lodging. <b>REAL PRACTICE:</b> people sleep in their cars at michi-no-eki all over Japan, discreetly.",
     "<b>公式ルール：</b>道の駅は宿泊施設ではありません。<b>実際のところ：</b>全国の道の駅で、目立たないように車中泊する人はいます。"),
    (" <b>ESTA ESTAÇÃO:</b> o FAQ oficial dela pede que não se use o local para hospedagem — aqui vale o NÃO dela.",
     " <b>THIS STATION:</b> its official FAQ asks visitors not to use it for lodging — its no is the one that counts here.",
     " <b>この駅：</b>公式FAQで宿泊目的の利用を控えるよう案内しています — ここではその「できない」が効きます。"),
    (" <b>ESTA ESTAÇÃO:</b> a página oficial publica permissão/espaço para pernoite (área de 車中泊 ou RVパーク) — aqui o PODE é dela, nas regras dela.",
     " <b>THIS STATION:</b> the official page publishes permission or space for staying overnight (a 車中泊 area or RVパーク) — here the yes is theirs, on their terms.",
     " <b>この駅：</b>公式ページに車中泊エリアやRVパークの案内があります — ここではその「できる」が、駅のルールで効きます。"),
    (" A página oficial desta foi lida, mas não resolve a pernoite — <b>NÃO DIZ</b>.",
     " This station’s official page was read, but it doesn’t settle overnight stays — <b>NOT STATED</b>.",
     " この駅の公式ページは読みましたが、車中泊については書かれていません — <b>記載なし</b>。"),
    (" A página oficial desta foi lida e não publica proibição.",
     " This station’s official page was read and publishes no ban.",
     " この駅の公式ページを読みましたが、禁止の案内はありませんでした。"),
    (" Se a estação publicar proibição (車中泊禁止), vale o não dela — a desta ainda não foi lida.",
     " If the station publishes a ban (車中泊禁止), its no counts — this one hasn’t been read yet.",
     " 駅が車中泊禁止を案内していれば、その「できない」が効きます — この駅はまだ読めていません。"),
    ("Dormir a noite toda no carro?", "Sleeping in the car all night?",
     "一晩中、車で寝るのは？"),
    ("Tem banho?", "Is there a bath?", "お風呂はありますか？"),
    ("<b>LEITURA PENDENTE</b> — a leitura desta estação ainda não completou (estacionada: ",
     "<b>READING PENDING</b> — this station’s reading hasn’t finished (parked: ",
     "<b>確認待ち</b> — この駅の確認はまだ終わっていません（保留："),
    ("); nenhum veredito foi inventado.",
     "); no verdict was invented.",
     "）。判定は作っていません。"),
    (" — tem ", " — it has ", " — あります："),
    ("onsen de excursão (day-use)", "a day-use onsen", "日帰り温泉"),
    ("||'banho'", "||'a bath'", "||'お風呂'"),
    ("<b>NÃO TEM</b> — a página oficial enumera as instalações e não há banho.",
     "<b>NO BATH</b> — the official page lists the facilities and there is no bath.",
     "<b>お風呂なし</b> — 公式ページの施設一覧にお風呂はありません。"),
    ("<b>NÃO DIZ</b> — a página oficial foi lida, mas não resolve o banho.",
     "<b>NOT STATED</b> — the official page was read, but it doesn’t settle the bath.",
     "<b>記載なし</b> — 公式ページは読みましたが、お風呂については書かれていません。"),
    ("<b>NÃO DIZ</b> — o registro oficial não informa. Está na fila de leitura do Karutaro.",
     "<b>NOT STATED</b> — the official registry doesn’t say. It’s in Karutaro’s reading queue.",
     "<b>記載なし</b> — 公式登録に情報がありません。Karutaroの確認待ちの列に入っています。"),
    ("Especialidade local?", "Local specialty?",
     "地元の特産品は？"),
    ("<b>NÃO DIZ</b> — a leitura atual desta estação (banho · pernoite · pet · fechamento) não cobre a especialidade.",
     "<b>NOT STATED</b> — this station’s current reading (bath · overnight · pets · closure) doesn’t cover specialties.",
     "<b>記載なし</b> — 現在の確認（お風呂・車中泊・ペット・休業）では特産品を扱っていません。"),
    ("<b>NÃO DIZ</b> — lida a página oficial, nenhuma especialidade é destacada nela.",
     "<b>NOT STATED</b> — the official page was read; no specialty is highlighted on it.",
     "<b>記載なし</b> — 公式ページを読みましたが、特産品の案内はありませんでした。"),
    ("<b>NÃO DIZ</b> — idem: o registro não diz, e a gente não inventa.",
     "<b>NOT STATED</b> — same here: the registry doesn’t say, and we don’t invent.",
     "<b>記載なし</b> — 同じく、登録に書かれていないことは作りません。"),
    ("Cenário?", "Scenery?", "景色は？"),
    (" — afirmado na página oficial.", " — as stated on the official page.",
     " — 公式ページの案内どおり。"),
    ("Horários?", "Hours?", "営業時間は？"),
    ("Cachorro pode? Tem dog run?", "Dogs allowed? Is there a dog run?",
     "犬は大丈夫？ドッグランは？"),
    (" — a página oficial confirma cachorro/dog run nesta estação.",
     " — the official page confirms dogs / a dog run at this station.",
     " — 公式ページで犬・ドッグランが確認できます。"),
    (" — a página oficial não permite cachorro (ou não há dog run) nesta estação.",
     " — the official page doesn’t allow dogs (or there is no dog run) at this station.",
     " — 公式ページでは犬は不可（またはドッグランなし）とされています。"),
    ("<b>NÃO DIZ</b> — a página oficial foi lida, mas não resolve o pet.",
     "<b>NOT STATED</b> — the official page was read, but it doesn’t settle pets.",
     "<b>記載なし</b> — 公式ページは読みましたが、ペットについては書かれていません。"),
    ("Fechada ou em reforma?", "Closed or under renovation?",
     "休業・改装中ですか？"),
    ("<b>SIM</b> — a página oficial indica fechamento ou reforma nesta estação.",
     "<b>YES</b> — the official page indicates closure or renovation at this station.",
     "<b>はい</b> — 公式ページに休業または改装の案内があります。"),
    ("<b>NÃO</b> — a página oficial a mostra em funcionamento (horário publicado).",
     "<b>NO</b> — the official page shows it operating (hours published).",
     "<b>いいえ</b> — 公式ページでは営業中と案内されています（営業時間の掲載あり）。"),
    ("<b>NÃO DIZ</b> — a página oficial foi lida, mas não resolve o funcionamento.",
     "<b>NOT STATED</b> — the official page was read, but it doesn’t settle whether it’s operating.",
     "<b>記載なし</b> — 公式ページは読みましたが、営業状況は書かれていません。"),
    ("Desde quando?", "Since when?", "いつから？"),
    ("Registrada na ", "Registered in batch ", "登録は第"),
    ("ª leva, ", ", ", "組、"),
    (" — ", " — ", " — "),
    (" anos de estrada.", " years on the road.", "年目です。"),
    ("banho — ", "bath — ", "お風呂 — "),
    (" “tem”", " “has one”", "「ある」"),
    (" “não tem”", " “none”", "「ない」"),
    ("cachorro — ", "dogs — ", "犬 — "),
    (" “pode”", " “allowed”", "「できる」"),
    (" “não pode”", " “not allowed”", "「できない」"),
    ("dormiu no carro — ", "slept in the car — ", "車中泊 — "),
    (" “dormi”", " “I slept”", "「寝た」"),
    (" “não dá”", " “no good”", "「だめ」"),
    (" · mais recente: ", " · most recent: ", " · 最新："),
    ("O POVO DIZ (sem selo)", "WHAT PEOPLE SAY (no seal)",
     "みんなの声（印なし）"),
    (" relato", " report", "件の報告"),
    (" relatos", " reports", "件の報告"),
    (" — relato de quem parou lá; quem confirma é a leitura oficial.",
     " — from people who stopped there; the official reading is what confirms.",
     " — 立ち寄った人の報告です。確認するのは公式の読みです。"),
    ("CURIOSO", "WORTH KNOWING", "ちょっとした話"),
    ("KARUTARO, O CAÇADOR", "KARUTARO, THE HUNTER", "狩人カラタロ"),
    ("Esta estação está na minha pilha das difíceis: tentei ler e não completei (",
     "This station is in my hard pile: I tried to read it and didn’t finish (",
     "この駅は難しい山に入っています。読もうとして、終わりませんでした（"),
    (", tentativa ", ", attempt ", "、試行"),
    ("). Ela entra na passada de refazer — enquanto isso, a ficha fica PENDENTE, sem veredito inventado.",
     "). It goes into the redo pass — meanwhile the card stays PENDING, with no invented verdict.",
     "回目）。やり直しの列に入ります — それまでカードは「確認待ち」で、判定は作りません。"),
    ("Ficha lida na página oficial em ",
     "Card read on the official page on ",
     "公式ページで確認した日："),
    (": banho, pernoite, pet e fechamento conferidos",
     ": bath, overnight, pets and closure checked",
     "：お風呂・車中泊・ペット・休業を確認"),
    (": banho, especialidade e cenário conferidos",
     ": bath, specialty and scenery checked",
     "：お風呂・特産品・景色を確認"),
    (" na fonte, com as citações guardadas. O que a página não diz, continua NÃO DIZ.",
     " at the source, quotes kept. What the page doesn’t say stays NOT STATED.",
     "。引用は保存済み。ページに書かれていないことは「記載なし」のままです。"),
    (" <b>LEITURA LEVE:</b> primeira passada, só o site oficial e o portal — o que falta entra na leitura funda.",
     " <b>LIGHT READING:</b> first pass, official site and portal only — the rest comes with the deep reading.",
     " <b>軽い確認：</b>1回目は公式サイトとポータルだけ。残りは深い確認で。"),
    ("Ficha base, lida do registro oficial do ministério. Banho, especialidade e cenário desta estação eu ainda não li — estão na minha fila, na ordem em que o pessoal pede.",
     "Base card, from the ministry’s official registry. I haven’t read this station’s bath, specialty or scenery yet — they’re in my queue, in the order people ask.",
     "土台のカードは国土交通省の公式登録から。この駅のお風呂・特産品・景色はまだ読めていません — みんなの希望順に、列に入っています。"),
    ("VOCÊ PAROU AQUI?", "DID YOU STOP HERE?", "ここに立ち寄りましたか？"),
    ("Você já marcou esta estação neste aparelho. Obrigado!",
     "You already marked this station on this device. Thank you!",
     "この端末ではすでに記録済みです。ありがとうございます！"),
    ("Marque o que você viu nesta estação — entra como “o povo diz”, <b>sem selo</b>: quem confirma é a leitura oficial. Sem nome, sem cadastro, sem texto.",
     "Mark what you saw at this station — it goes in as “what people say”, <b>with no seal</b>: the official reading is what confirms. No name, no sign-up, no text.",
     "この駅で見たことを記録してください。「みんなの声」として、<b>印なし</b>で入ります。確認するのは公式の読みです。名前も登録も文章も不要です。"),
    ("Banho: ", "Bath: ", "お風呂："),
    (">Tem</button>", ">Has one</button>", ">ある</button>"),
    (">Não tem</button>", ">None</button>", ">ない</button>"),
    ("Cachorro: ", "Dogs: ", "犬："),
    (">Pode</button>", ">Allowed</button>", ">できる</button>"),
    (">Não pode</button>", ">Not allowed</button>", ">できない</button>"),
    ("Dormir no carro: ", "Sleeping in the car: ", "車中泊："),
    (">Dormi</button>", ">I slept</button>", ">寝た</button>"),
    (">Não dá</button>", ">No good</button>", ">だめ</button>"),
    ("Quando foi? ", "When was it? ", "いつですか？"),
    (">Marcar</button>", ">Mark it</button>", ">記録する</button>"),
    ("Fonte: lista oficial de michi-no-eki do Ministério da Terra, Infraestrutura, Transporte e Turismo (MLIT), registro de 4 de setembro de 2026 — 1.234 estações. Conferida em ",
     "Source: the MLIT’s official michi-no-eki list, registered 2026-09-04 — 1,234 stations. Checked on ",
     "出典：国土交通省の道の駅公式一覧（2026年9月4日登録）— 全1,234駅。確認日："),
    (". Respostas marcadas como regra nacional valem para todas as estações; o resto, só com a leitura da página oficial de cada uma.",
     ". Answers marked as national rule hold for every station; the rest only with each station’s official page read.",
     "。全国共通のルールと記した答えは全駅に当てはまります。その他は、各駅の公式ページを読んだ場合だけです。"),
    (" Leitura desta estação: ", " This station’s reading: ",
     " この駅の確認："),
    ("Você está aqui", "You are here", "現在地"),
    ("Este aparelho não compartilha localização.",
     "This device doesn’t share location.",
     "この端末は位置情報を共有しません。"),
    ("Não consegui sua localização — confira a permissão do navegador.",
     "Couldn’t get your location — check the browser permission.",
     "位置情報を取得できませんでした。ブラウザの許可を確認してください。"),
    ("Escolha pelo menos um: banho, cachorro ou dormir no carro.",
     "Pick at least one: bath, dogs or sleeping in the car.",
     "少なくとも一つ選んでください：お風呂、犬、車中泊。"),
    ("Anotando…", "Saving…", "記録中…"),
    ("Obrigado — seu relato entra como “o povo diz”, sem selo.",
     "Thank you — your report goes in as “what people say”, with no seal.",
     "ありがとうございます。報告は「みんなの声」として、印なしで入ります。"),
    ("Não consegui anotar agora. Tente de novo em instantes.",
     "Couldn’t save it now. Try again in a moment.",
     "今は記録できませんでした。少し待って、もう一度どうぞ。"),
    # meses (JS)
    ("'janeiro'", "'January'", "'1月'"),
    ("'fevereiro'", "'February'", "'2月'"),
    ("'março'", "'March'", "'3月'"),
    ("'abril'", "'April'", "'4月'"),
    ("'maio'", "'May'", "'5月'"),
    ("'junho'", "'June'", "'6月'"),
    ("'julho'", "'July'", "'7月'"),
    ("'agosto'", "'August'", "'8月'"),
    ("'setembro'", "'September'", "'9月'"),
    ("'outubro'", "'October'", "'10月'"),
    ("'novembro'", "'November'", "'11月'"),
    ("'dezembro'", "'December'", "'12月'"),
    ("+' de '+" , "+' '+" , "+'年'+" ),
    (" + ' de ' + ", " + ' ' + ", " + '年' + "),
    ("Tóquio", "Tokyo", "東京都"),
    # ---- banhos: capa e ferramentas ----
    ("AGAINDEX — Banhos: onsen de uso diurno",
     "AGAINDEX — Baths: day-use onsen",
     "AGAINDEX — お風呂：日帰り温泉"),
    ("Banhos — onsen de uso diurno", "Baths — day-use onsen",
     "お風呂 — 日帰り温泉"),
    ("O painel dos onsen de excursão （日帰り温泉） de ",
     "Day-use onsen （日帰り温泉） in ",
     "日帰り温泉の名鑑："),
    (": recebe sem pernoite? quanto custa? tatuagem pode? tem banho privativo? — cada ficha responde com fonte e data, no modelo PODE / NÃO PODE / NÃO DIZ.",
     ": can you bathe without staying overnight? What does it cost? Are tattoos allowed? Is there a private bath? Every card answers with source and date — CAN / CAN’T / NOT STATED.",
     "。宿泊なしで入れるか、料金、タトゥーの対応、貸切風呂の有無。各カードは出典と日付で答えます — できる / できない / 記載なし。"),
    ("hoje · <b>", "today · <b>", "現在 · <b>"),
    (" ficha(s) lida(s)</b> · <b>de ",
     " card(s) read</b> · <b>of ",
     "件のカードを確認済み</b> · <b>全"),
    (" casas na fila</b> · ",
     " houses in the queue</b> · ",
     "件中</b> · "),
    (" · camada verificada crescendo casa a casa",
     " · the verified layer grows house by house",
     " · 検証済みの層は一軒ごとに増えています"),
    ("Estações de estrada: <a href=\"michi-no-eki.html\">Michi-no-eki — o diretório das 1.234 estações →</a>",
     "Roadside stations: <a href=\"michi-no-eki.html\">Michi-no-eki — the directory of all 1,234 stations →</a>",
     "道の駅：<a href=\"michi-no-eki.html\">道の駅 — 全1,234駅の名鑑 →</a>"),
    ("Buscar por nome, cidade ou província… (ex.: Nagano, Ueda, kaede, 別所）",
     "Search by name, town or prefecture… (e.g. Nagano, Ueda, kaede, 別所）",
     "名前・市町村・県で検索…（例：長野、上田、kaede、別所）"),
    ("Buscar casa ou município", "Search a house or municipality",
     "温泉名や市町村で検索"),
    ("Filtros", "Filters", "絞り込み"),
    (">Todas</button>", ">All</button>", ">すべて</button>"),
    (">Day-use PODE</button>", ">Day use: CAN</button>", ">日帰りできる</button>"),
    ('<span class="selo-rot">Day-use</span>', '<span class="selo-rot">Day use</span>', '<span class="selo-rot">日帰り</span>'),
    (">Tatuagem pode</button>", ">Tattoos allowed</button>", ">タトゥー可</button>"),
    (">Tem privativo</button>", ">Has a private bath</button>", ">貸切あり</button>"),
    (">Preço conhecido</button>", ">Price known</button>", ">料金が分かる</button>"),
    (" ficha(s) no filtro — limpe a busca ou volte ",
     " card(s) match — clear the search or go back ",
     "件が一致 — 検索を消すか、"),
    ("a \"Todas\" pra ver o diretório inteiro.",
     "to “All” to see the whole directory.",
     "「すべて」に戻ると名鑑全体が見られます。"),
    # ---- banhos: índice, seções, fila ----
    (" ficha(s) lida(s)</span>", " card(s) read</span>", "件のカード</span>"),
    (" com day-use PODE", " with day use: CAN", "件が日帰りできる"),
    (" na fila", " in the queue", "件が確認待ち"),
    (" sem leitura", " unread", "件が未確認"),
    ("Cafés com chuveiro", "Cafés with showers", "シャワーのあるネットカフェ"),
    (" loja(s) lida(s)</span>", " shop(s) read</span>", "店舗を確認済み</span>"),
    ("categoria própria, por província",
     "its own category, by prefecture",
     "独立したカテゴリ、県ごと"),
    (" lida(s) · ", " read · ", "件確認済み · "),
    (" na fila de leitura", " in the reading queue", "件が確認待ち"),
    ("↑ províncias", "↑ prefectures", "↑ 県の一覧へ"),
    ("<b>Na fila de leitura</b> — nome e site oficial da lista pública; nenhum veredito ainda:",
     "<b>In the reading queue</b> — name and official site from the public list; no verdict yet:",
     "<b>確認待ち</b> — 公開リストの名前と公式サイトだけ。判定はまだありません："),
    ("<b>O robô não conseguiu ler o site</b> — nosso robô tentou e o site não deixou (ou não respondeu); nenhum veredito — para maiores informações, acesse o site oficial:",
     "<b>The robot couldn’t read the site</b> — it tried and the site wouldn’t let it in (or didn’t answer); no verdict — for details, see the official site:",
     "<b>ロボットがサイトを読めませんでした</b> — 試しましたが、サイトに入れませんでした（または応答なし）。判定はありません。詳しくは公式サイトへ："),
    ("site oficial</a>", "official site</a>", "公式サイト</a>"),
    ("Outras leituras", "Other readings", "その他の確認"),
    ("Fonte de cada ficha: a página oficial da própria casa, lida e carimbada pelo Karutaro — cada fato traz fonte, data e citação. NÃO existe registro oficial único de onsen: a fila desta página nasce de listas públicas nomeáveis (turismo oficial das províncias e municípios, associações de onsen). Onde a página oficial não diz, a ficha diz NÃO DIZ — a gente não inventa. <b>Camadas:</b> fato [OFICIAL] veio da página oficial da casa ou de órgão público; fato [SEGUNDO A FONTE] veio da fonte pública nomeada na evidência; fato [AGREGADOR] veio de portal que lista muitas casas — a leitura oficial, quando chega, confirma ou corrige as outras camadas. Fonte que proíbe coleta automatizada nos termos fica fora da leitura.",
     "Each card’s source is the house’s own official page, read and date-stamped by Karutaro — every fact carries source, date and quote. There is no single official onsen registry: this page’s queue comes from nameable public lists (official prefecture and town tourism, onsen associations). Where the official page doesn’t say, the card says NOT STATED — we don’t invent. <b>Layers:</b> an [OFFICIAL] fact came from the house’s official page or a public agency; a [PER THE NAMED SOURCE] fact came from the public source named in the evidence; an [AGGREGATOR] fact came from a portal listing many houses — when the official reading arrives, it confirms or corrects the other layers. Sources whose terms forbid automated collection stay out of the reading.",
     "各カードの出典は、その温泉自身の公式ページです。Karutaroが読んで日付を刻み、すべての事実に出典・日付・引用がつきます。温泉の公式登録は一つにまとまっていません。このページの列は、名前を出せる公開リスト（県や市町村の公式観光、温泉協会）から生まれます。公式ページに書かれていないことは「記載なし」— 作りません。<b>層について：</b>[公式]の事実は温泉の公式ページか公的機関から。[出典によると]の事実は、証拠に名前を出した公開出典から。[集約サイト]の事実は、多くの施設を載せるポータルからです。公式の確認が届けば、他の層を確認または訂正します。規約で自動収集を禁じる出典は読みません。"),
    (" Página atualizada em ", " Page updated on ", " ページ更新日："),
    # ---- banhos: ficha ----
    ("mapa →", "map →", "地図 →"),
    (" lido em ", " read on ", " 確認日："),
    ("Evidências — fonte, data e citação de cada campo",
     "Evidence — source, date and quote for each field",
     "証拠 — 各項目の出典・日付・引用"),
    ("Não consta — a leitura partiu das fontes guardadas na ficha.",
     "Not listed — the reading started from the sources kept on the card.",
     "掲載なし — カードに保存した出典から読みました。"),
    ("Recebe visita sem pernoite (day-use)?",
     "Can you visit without staying overnight (day use)?",
     "宿泊なしで利用できますか（日帰り）？"),
    ("Horário do day-use?", "Day-use hours?", "日帰りの時間は？"),
    ("Quanto custa (adulto)?", "What does it cost (adult)?",
     "料金は（大人）？"),
    ("Tatuagem pode?", "Are tattoos allowed?", "タトゥーは大丈夫ですか？"),
    ("Tem banho privativo （貸切風呂)?",
     "Is there a private bath （貸切風呂）?",
     "貸切風呂はありますか？"),
    ("Fonte: ", "Source: ", "出典："),
    ("página da fonte", "source page", "出典のページ"),
    ("página oficial", "official page", "公式ページ"),
    ("site oficial", "official site", "公式サイト"),
    ("lido em ", "read on ", "確認日："),
    ("<br>Trecho: 「", "<br>Quote: 「", "<br>引用：「"),
    ("a fonte pública ", "the public source ", "公開出典 "),
    ("a página oficial", "the official page", "公式ページ"),
    ("anuncia visita sem pernoite （日帰り）.",
     "announces visits without an overnight stay （日帰り）.",
     "宿泊なしの利用（日帰り）を案内しています。"),
    ("diz que não recebe visita sem pernoite.",
     "says it doesn’t take visits without an overnight stay.",
     "宿泊なしの利用は受け付けていないと案内しています。"),
    ("<b>NÃO DIZ</b> — nem a página oficial nem a fonte pública nomeada resolvem o day-use.",
     "<b>NOT STATED</b> — neither the official page nor the named public source settles day use.",
     "<b>記載なし</b> — 公式ページにも、名前を出した公開出典にも、日帰りについては書かれていません。"),
    ("<b>NÃO DIZ</b> — a página oficial foi lida, mas não resolve o day-use.",
     "<b>NOT STATED</b> — the official page was read, but it doesn’t settle day use.",
     "<b>記載なし</b> — 公式ページは読みましたが、日帰りについては書かれていません。"),
    (" — horário do day-use segundo ",
     " — day-use hours per ",
     " — 日帰りの時間は、"),
    ("<b>NÃO DIZ</b> — nem a página oficial nem a fonte pública nomeada publicam o horário do day-use de forma conclusiva.",
     "<b>NOT STATED</b> — neither the official page nor the named public source publishes conclusive day-use hours.",
     "<b>記載なし</b> — 公式ページにも公開出典にも、日帰りの時間がはっきり書かれていません。"),
    ("<b>NÃO DIZ</b> — a página oficial foi lida, mas não publica o horário do day-use de forma conclusiva.",
     "<b>NOT STATED</b> — the official page was read, but it doesn’t publish conclusive day-use hours.",
     "<b>記載なし</b> — 公式ページは読みましたが、日帰りの時間がはっきり書かれていません。"),
    (" (adulto)", " (adult)", "（大人）"),
    (" publica também preço noturno/de desconto: ",
     " also publishes an evening/discount price: ",
     "夜間・割引料金の案内もあります："),
    ("<b>NÃO DIZ</b> — o preço do adulto não ficou conclusivo em nenhuma das camadas lidas.",
     "<b>NOT STATED</b> — the adult price wasn’t conclusive in any layer read.",
     "<b>記載なし</b> — どの層でも大人の料金がはっきりしませんでした。"),
    ("<b>NÃO DIZ</b> — a página oficial foi lida, mas o preço do adulto não ficou conclusivo nela.",
     "<b>NOT STATED</b> — the official page was read, but the adult price wasn’t conclusive on it.",
     "<b>記載なし</b> — 公式ページは読みましたが、大人の料金がはっきりしませんでした。"),
    ("tatuagem liberada, sem condição publicada",
     "tattoos allowed, no published condition",
     "タトゥー可、条件の案内なし"),
    ("só com a tatuagem coberta por adesivo/seal",
     "only with the tattoo covered by a sticker/seal",
     "タトゥーをシールで覆う場合のみ"),
    ("só no banho privativo", "only in the private bath", "貸切風呂のみ"),
    ("tatuagem liberada", "tattoos allowed", "タトゥー可"),
    ("há uma condição publicada", "there is a published condition",
     "条件の案内があります"),
    (", segundo ", ", per ", "（"),
    ("proíbe tatuagem.", "bans tattoos.", "タトゥーを禁止しています。"),
    ("<b>NÃO DIZ</b> — nem a página oficial nem a fonte pública nomeada publicam a regra de tatuagem.",
     "<b>NOT STATED</b> — neither the official page nor the named public source publishes the tattoo rule.",
     "<b>記載なし</b> — 公式ページにも公開出典にも、タトゥーのルールは書かれていません。"),
    ("<b>NÃO DIZ</b> — a página oficial foi lida, mas não publica a regra de tatuagem.",
     "<b>NOT STATED</b> — the official page was read, but it doesn’t publish the tattoo rule.",
     "<b>記載なし</b> — 公式ページは読みましたが、タトゥーのルールは書かれていません。"),
    ("anuncia banho privativo （貸切風呂).",
     "announces a private bath （貸切風呂）.",
     "貸切風呂を案内しています。"),
    ("diz que não há banho privativo.",
     "says there is no private bath.",
     "貸切風呂はないと案内しています。"),
    ("<b>NÃO DIZ</b> — nem a página oficial nem a fonte pública nomeada resolvem o banho privativo.",
     "<b>NOT STATED</b> — neither the official page nor the named public source settles the private bath.",
     "<b>記載なし</b> — 公式ページにも公開出典にも、貸切風呂については書かれていません。"),
    ("<b>NÃO DIZ</b> — a página oficial foi lida, mas não resolve o banho privativo.",
     "<b>NOT STATED</b> — the official page was read, but it doesn’t settle the private bath.",
     "<b>記載なし</b> — 公式ページは読みましたが、貸切風呂については書かれていません。"),
    ("Horário", "Hours", "時間"),
    ("Adulto", "Adult", "大人"),
    ("Tatuagem", "Tattoos", "タトゥー"),
    ("Privativo", "Private", "貸切"),
    ("Ficha lida na página oficial em ",
     "Card read on the official page on ",
     "公式ページで確認した日："),
    (": day-use, horário, preço, tatuagem e banho privativo conferidos na fonte, com as citações guardadas. O que a página não diz, continua NÃO DIZ.",
     ": day use, hours, price, tattoos and private bath checked at the source, quotes kept. What the page doesn’t say stays NOT STATED.",
     "：日帰り・時間・料金・タトゥー・貸切風呂を出典で確認。引用は保存済み。ページに書かれていないことは「記載なし」のままです。"),
    (" <b>Camada rotulada:</b> os campos marcados [SEGUNDO A FONTE] vieram da fonte pública ",
     " <b>Labelled layer:</b> fields marked [PER THE NAMED SOURCE] came from the public source ",
     " <b>層の表示：</b>[出典によると]と記した項目は、公開出典"),
    (" — a página oficial da casa não os declara; quando a leitura oficial os alcançar, ela confirma ou corrige.",
     " — the house’s official page doesn’t declare them; when the official reading reaches them, it confirms or corrects.",
     "から来ています。温泉の公式ページは宣言していません。公式の確認が届けば、確認または訂正します。"),
    (" <b>Há divergência registrada nesta ficha no campo ",
     " <b>A disagreement is recorded on this card in the field ",
     " <b>このカードには食い違いが記録されています（項目："),
    ("</b> — esse campo fica NÃO DIZ até a decisão do Jarbas.",
     "</b> — that field stays NOT STATED until Jarbas decides.",
     "）</b> — その項目は、Jarbasが決めるまで「記載なし」のままです。"),
    ("horário do day-use", "day-use hours", "日帰りの時間"),
    ("preço do adulto", "adult price", "大人の料金"),
    ("banho privativo", "private bath", "貸切風呂"),
    # ---- banhos: confiança (2026-12-14) ----
    ("AGREGADOR", "AGGREGATOR", "集約サイト"),
    ("o agregador ", "the aggregator ", "集約サイト"),
    ("página do agregador", "aggregator page", "集約サイトのページ"),
    (" Preço à parte (", " Separate price (", " 別料金（"),
    ("taxa noturna", "night surcharge", "深夜料金"),
    ("ingresso de esqui", "ski lift ticket", "リフト券"),
    ("outro serviço/membro", "other service/member", "その他のサービス・会員"),
    ("imposto do banho", "bath tax", "入湯税"),
    ("escalda-pés", "foot bath", "足湯"),
    ("): ¥", "): ¥", "）：¥"),
    (" (não é a entrada).", " (not the entry price).", "（入浴料金ではありません）。"),
    (" Campos [AGREGADOR] vieram de portal que lista muitas casas, não da página da casa.",
     " [AGGREGATOR] fields came from a portal listing many houses, not the house’s page.",
     " [集約サイト]の項目は、多くの施設を載せるポータルからで、施設のページからではありません。"),
    # ---- cafés com chuveiro ----
    ("Cafés com chuveiro — internet cafés （ネットカフェ)",
     "Cafés with showers — internet cafés （ネットカフェ）",
     "シャワーのあるネットカフェ"),
    ("Categoria própria: café com chuveiro é banho no sentido prático — quem dorme no carro, a qualquer hora. Só entram redes aprovadas no portão de termos da fatia (termos do site lidos + robots conferido); cada fato vem da página oficial da loja, com fonte e data.",
     "Its own category: a café with a shower is a bath in the practical sense — for anyone sleeping in the car, at any hour. Only chains that passed this slice’s terms gate get in (site terms read + robots checked); every fact comes from the shop’s official page, with source and date.",
     "独立したカテゴリです。シャワーのあるネットカフェは、実用的な意味でのお風呂 — 車で寝る人が、いつでも使えます。入るのは、この分野の規約ゲートを通ったチェーンだけ（サイト規約とrobotsを確認済み）。すべての事実は店舗の公式ページから、出典と日付つきです。"),
    (" · cafés com chuveiro: <b>", " · cafés with showers: <b>",
     " · シャワーのあるネットカフェ：<b>"),
    (" lida(s)</b> de <b>", " read</b> of <b>", "店舗を確認済み</b>／全<b>"),
    (" lojas</b> na fila", " shops</b> in the queue", "店舗中</b>"),
    (" — cafés</h3>", " — cafés</h3>", " — ネットカフェ</h3>"),
    (" lida(s) · ", " read · ", "店舗確認済み · "),
    (" na fila de leitura</div>", " in the reading queue</div>",
     "店舗が確認待ち</div>"),
    ("Tem chuveiro?", "Is there a shower?", "シャワーはありますか？"),
    ("Quanto custa o chuveiro?", "What does the shower cost?",
     "シャワーの料金は？"),
    ("E um pacote (pack) pra ficar?", "And a pack to stay a while?",
     "滞在パックは？"),
    ("É 24 horas?", "Is it open 24 hours?", "24時間営業ですか？"),
    ("Tem sala privativa （鍵付完全個室)?",
     "Is there a private room （鍵付完全個室）?",
     "鍵付完全個室はありますか？"),
    ("Chuveiro ¥", "Shower ¥", "シャワー ¥"),
    ("Chuveiro", "Shower", "シャワー"),
    ("Pacote", "Pack", "パック"),
    ("24 horas", "24 hours", "24時間"),
    ("Privativa", "Private room", "個室"),
    ("¥0 grátis", "¥0 free", "¥0 無料"),
    ("<b>PODE</b> — a página oficial da loja anuncia chuveiro （シャワー).",
     "<b>CAN</b> — the shop’s official page announces a shower （シャワー）.",
     "<b>できる</b> — 店舗の公式ページにシャワーの案内があります。"),
    ("<b>NÃO PODE</b> — a página oficial da loja diz que não há chuveiro.",
     "<b>CAN’T</b> — the shop’s official page says there is no shower.",
     "<b>できない</b> — 店舗の公式ページでは、シャワーはないと案内されています。"),
    ("<b>NÃO DIZ</b> — a página oficial foi lida, mas não resolve o chuveiro.",
     "<b>NOT STATED</b> — the official page was read, but it doesn’t settle the shower.",
     "<b>記載なし</b> — 公式ページは読みましたが、シャワーについては書かれていません。"),
    ("<b>¥0 — gratuito</b>: a página oficial da loja marca o chuveiro como gratuito （シャワー無料）, pra quem está usando um assento da loja.",
     "<b>¥0 — free</b>: the shop’s official page marks the shower as free （シャワー無料） for anyone using a seat.",
     "<b>¥0 — 無料</b>：店舗の公式ページでは、席を利用する人向けにシャワー無料と案内されています。"),
    (" — preço avulso do chuveiro publicado em texto na página oficial da loja.",
     " — the standalone shower price, published in text on the shop’s official page.",
     " — 店舗の公式ページに文字で載っている、シャワー単体の料金です。"),
    ("<b>NÃO DIZ</b> — a página oficial foi lida, mas o preço do chuveiro não está publicado em texto nela (tabela em imagem não conta).",
     "<b>NOT STATED</b> — the official page was read, but the shower price isn’t published in text on it (a price table inside an image doesn’t count).",
     "<b>記載なし</b> — 公式ページは読みましたが、シャワーの料金が文字で載っていません（画像の料金表は数えません）。"),
    (" — o menor pacote (pack) com preço em texto na página oficial da loja.",
     " — the smallest pack with a price in text on the shop’s official page.",
     " — 店舗の公式ページに文字で料金が載っている、いちばん小さいパックです。"),
    ("<b>NÃO DIZ</b> — nenhum pacote com preço em texto na página oficial (a tabela da rede é imagem).",
     "<b>NOT STATED</b> — no pack with a price in text on the official page (the chain’s table is an image).",
     "<b>記載なし</b> — 公式ページに文字で料金のあるパックがありません（チェーンの表は画像です）。"),
    ("<b>PODE</b> — a página oficial declara esta loja 24 horas / ano inteiro （24時間営業・年中無休).",
     "<b>CAN</b> — the official page declares this shop open 24 hours, all year （24時間営業・年中無休）.",
     "<b>できる</b> — 公式ページでは、この店舗は24時間営業・年中無休と案内されています。"),
    ("<b>NÃO PODE</b> — a página oficial publica horário que não é 24h",
     "<b>CAN’T</b> — the official page publishes hours that aren’t 24h",
     "<b>できない</b> — 公式ページの営業時間は24時間ではありません"),
    ("<b>NÃO DIZ</b> — a página oficial foi lida, mas não declara o horário desta loja de forma conclusiva.",
     "<b>NOT STATED</b> — the official page was read, but it doesn’t conclusively declare this shop’s hours.",
     "<b>記載なし</b> — 公式ページは読みましたが、この店舗の営業時間がはっきり書かれていません。"),
    ("<b>TEM</b> — a página oficial anuncia sala privativa com chave （鍵付完全個室).",
     "<b>HAS ONE</b> — the official page announces a lockable private room （鍵付完全個室）.",
     "<b>あり</b> — 公式ページに鍵付完全個室の案内があります。"),
    ("<b>NÃO TEM</b> — a página oficial diz que não há sala privativa.",
     "<b>DOESN’T HAVE ONE</b> — the official page says there is no private room.",
     "<b>なし</b> — 公式ページでは、個室はないと案内されています。"),
    ("<b>NÃO DIZ</b> — a página oficial foi lida, mas não resolve a sala privativa.",
     "<b>NOT STATED</b> — the official page was read, but it doesn’t settle the private room.",
     "<b>記載なし</b> — 公式ページは読みましたが、個室については書かれていません。"),
    ("Ficha lida na página oficial da loja em ",
     "Card read on the shop’s official page on ",
     "店舗の公式ページで確認した日："),
    (": chuveiro, preço, 24h e sala privativa conferidos na fonte, com as citações guardadas. O que a página não diz, continua NÃO DIZ.",
     ": shower, price, 24h and private room checked at the source, quotes kept. What the page doesn’t say stays NOT STATED.",
     "：シャワー・料金・24時間・個室を出典で確認。引用は保存済み。ページに書かれていないことは「記載なし」のままです。"),
]

# nomes de província em romaji que somem na página JP (o kanji
# já está do lado) e viram inglês quando preciso
PREF_ROMAJI = ["Hokkaido", "Aomori", "Iwate", "Miyagi", "Akita",
               "Yamagata", "Fukushima", "Ibaraki", "Tochigi",
               "Gunma", "Saitama", "Chiba", "Kanagawa", "Niigata",
               "Toyama", "Ishikawa", "Fukui", "Yamanashi",
               "Nagano", "Gifu", "Shizuoka", "Aichi", "Mie",
               "Shiga", "Kyoto", "Osaka", "Hyogo", "Nara",
               "Wakayama", "Tottori", "Shimane", "Okayama",
               "Hiroshima", "Yamaguchi", "Tokushima", "Kagawa",
               "Ehime", "Kochi", "Fukuoka", "Saga", "Nagasaki",
               "Kumamoto", "Oita", "Miyazaki", "Kagoshima",
               "Okinawa"]


# Selos que podem aparecer DENTRO do dado embutido (nota do
# banho etc.): vocabulário da casa, sempre nativo.
SELOS_DADO = [
    ("SEGUNDO A FONTE", "PER THE NAMED SOURCE", "出典によると"),
    ("PODE, COM CONDIÇÃO", "CAN, WITH A CONDITION", "条件つきでできる"),
    ("COM CONDIÇÃO", "WITH CONDITION", "条件つき"),
    ("NÃO PODE", "CAN’T", "できない"),
    ("NÃO DIZ", "NOT STATED", "記載なし"),
    ("NÃO TEM", "DOESN’T HAVE ONE", "なし"),
    ("NÃO LIDA", "NOT READ YET", "未読"),
    ("NÃO LIDO", "NOT READ YET", "未読"),
    ("OFICIAL", "OFFICIAL", "公式"),
    ("PODE", "CAN", "できる"),
]

# Valores fechados do dado que já têm forma nativa fechada.
CENARIO_DADO = {
    "montanha": ("Mountain", "山"),
    "rio": ("River", "川"),
    "mar": ("Sea", "海"),
    "lago": ("Lake", "湖"),
    "jardim": ("Garden", "庭園"),
}
TIPO_BANHO_DADO = {
    "chuveiro": ("a shower", "シャワー"),
    "banho termal (温浴)": ("a thermal bath (温浴)", "温浴施設"),
}


_TRADUCOES_NOTAS = None


def _traducoes_notas():
    global _TRADUCOES_NOTAS
    if _TRADUCOES_NOTAS is None:
        arquivo = (Path(__file__).resolve().parent
                   / "notas-traducoes.json")
        _TRADUCOES_NOTAS = (json.loads(arquivo.read_text(
            encoding="utf-8")) if arquivo.exists() else {})
    return _TRADUCOES_NOTAS


def _localizar_valor_dado(valor, lang, chave=None):
    idx = 0 if lang == "en" else 1
    if isinstance(valor, dict):
        return {k: _localizar_valor_dado(v, lang, k)
                for k, v in valor.items()}
    if isinstance(valor, list):
        return [_localizar_valor_dado(v, lang, chave) for v in valor]
    if not isinstance(valor, str):
        return valor
    if chave == "c" and valor in CENARIO_DADO:
        return CENARIO_DADO[valor][idx]
    if chave == "tipo" and valor in TIPO_BANHO_DADO:
        return TIPO_BANHO_DADO[valor][idx]
    if chave in ("nota", "e", "cur", "h"):
        # nota, especialidade, curiosidade e horário: tradução
        # guardada pelo robô (chave = hash do texto PT). Sem
        # tradução, o texto PT segue e o vigia reprova a
        # publicação. (Horário entrou em 2026-12-16: "loja
        # direta 8:30–17:00 (fim de abr–out)" escapava em EN/JP.)
        chave_hash = hashlib.sha256(
            valor.encode("utf-8")).hexdigest()[:16]
        traducao = _traducoes_notas().get(chave_hash)
        if traducao and traducao.get(lang):
            return traducao[lang]
    texto = valor
    for pt, en, ja in SELOS_DADO:
        texto = texto.replace(pt, en if lang == "en" else ja)
    if lang == "en":
        texto = texto.replace("Tóquio", "Tokyo")
    return texto


def localizar_dado_estacoes(bloco, lang):
    """Localiza os selos do bloco `const DATA = ...;\\nconst
    COORDS` sem tocar em número, nome, fonte nem veredito.
    DATA ilegível levanta erro: publicar resíduo em silêncio
    é pior que a montagem parar."""
    m = re.match(r"const DATA = (.*);\nconst COORDS", bloco, re.S)
    if not m:
        raise ValueError("bloco DATA das estações não reconhecido")
    dado = json.loads(m.group(1).replace("<\\/", "</"))
    dado = _localizar_valor_dado(dado, lang)
    return ("const DATA = "
            + json.dumps(dado, ensure_ascii=False).replace("</", "<\\/")
            + ";\nconst COORDS")


def transformar(html, lang, pagina):
    """Aplica a moldura nativa sobre a página PT gerada.
    lang: 'en'|'ja'; pagina: 'michi-no-eki.html'|'banhos.html'.
    Dado, número, citação e veredito não mudam — só a moldura,
    os links relativos (a página mora um nível abaixo) e o
    seletor de língua."""
    if lang not in ("en", "ja"):
        return html
    idx = 1 if lang == "en" else 2
    # o bloco DATA das estações é DADO: a moldura não entra nele,
    # senão corrompe a nota.
    # Exceção estrutural: os selos dentro do dado são localizados
    # por localizar_dado_estacoes (JSON parseado, nunca troca
    # cega de texto na página inteira).
    protegidos = []

    def _proteger(m):
        protegidos.append(m.group(0))
        return f"\x00{len(protegidos) - 1}\x00"

    # CSS e JS de biblioteca não são moldura: fora da troca
    html = re.sub(r"<style>.*?</style>", _proteger, html, flags=re.S)
    html = re.sub(r"<script>(?:(?!</script>).)*?(?:leaflet|"
                  r"serviceWorker\.register)(?:(?!</script>).)*?"
                  r"</script>", _proteger, html, flags=re.S)
    m = re.search(r"const DATA = .*?;\nconst COORDS", html, re.S)
    if m:
        dado = localizar_dado_estacoes(m.group(0), lang)
        protegidos.append(dado)
        html = (html[:m.start()]
                + f"\x00{len(protegidos) - 1}\x00" + html[m.end():])
    pares = sorted(FRASES, key=lambda t: -len(t[0]))
    for frase in pares:
        if frase[0]:
            html = html.replace(frase[0], frase[idx])
    for i, trecho in enumerate(protegidos):
        html = html.replace(f"\x00{i}\x00", trecho)
    # links relativos: diretorio/<lang>/ fica um nível abaixo
    html = html.replace('href="../', 'href="../../')
    html = html.replace('src="../', 'src="../../')
    html = html.replace("register('../sw.js')",
                        "register('../../sw.js')")
    # manifesto da sala na língua da página (pwa_salas.py)
    html = html.replace('-pt.webmanifest', f'-{lang}.webmanifest')
    titulo_pwa = {'michi-no-eki.html': {'en': 'Stations', 'ja': '道の駅'},
                  'banhos.html': {'en': 'Baths', 'ja': 'お風呂'}}[pagina][lang]
    html = re.sub(r'(apple-mobile-web-app-title" content=")[^"]+(")',
                  r'\g<1>' + titulo_pwa + r'\g<2>', html)
    # casa na língua certa; diretório irmão na mesma língua;
    # placar/empresa conforme a língua
    casa = "../../casa/en/" if lang == "en" else "../../casa/ja/"
    html = html.replace('href="../../casa/"', f'href="{casa}"')
    html = html.replace('href="../../casa/#salas"',
                        f'href="{casa}#salas"')
    html = html.replace('href="../../diretorio/michi-no-eki.html"',
                        'href="michi-no-eki.html"')
    html = html.replace('href="../../diretorio/banhos.html"',
                        'href="banhos.html"')
    if lang == "ja":
        html = html.replace('href="../../empresa/"',
                            'href="../../empresa/ja/"')
        html = html.replace('href="../../empresa/terms.html"',
                            'href="../../empresa/ja/terms.html"')
        html = html.replace('href="../../empresa/privacy.html"',
                            'href="../../empresa/ja/privacy.html"')
        html = html.replace('href="../../empresa/legal.html"',
                            'href="../../empresa/ja/legal.html"')
    html = html.replace('<html lang="pt-BR">',
                        f'<html lang="{lang}">')
    # seletor de língua no menu, sem mudar a estrutura do menu
    outra = "ja" if lang == "en" else "en"
    sel = (f'<span class="agxlang">'
           f'<a href="../{pagina}" lang="pt">PT</a>'
           f'<a href="../en/{pagina}" lang="en"'
           f'{" aria-current=\"true\"" if lang == "en" else ""}>EN</a>'
           f'<a href="../ja/{pagina}" lang="ja"'
           f'{" aria-current=\"true\"" if lang == "ja" else ""}>日本語</a>'
           f'</span>')
    html = html.replace('</span></nav>', sel + '</span></nav>', 1)
    return html


def _hash_moldura():
    h = hashlib.sha256()
    for rel in FONTES_MOLDURA:
        h.update(rel.encode())
        h.update((RAIZ / rel).read_bytes())
    return h.hexdigest()


def estado():
    """(hash atual da moldura PT, hash registrado, velha?)"""
    atual = _hash_moldura()
    try:
        reg = json.loads(ESTADO.read_text(encoding="utf-8"))
    except Exception:
        reg = {}
    return atual, reg.get("hash_moldura_pt"), \
        reg.get("hash_moldura_pt") != atual


if __name__ == "__main__":
    if "--registrar" in sys.argv:
        ESTADO.write_text(json.dumps(
            {"hash_moldura_pt": _hash_moldura(),
             "fontes": FONTES_MOLDURA,
             "nota": "moldura EN/JP revisada contra esta "
                     "moldura PT; mudança aqui marca EN/JP "
                     "velha na suíte, nunca tradução "
                     "automática"},
            ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("linguas: hash da moldura PT registrado")
    else:
        atual, reg, velha = estado()
        print(f"linguas: moldura PT {'VELHA (EN/JP revisar)' if velha else 'em dia'}")
        sys.exit(1 if velha else 0)
