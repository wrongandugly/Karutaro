#!/usr/bin/env python3
"""SUNDAY LETTER (Carta de Domingo) nativo EN/JP a partir da fonte PT.

Edições datadas são retrato do dia: o texto da carta nº 1 fica como foi
escrito em 11/12/2026, números antigos intactos; só a moldura ao redor
(envelope, arquivo, inscrição, navegação) é nativa por língua.
Inscrição honesta: a casa não envia e-mail — nenhuma promessa nova.
Rascunho de olho gratuito da frota, revisado — 12/12/2026, 2 chamadas.
Uso: python3 casa/carta_linguas.py [--check]
--check falha se a fonte PT mudou sem regenerar (vigia de versão velha;
nunca traduz sozinho — quem revisa é gente).
"""
import hashlib, json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTE = os.path.join(RAIZ, "casa", "carta", "index.html")
ESTADO = os.path.join(RAIZ, "casa", "carta-linguas-estado.json")

TEXTOS = [
 ('<html lang="pt-BR">', '<html lang="en">', '<html lang="ja">'),
 ('<title>Carta de Domingo — SUNDAY LETTER · AGAINDEX</title>',
  '<title>SUNDAY LETTER · AGAINDEX</title>',
  '<title>SUNDAY LETTER 日曜の手紙 · AGAINDEX</title>'),
 ('content="O ritual de domingo da casa Againdex: uma carta calma com os números reais da semana — estações lidas, banhos, fatos verificados, placar e cesta — cada número com fonte e data."',
  'content="The Sunday ritual of house AGAINDEX: a calm letter with the week’s real numbers — stations read, baths, verified facts, scoreboard and basket — every number with source and date."',
  'content="AGAINDEXの日曜の儀式。今週の本当の数字を載せた静かな手紙です。読んだ道の駅、お風呂、証明済みの事実、スコア、買い物かご。すべての数字に出典と日付つき。"'),
 ('<nav class="agxnav" aria-label="Navegação Againdex"><a class="agxlogo" href="../../casa/">AGAINDEX</a><span class="agxlang" aria-label="Língua"><a href="./" aria-current="true" lang="pt">PT</a><a href="../en/sunday-letter/" lang="en">EN</a><a href="../ja/sunday-letter/" lang="ja">日本語</a></span><span class="agxlinks"><a href="../../casa/">Casa</a><a href="../../casa/#salas">Salas</a><a href="../carta/" aria-current="page">Carta</a><a href="../cards/">Cards</a><a href="../contador/">Contador</a><a href="../timer/">Timer</a><a href="../../diretorio/michi-no-eki.html">Estações</a><a href="../../diretorio/banhos.html">Banhos</a><a href="../../jvgt/placar.html">Placar</a><a class="agxemp" href="../../empresa/" title="Para empresas">Empresas ↗</a></span></nav>',
  '<nav class="agxnav" aria-label="AGAINDEX navigation"><a class="agxlogo" href="../">AGAINDEX</a><span class="agxlang" aria-label="Language"><a href="../../carta/" lang="pt">PT</a><a href="./" aria-current="true" lang="en">EN</a><a href="../../ja/sunday-letter/" lang="ja">日本語</a></span><span class="agxlinks"><a href="../">Home</a><a href="../#salas">Rooms</a><a href="./" aria-current="page">Letter</a><a href="../cards/">Cards</a><a href="../contador/">Count It</a><a href="../timer/">Time It</a><a href="../../../diretorio/en/michi-no-eki.html">Stations</a><a href="../../../diretorio/en/banhos.html">Baths</a><a href="../../../jvgt/placar.html">Scoreboard · PT</a><a class="agxemp" href="../../../empresa/" title="For companies">Companies ↗</a></span></nav>',
  '<nav class="agxnav" aria-label="AGAINDEX ナビゲーション"><a class="agxlogo" href="../">AGAINDEX</a><span class="agxlang" aria-label="言語"><a href="../../carta/" lang="pt">PT</a><a href="../../en/sunday-letter/" lang="en">EN</a><a href="./" aria-current="true" lang="ja">日本語</a></span><span class="agxlinks"><a href="../">ホーム</a><a href="../#salas">部屋</a><a href="./" aria-current="page">手紙</a><a href="../cards/">カード</a><a href="../contador/">COUNT IT</a><a href="../timer/">TIME IT</a><a href="../../../diretorio/ja/michi-no-eki.html">道の駅</a><a href="../../../diretorio/ja/banhos.html">お風呂</a><a href="../../../jvgt/placar.html">スコア · PT</a><a class="agxemp" href="../../../empresa/ja/" title="企業向け">企業向け ↗</a></span></nav>'),
 ('AGAINDEX · RITUAL DE DOMINGO', 'AGAINDEX · THE SUNDAY RITUAL', 'AGAINDEX · 日曜の儀式'),
 ('Uma carta por semana, sem pressa: os números reais da casa, o que mudou e o que a fonte ainda não diz. Nada inventado — cada número carrega fonte e data.',
  'One letter a week, in no hurry: the house’s real numbers, what changed and what the source still does not say. Nothing invented — every number carries its source and date.',
  '週に1通、急がずに。家の本当の数字と、何が変わったかと、出典がまだ言っていないこと。作り話はなし。すべての数字に出典と日付がついています。'),
 ('PRÓXIMA CARTA', 'NEXT LETTER', '次の手紙'),
 # envelope (moldura da edição; a edição em si fica como escrita)
 ('CARTA Nº 1 · EDIÇÃO DE ABERTURA', 'LETTER No. 1 · OPENING EDITION', '手紙 第1号 · 創刊号'),
 ('A casa, em números,<br>na primeira semana da carta',
  'The house, in numbers,<br>in the letter’s first week',
  '数字で見る家、<br>手紙の最初の週に'),
 ('sexta-feira, 11 de dezembro de 2026 — daí em diante, todo domingo',
  'Friday, December 11, 2026 — from then on, every Sunday',
  '2026年12月11日（金）— それからは毎週日曜日'),
 ('>Abrir a carta</button>', '>Open the letter</button>', '>手紙を開く</button>'),
 ('aria-label="Carta de Domingo número 1"',
  'aria-label="Sunday Letter number 1 (original Portuguese edition)"',
  'aria-label="日曜の手紙 第1号（ポルトガル語の原文）"'),
 # botões da moldura (texto da edição intacto)
 ('>Copiar a carta</button>', '>Copy the letter</button>', '>手紙をコピー</button>'),
 ('>Imprimir / salvar PDF</button>', '>Print / save PDF</button>', '>印刷 / PDF保存</button>'),
 ('>Fechar o envelope</button>', '>Close the envelope</button>', '>封筒を閉じる</button>'),
 # arquivo
 ('aria-label="Arquivo de cartas"', 'aria-label="Letter archive"', 'aria-label="手紙のアーカイブ"'),
 ('<h2>ARQUIVO DE CARTAS</h2>', '<h2>LETTER ARCHIVE</h2>', '<h2>手紙のアーカイブ</h2>'),
 ('Carta nº 1 — A casa, em números', 'Letter No. 1 — The house, in numbers',
  '手紙 第1号 — 数字で見る家'),
 ('Edição de abertura · 11 de dezembro de 2026 · 6.250 fatos, 771 estações, placar novo',
  'Opening edition · December 11, 2026 · 6,250 facts, 771 stations, new scoreboard',
  '創刊号 · 2026年12月11日 · 事実6,250件、道の駅771件、新しいスコア'),
 ('<span class="n">Nº 1</span>', '<span class="n">No. 1</span>', '<span class="n">第1号</span>'),
 ('<span class="t">Carta nº 2</span>', '<span class="t">Letter No. 2</span>',
  '<span class="t">手紙 第2号</span>'),
 ('Domingo, 13 de dezembro de 2026, às 9h (Tóquio) — escrita com os números daquele dia, nunca antes.',
  'Sunday, December 13, 2026, at 9:00 (Tokyo) — written with that day’s numbers, never before.',
  '2026年12月13日（日）9時（東京）— その日の数字で書かれます。それより前には書きません。'),
 ('>EM BREVE</span>', '>COMING SOON</span>', '>近日公開</span>'),
 # inscrição honesta
 ('aria-label="Receber a carta"', 'aria-label="Receiving the letter"', 'aria-label="手紙を受け取る"'),
 ('<h2>RECEBER TODA SEMANA</h2>', '<h2>RECEIVE IT EVERY WEEK</h2>', '<h2>毎週受け取る</h2>'),
 ('Um domingo, uma carta. Sem spam — e sem promessa falsa.',
  'One Sunday, one letter. No spam — and no false promise.',
  '日曜日に1通。スパムなし。うその約束もなし。'),
 ('<b>A verdade primeiro:</b> a casa ainda <b>não envia e-mail</b>. Não existe robô carteiro ligado, então esta página não finge que existe. O que dá para fazer hoje, de verdade: <b>guardar seu nome e e-mail só neste aparelho</b> (nada sai daqui) para quando o envio existir, e <b>baixar um lembrete de calendário</b> que toca todo domingo às 9h de Tóquio. Quando o envio real nascer, esta página muda e diz que mudou.',
  '<b>The truth first:</b> the house still <b>does not send email</b>. There is no mail robot switched on, so this page does not pretend there is. What you can really do today: <b>save your name and email only on this device</b> (nothing leaves here) for when sending exists, and <b>download a calendar reminder</b> that rings every Sunday at 9:00 Tokyo time. When real sending is born, this page changes and says it changed.',
  '<b>まず真実を：</b>家はまだ<b>メールを送っていません</b>。郵便ロボットはつながっていないので、このページはあるふりをしません。今日本当にできるのは、送信が始まる日のために<b>名前とメールをこの端末の中だけに保存すること</b>（何もここから出ません）と、毎週日曜9時（東京）に鳴る<b>カレンダーのリマインダーをダウンロードすること</b>です。本当の送信が生まれたら、このページは変わって、変わったと言います。'),
 ('SEU NOME (OPCIONAL)', 'YOUR NAME (OPTIONAL)', 'お名前（任意）'),
 ('placeholder="Como a carta te chama"',
  'placeholder="How the letter calls you"', 'placeholder="手紙があなたを呼ぶ名前"'),
 ('SEU E-MAIL (FICA NESTE APARELHO)', 'YOUR EMAIL (STAYS ON THIS DEVICE)',
  'メールアドレス（この端末の中だけ）'),
 ('placeholder="voce@exemplo.com"', 'placeholder="you@example.com"',
  'placeholder="you@example.com"'),
 ('>Guardar neste aparelho</button>', '>Save on this device</button>',
  '>この端末に保存</button>'),
 ('>Baixar lembrete de domingo (.ics)</button>',
  '>Download the Sunday reminder (.ics)</button>',
  '>日曜のリマインダーをダウンロード（.ics）</button>'),
 ('>Apagar o que guardei</button>', '>Delete what I saved</button>',
  '>保存したものを消す</button>'),
 ('Carta de Domingo · Againdex — números lidos dos arquivos públicos da casa (dados/metricas.json, diretorio/resumo.json, diretorio/banhos.html, jvgt/placar.html, indice-vida.json), cada um com fonte e data na própria carta. O que a fonte não diz, a carta também não diz.',
  'Sunday Letter · AGAINDEX — numbers read from the house’s public files (dados/metricas.json, diretorio/resumo.json, diretorio/banhos.html, jvgt/placar.html, indice-vida.json), each with source and date inside the letter itself. What the source does not say, the letter does not say either.',
  '日曜の手紙 · AGAINDEX — 数字は家の公開ファイル（dados/metricas.json、diretorio/resumo.json、diretorio/banhos.html、jvgt/placar.html、indice-vida.json）から読まれ、手紙の中でそれぞれ出典と日付つきです。出典が言わないことは、手紙も言いません。'),
 # JS moldura
 ('toLocaleString("pt-BR")', 'toLocaleString("en-US")', 'toLocaleString("ja-JP")'),
 ('var meses=["janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"];',
  'var meses=["January","February","March","April","May","June","July","August","September","October","November","December"];',
  'var meses=["1月","2月","3月","4月","5月","6月","7月","8月","9月","10月","11月","12月"];'),
 ('$("quando").textContent="domingo, "+j.getUTCDate()+" de "+meses[j.getUTCMonth()]+" · 9h Tóquio";',
  '$("quando").textContent="Sunday, "+meses[j.getUTCMonth()]+" "+j.getUTCDate()+" · 9:00 Tokyo";',
  '$("quando").textContent="日曜日、"+meses[j.getUTCMonth()]+j.getUTCDate()+"日 · 9時 東京";'),
 ('$("proxContagem").textContent="FALTAM "+(d>0?d+"D ":"")+h+"H";',
  '$("proxContagem").textContent=(d>0?d+"D ":"")+h+"H TO GO";',
  '$("proxContagem").textContent="あと "+(d>0?d+"日 ":"")+h+"時間";'),
 ('btn.textContent="Carta aberta — boa leitura"',
  'btn.textContent="Letter open — happy reading"',
  'btn.textContent="手紙が開いています — よい読書を"'),
 ('btn.textContent="Abrir a carta"', 'btn.textContent="Open the letter"',
  'btn.textContent="手紙を開く"'),
 ('"\\n\\n— Carta de Domingo · Againdex · "',
  '"\\n\\n— Sunday Letter · AGAINDEX · "', '"\\n\\n— 日曜の手紙 · AGAINDEX · "'),
 ('b.textContent="Carta copiada ✓"',
  'b.textContent="Letter copied ✓"',
  'b.textContent="手紙をコピーしました ✓"'),
 ('b.textContent="Copiar a carta"',
  'b.textContent="Copy the letter"',
  'b.textContent="手紙をコピー"'),
 ('b.textContent="Não deu para copiar"',
  'b.textContent="Could not copy"',
  'b.textContent="コピーできませんでした"'),
 ('$("vivoTxt").textContent="Conferido ao vivo agora nos arquivos da casa — se um número mudou desde a carta, o cartão mostra o de hoje."',
  '$("vivoTxt").textContent="Checked live just now in the house files — if a number changed since the letter, the card shows today’s."',
  '$("vivoTxt").textContent="いま家のファイルで生で確認しました。手紙のあと数字が変わっていれば、カードは今日の数字を示します。"'),
 ('$("nFatosTxt").textContent=fmt(m.total_fatos)+" fatos"',
  '$("nFatosTxt").textContent=fmt(m.total_fatos)+" facts"',
  '$("nFatosTxt").textContent=fmt(m.total_fatos)+" 件の事実"'),
 ('$("vivoTxt").textContent="Não deu para conferir ao vivo agora — valem os números impressos na carta, de 11/12/2026, com fonte em cada cartão."',
  '$("vivoTxt").textContent="Could not check live right now — the numbers printed in the letter, from Dec 11, 2026, stand, with a source on each card."',
  '$("vivoTxt").textContent="いま生では確認できませんでした。2026年12月11日の手紙に印刷された数字が、各カードの出典つきで有効です。"'),
 ('"<b>Guardado neste aparelho</b>"', '"<b>Saved on this device</b>"',
  '"<b>この端末に保存しました</b>"'),
 ('" não saiu daqui e nenhum e-mail será enviado por enquanto. Quando o envio existir, esta página avisa antes de usar."',
  '" never left here and no email will be sent for now. When sending exists, this page warns before using it."',
  '" はここから出ていません。当分メールは送られません。送信が始まるとき、このページは使う前に知らせます。"'),
 ('$("guardarBtn").textContent="Atualizar o que está guardado"',
  '$("guardarBtn").textContent="Update what is saved"',
  '$("guardarBtn").textContent="保存したものを更新"'),
 ('$("guardarBtn").textContent="Guardar neste aparelho"',
  '$("guardarBtn").textContent="Save on this device"',
  '$("guardarBtn").textContent="この端末に保存"'),
 ('"<b>Esse e-mail não parece completo.</b> Confira o endereço — nada foi guardado."',
  '"<b>That email does not look complete.</b> Check the address — nothing was saved."',
  '"<b>そのメールは完全ではないようです。</b>アドレスを確認してください。何も保存されていません。"'),
 ('"<b>Apagado.</b> Não ficou nada guardado neste aparelho."',
  '"<b>Deleted.</b> Nothing is saved on this device anymore."',
  '"<b>消しました。</b>この端末に保存されたものはもうありません。"'),
 ('"SUMMARY:Carta de Domingo — Againdex"',
  '"SUMMARY:Sunday Letter — AGAINDEX"', '"SUMMARY:日曜の手紙 — AGAINDEX"'),
 ('"DESCRIPTION:A carta semanal da casa Againdex saiu: "',
  '"DESCRIPTION:The weekly letter from house AGAINDEX is out: "',
  '"DESCRIPTION:AGAINDEXの週刊の手紙が出ました："'),
 ('b.textContent="Lembrete baixado ✓"',
  'b.textContent="Reminder downloaded ✓"',
  'b.textContent="リマインダーをダウンロードしました ✓"'),
 ('b.textContent="Baixar lembrete de domingo (.ics)"',
  'b.textContent="Download the Sunday reminder (.ics)"',
  'b.textContent="日曜のリマインダーをダウンロード（.ics）"'),
]

NOTA = {
 "en": ('<p lang="en" style="max-width:820px;margin:14px auto 0;padding:0 16px;'
        'font-size:13px;line-height:1.6;color:#6d6557;text-align:center">'
        'Edition No. 1 below was written in Portuguese on December 11, 2026 and '
        'stays exactly as written that day — a snapshot, numbers included. '
        'The frame around it is in English.</p>'),
 "ja": ('<p lang="ja" style="max-width:820px;margin:14px auto 0;padding:0 16px;'
        'font-size:13px;line-height:1.6;color:#6d6557;text-align:center">'
        '下の第1号は2026年12月11日にポルトガル語で書かれ、その日に書かれたまま、'
        '数字も含めて残っています。その日の写真です。周りの枠は日本語です。</p>'),
}

def gerar(lang):
    html = open(FONTE, encoding="utf-8").read()
    idx = 1 if lang == "en" else 2
    faltando = []
    for linha in TEXTOS:
        if linha[0] not in html:
            faltando.append(linha[0][:70])
        html = html.replace(linha[0], linha[idx])
    if faltando:
        raise SystemExit(f"carta/{lang}: frases PT não encontradas: {faltando}")
    # caminhos: casa/carta/ -> casa/<lang>/sunday-letter/ (um nível a mais)
    for velho, novo in [
        ('href="../../manifest.webmanifest"', 'href="../../../manifest.webmanifest"'),
        ('href="../../icons/', 'href="../../../icons/'),
        ("register('../../sw.js')", "register('../../../sw.js')"),
        ('"../../dados/metricas.json"', '"../../../dados/metricas.json"'),
        ('"../../diretorio/resumo.json"', '"../../../diretorio/resumo.json"'),
        ('"../../indice-vida.json"', '"../../../indice-vida.json"'),
        ('href="../../jvgt/placar.html"', 'href="../../../jvgt/placar.html"'),
    ]:
        assert velho in html, velho
        html = html.replace(velho, novo)
    # nota honesta da edição original, antes da carta
    html = html.replace('<article id="carta"', NOTA[lang] + '\n<article id="carta"', 1)
    if lang == "en":
        foot = ('<div class="agxfoot"><a href="../">Home</a><a href="../#salas">Rooms</a>'
                '<a href="./">Letter</a><a href="../cards/">Cards</a>'
                '<a href="../contador/">Count It</a><a href="../timer/">Time It</a>'
                '<a href="../../../diretorio/en/michi-no-eki.html">Stations</a>'
                '<a href="../../../diretorio/en/banhos.html">Baths</a>'
                '<a href="../../../jvgt/placar.html">Scoreboard · PT</a>'
                '<a href="../../../empresa/">For companies</a></div>')
    else:
        foot = ('<div class="agxfoot"><a href="../">ホーム</a><a href="../#salas">部屋</a>'
                '<a href="./">手紙</a><a href="../cards/">カード</a>'
                '<a href="../contador/">COUNT IT</a><a href="../timer/">TIME IT</a>'
                '<a href="../../../diretorio/ja/michi-no-eki.html">道の駅</a>'
                '<a href="../../../diretorio/ja/banhos.html">お風呂</a>'
                '<a href="../../../jvgt/placar.html">スコア · PT</a>'
                '<a href="../../../empresa/ja/">企業向け</a></div>')
    html, n = re.subn(r'<div class="agxfoot">.*?</div>', foot, html, count=1, flags=re.S)
    assert n == 1
    html = html.replace("</head>",
                        '<meta name="agx-build" content="2026-12-12-carta">\n</head>', 1)
    destino = os.path.join(RAIZ, "casa", lang, "sunday-letter", "index.html")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino, "w", encoding="utf-8").write(html)
    return destino

def hash_fonte():
    return {"carta": hashlib.sha256(open(FONTE, "rb").read()).hexdigest()}

if __name__ == "__main__":
    if "--check" in sys.argv:
        estado = json.load(open(ESTADO, encoding="utf-8"))
        if estado.get("carta") != hash_fonte()["carta"]:
            print("VERSÃO VELHA: carta — rode casa/carta_linguas.py e revise JP/EN")
            sys.exit(1)
        print("carta JP/EN em dia com a fonte PT")
    else:
        for lang in ("ja", "en"):  # japonês primeiro
            print("gerado", gerar(lang))
        json.dump(hash_fonte(), open(ESTADO, "w", encoding="utf-8"), indent=1)
        print("estado gravado", ESTADO)
