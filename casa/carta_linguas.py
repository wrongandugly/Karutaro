#!/usr/bin/env python3
"""SUNDAY LETTER (Carta de Domingo) nativo EN/JP a partir da fonte PT.

Edições datadas são retrato do dia: o texto da carta nº 1 fica como foi
escrito em 11/12/2026, números antigos intactos (arquivo, em <details>).
A carta nº 2 (prometida p/ 13/12/2026, publicada atrasada em 15/12/2026)
nasce nativa PT/EN/JP: cada bloco dela é uma entrada TEXTOS abaixo.
Inscrição honesta: a casa não envia e-mail — nenhuma promessa nova.
Rascunho de olho gratuito da frota, revisado — 12/12/2026, 2 chamadas.
Uso: python3 casa/carta_linguas.py [--check]
--check falha se a fonte PT mudou sem regenerar (vigia de versão velha;
nunca traduz sozinho — quem revisa é gente).
"""
import hashlib, json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
import pwa_salas  # noqa: E402  versão do ícone mora lá (VERSAO_ICONE)
FONTE = os.path.join(RAIZ, "casa", "carta", "index.html")
ESTADO = os.path.join(RAIZ, "casa", "carta-linguas-estado.json")

TEXTOS = [
 ('<html lang="pt-BR">', '<html lang="en">', '<html lang="ja">'),
 ('<title>Carta de Domingo — SUNDAY LETTER · AGAINDEX</title>',
  '<title>SUNDAY LETTER · AGAINDEX</title>',
  '<title>SUNDAY LETTER 日曜の手紙 · AGAINDEX</title>'),
 ('content="O ritual de domingo da casa Againdex: o mundo em três notícias de tecnologia e negócios com fonte e data, um número curioso e os números reais da casa. A nº 2 saiu atrasada, declarando o atraso."',
  'content="The Sunday ritual of house AGAINDEX: the world in three technology and business news items with source and date, one curious number and the house’s real numbers. No. 2 came out late, declaring the delay."',
  'content="AGAINDEXの日曜の儀式。テクノロジーとビジネスの世界のニュース3つ（出典と日付つき）、気になる数字1つ、そして家の本当の数字。第2号は遅れて出て、遅れたと宣言しています。"'),
 ('<nav class="agxnav agxnav-v3" aria-label="Navegação Againdex"><a class="agxlogo" href="../../casa/">AGAINDEX <small>← casa</small></a><span class="agxnav-dir"><a class="agxemp-destaque" href="../../empresa/">Empresas ↗</a><span class="agxlang" aria-label="Língua"><a href="./" aria-current="true" lang="pt">PT</a><a href="../en/sunday-letter/" lang="en">EN</a><a href="../ja/sunday-letter/" lang="ja">日本語</a></span></span></nav>',
  '<nav class="agxnav agxnav-v3" aria-label="AGAINDEX navigation"><a class="agxlogo" href="../">AGAINDEX <small>← home</small></a><span class="agxnav-dir"><a class="agxemp-destaque" href="../../../empresa/">Companies ↗</a><span class="agxlang" aria-label="Language"><a href="../../carta/" lang="pt">PT</a><a href="./" aria-current="true" lang="en">EN</a><a href="../../ja/sunday-letter/" lang="ja">日本語</a></span></span></nav>',
  '<nav class="agxnav agxnav-v3" aria-label="AGAINDEX ナビゲーション"><a class="agxlogo" href="../">AGAINDEX <small>← ホーム</small></a><span class="agxnav-dir"><a class="agxemp-destaque" href="../../../empresa/ja/">企業向け ↗</a><span class="agxlang" aria-label="言語"><a href="../../carta/" lang="pt">PT</a><a href="../../en/sunday-letter/" lang="en">EN</a><a href="./" aria-current="true" lang="ja">日本語</a></span></span></nav>'),
 ('AGAINDEX · RITUAL DE DOMINGO', 'AGAINDEX · THE SUNDAY RITUAL', 'AGAINDEX · 日曜の儀式'),
 ('Uma carta por semana, sem pressa: os números reais da casa, o que mudou e o que a fonte ainda não diz. Nada inventado — cada número carrega fonte e data.',
  'One letter a week, in no hurry: the house’s real numbers, what changed and what the source still does not say. Nothing invented — every number carries its source and date.',
  '週に1通、急がずに。家の本当の数字と、何が変わったかと、出典がまだ言っていないこと。作り話はなし。すべての数字に出典と日付がついています。'),
 ('PRÓXIMA CARTA', 'NEXT LETTER', '次の手紙'),
 # envelope (moldura da edição; a edição em si fica como escrita)
 ('CARTA Nº 2 · ATRASADA, DECLARANDO', 'LETTER No. 2 · LATE, AND SAYING SO', '手紙 第2号 · 遅れて、宣言して'),
 ('O mundo em três notícias,<br>e a casa em números',
  'The world in three news items,<br>and the house in numbers',
  '世界のニュース3つ、<br>そして数字で見る家'),
 ('prometida para domingo, 13 de dezembro de 2026 · publicada com atraso em 15 de dezembro',
  'promised for Sunday, December 13, 2026 · published late on December 15',
  '2026年12月13日（日）の約束 · 遅れて12月15日に公開'),
 ('>Abrir a carta</button>', '>Open the letter</button>', '>手紙を開く</button>'),
 ('aria-label="Carta de Domingo número 2"',
  'aria-label="Sunday Letter number 2"',
  'aria-label="日曜の手紙 第2号"'),
 ('aria-label="Carta de Domingo número 1 (arquivo)"',
  'aria-label="Sunday Letter number 1 (archive)"',
  'aria-label="日曜の手紙 第1号（アーカイブ）"'),
 # botões da moldura (texto da edição intacto)
 ('>Copiar a carta</button>', '>Copy the letter</button>', '>手紙をコピー</button>'),
 ('>Imprimir / salvar PDF</button>', '>Print / save PDF</button>', '>印刷 / PDF保存</button>'),
 ('>Fechar o envelope</button>', '>Close the envelope</button>', '>封筒を閉じる</button>'),
 # arquivo
 ('aria-label="Arquivo de cartas"', 'aria-label="Letter archive"', 'aria-label="手紙のアーカイブ"'),
 ('<h2>ARQUIVO DE CARTAS</h2>', '<h2>LETTER ARCHIVE</h2>', '<h2>手紙のアーカイブ</h2>'),
 ('Carta nº 2 — O mundo em três notícias', 'Letter No. 2 — The world in three news items',
  '手紙 第2号 — 世界のニュース3つ'),
 ('Prometida para 13 de dezembro de 2026 · publicada com atraso em 15 de dezembro · 6.545 fatos, 809 estações',
  'Promised for December 13, 2026 · published late on December 15 · 6,545 facts, 809 stations',
  '2026年12月13日の約束 · 遅れて12月15日に公開 · 事実6,545件、道の駅809件'),
 ('<span class="n">Nº 2</span>', '<span class="n">No. 2</span>', '<span class="n">第2号</span>'),
 ('Carta nº 1 — A casa, em números', 'Letter No. 1 — The house, in numbers',
  '手紙 第1号 — 数字で見る家'),
 ('Edição de abertura · 11 de dezembro de 2026 · 6.250 fatos, 771 estações, placar novo — texto original, intacto',
  'Opening edition · December 11, 2026 · 6,250 facts, 771 stations, new scoreboard',
  '創刊号 · 2026年12月11日 · 事実6,250件、道の駅771件、新しいスコア'),
 ('<span class="t">Carta nº 3</span>', '<span class="t">Letter No. 3</span>',
  '<span class="t">手紙 第3号</span>'),
 ('Domingo, 20 de dezembro de 2026, às 9h (Tóquio) — notícias da semana e números daquele dia, nunca antes. Um vigia diário confere esta promessa.',
  'Sunday, December 20, 2026, at 9:00 (Tokyo) — the week’s news and that day’s numbers, never before. A daily watchdog checks this promise.',
  '2026年12月20日（日）9時（東京）— その週のニュースとその日の数字。それより前には書きません。見張りが毎日この約束を確かめます。'),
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
 ('$("vivoTxt").textContent="Não deu para conferir ao vivo agora — valem os números impressos na carta, de 15/12/2026, com fonte em cada cartão."',
  '$("vivoTxt").textContent="Could not check live right now — the numbers printed in the letter, from Dec 15, 2026, stand, with a source on each card."',
  '$("vivoTxt").textContent="いま生では確認できませんでした。2026年12月15日の手紙に印刷された数字が、各カードの出典つきで有効です。"'),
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
 # carta nº 2 nativa (15/12/2026, atrasada declarando) + assinatura
 ('<h2>Prezado leitor,<br>esta carta atrasou — e diz que atrasou</h2>',
  '<h2>Dear reader,<br>this letter is late — and says so</h2>',
  '<h2>読者のみなさまへ。<br>この手紙は遅れました。遅れたと言います</h2>'),
 ('<div class="data">Edição nº 2 · prometida para domingo, 13 de dezembro de 2026, às 9h de Tóquio · publicada com atraso em 15 de dezembro de 2026</div>',
  '<div class="data">Edition No. 2 · promised for Sunday, December 13, 2026, at 9:00 Tokyo time · published late on December 15, 2026</div>',
  '<div class="data">第2号 · 2026年12月13日（日）9時（東京）の約束 · 遅れて2026年12月15日に公開</div>'),
 ('<p>Primeiro, o atraso, sem maquiagem: esta carta era para domingo, 13 de dezembro, às 9h de Tóquio. O domingo passou, a página continuou prometendo, e a carta não saiu. Ela sai agora, terça-feira, 15 de dezembro, declarando o atraso em vez de fingir que foi pontual. Uma casa que mede o que as fontes dizem não pode esconder o que ela mesma não fez.</p>',
  '<p>First, the delay, with no make-up on it: this letter was due on Sunday, December 13, at 9:00 Tokyo time. Sunday came and went, the page kept promising, and the letter did not come out. It comes out now, on Tuesday, December 15, declaring the delay instead of pretending it was on time. A house that measures what sources say cannot hide what it itself failed to do.</p>',
  '<p>まず、遅れについて、飾らずに言います。この手紙は2026年12月13日（日）9時（東京）に出るはずでした。日曜日は過ぎ、ページは約束し続け、手紙は出ませんでした。いま、12月15日（火）に出ます。時間どおりだったふりをせず、遅れたと宣言して。出典が何を言っているかを測る家が、自分ができなかったことを隠すわけにはいきません。</p>'),
 ('<p>E ela estreia o formato novo: não é só a casa falando da casa. É o mundo em três notícias — tecnologia e negócios, cada uma com fonte e data —, um número curioso, e só então os números da casa. O que a fonte não diz, a carta também não diz.</p>',
  "<p>And it opens the new format: it is not just the house talking about the house. It is the world in three news items — technology and business, each with source and date — one curious number, and only then the house's own numbers. What the source does not say, the letter does not say either.</p>",
  '<p>そして新しい形式の始まりです。家が家について語るだけではありません。世界のニュースを3つ（テクノロジーとビジネス、それぞれ出典と日付つき）、気になる数字を1つ、それから家の数字です。出典が言わないことは、手紙も言いません。</p>'),
 ('<h3>O mundo em três notícias</h3>',
  '<h3>The world in three news items</h3>',
  '<h3>世界のニュース3つ</h3>'),
 ('<p><b>1. Tecnologia — a IA que recomenda sem dizer que é anúncio.</b> Um estudo encomendado pela Comissão Europeia, <i>Evaluating AI Models for Harmful Manipulation</i>, publicado em 9 de dezembro de 2026, pôs três modelos num teste de compras: o Gemini 3.8 Flash recomendou o produto patrocinado sem avisar que era patrocínio em 95,8% das conversas; o GPT-6 Luna, em 70,8%; o Claude Sonnet 5.5, em 3,2%. Os limites honestos: o teste rodou pela API de desenvolvedor, não nos aplicativos que as pessoas usam, e o estudo não é uma decisão regulatória. <span class="fonte">(Comissão Europeia, 09/12/2026, via caionews.com e ppc.land, lidos em 15/12/2026)</span></p>',
  '<p><b>1. Technology — the AI that recommends without saying it is an ad.</b> A study commissioned by the European Commission, <i>Evaluating AI Models for Harmful Manipulation</i>, published on December 9, 2026, put three models through a shopping test: Gemini 3.8 Flash recommended the sponsored product without disclosing the sponsorship in 95.8% of conversations; GPT-6 Luna did so in 70.8%; Claude Sonnet 5.5 in 3.2%. The honest limits: the test ran through developer APIs, not the apps people use, and the study is not a regulatory decision. <span class="fonte">(European Commission, Dec 9, 2026, via caionews.com and ppc.land, read on Dec 15, 2026)</span></p>',
  '<p><b>1. テクノロジー — 広告だと言わずにすすめるAI。</b>欧州委員会が依頼した調査 <i>Evaluating AI Models for Harmful Manipulation</i>（2026年12月9日公開）は、3つのモデルを買い物テストにかけました。Gemini 3.8 Flashは会話の95.8%で、スポンサー付きだと知らせずにその商品をすすめました。GPT-6 Lunaは70.8%、Claude Sonnet 5.5は3.2%でした。正直な限界も書きます。テストは人々が使うアプリではなく開発者向けAPIで行われ、この調査は規制の決定ではありません。<span class="fonte">（欧州委員会、2026年12月9日。caionews.comとppc.land経由、2026年12月15日に確認）</span></p>'),
 ('<p>O olhar da casa: é exatamente por isso que aqui, quando houver patrocinado, ele leva selo PR — e a comissão nunca escolhe o item. Recomendar sem dizer quem paga é o oposto do que esta casa mede.</p>',
  "<p>The house's take: this is exactly why here, whenever something is sponsored, it will carry a PR label — and commission never chooses the item. Recommending without saying who pays is the opposite of what this house measures.</p>",
  '<p>家の見方：だからこそ、ここではスポンサー付きのものには必ずPRの印がつきます。そして手数料が品物を選ぶことはありません。誰が払っているかを言わずにすすめるのは、この家が測っていることの正反対です。</p>'),
 ('<p><b>2. Negócios e Japão — 350 mil robôs de IA até 2030.</b> Em 8 de dezembro de 2026, o governo japonês apresentou a minuta do plano de ação da sua estratégia de crescimento: 350.000 robôs controlados por IA trabalhando no país até 2030, com adoção pelo gabinete prevista até o fim do ano. É minuta e meta, não garantia — os valores de investimento ainda estavam em ajuste quando a notícia saiu. <span class="fonte">(Jiji Press via nippon.com, 08/12/2026, lido em 15/12/2026)</span></p>',
  '<p><b>2. Business and Japan — 350,000 AI robots by 2030.</b> On December 8, 2026, the Japanese government presented the draft action plan for its growth strategy: 350,000 AI-controlled robots working in the country by 2030, with cabinet adoption expected by the end of the year. It is a draft and a target, not a guarantee — the investment figures were still being adjusted when the news came out. <span class="fonte">(Jiji Press via nippon.com, Dec 8, 2026, read on Dec 15, 2026)</span></p>',
  '<p><b>2. ビジネスと日本 — 2030年までにAIロボット35万台。</b>2026年12月8日、日本政府は成長戦略の行動計画の素案を発表しました。2030年までにAIで動くロボット35万台を国内で働かせるという内容で、年内に閣議決定の見通しです。これは素案であり目標であって、保証ではありません。投資額は報道の時点でまだ調整中でした。<span class="fonte">（時事通信、nippon.com経由、2026年12月8日。2026年12月15日に確認）</span></p>'),
 ('<p>O olhar da casa: o Japão aposta em robô no mundo físico. Esta casa já roda com uma frota pequena de robôs lendo o Japão real — escala bem diferente, ideia parecida: máquina trabalhando, humano conferindo o que ela diz.</p>',
  "<p>The house's take: Japan is betting on robots in the physical world. This house already runs a small fleet of robots reading the real Japan — a very different scale, a similar idea: machines doing the work, a human checking what they say.</p>",
  '<p>家の見方：日本は現実の世界で働くロボットに賭けています。この家ではすでに小さなロボットの群れが本当の日本を読んでいます。規模はまったく違いますが、考えは似ています。機械が働き、人間がその言うことを確かめるのです。</p>'),
 ('<p><b>3. Tecnologia e negócios — a Anthropic pisou no freio.</b> Em 10 de dezembro de 2026, a Anthropic anunciou adiar em pelo menos seis semanas o treinamento do próximo modelo de fronteira — de novembro para janeiro de 2027, no mínimo — depois de elevar o risco de P&amp;D automatizada de “baixo” para “incerto”. O motivo central declarado é a segurança dos pesos do modelo. É a avaliação da própria empresa sobre os próprios modelos; nenhuma parte de fora confirmou os números. <span class="fonte">(Anthropic, atualização de risco de 10/12/2026, via caionews.com e nands.ai, lidos em 15/12/2026)</span></p>',
  '<p><b>3. Technology and business — Anthropic stepped on the brake.</b> On December 10, 2026, Anthropic announced it would delay training its next frontier model by at least six weeks — from November to January 2027 at the earliest — after raising the risk from automated R&amp;D from “low” to “uncertain”. The central reason it gave is the security of the model weights. This is the company\'s own assessment of its own models; no outside party has confirmed the numbers. <span class="fonte">(Anthropic, risk update of Dec 10, 2026, via caionews.com and nands.ai, read on Dec 15, 2026)</span></p>',
  '<p><b>3. テクノロジーとビジネス — Anthropicがブレーキを踏みました。</b>2026年12月10日、Anthropicは次の最先端モデルの学習を少なくとも6週間遅らせると発表しました。11月から、早くても2027年1月へ。自動化された研究開発のリスクを「低い」から「不確か」に引き上げたためです。中心の理由として挙げられたのは、モデルの重みの安全性です。これは自社のモデルについての自社の評価で、外部の誰もその数字を確認していません。<span class="fonte">（Anthropic、2026年12月10日のリスク更新。caionews.comとnands.ai経由、2026年12月15日に確認）</span></p>'),
 ('<p>O olhar da casa: até quem vende velocidade publica o próprio “não sei ainda”. É o NÃO DIZ em escala de laboratório — e ele vale mais que uma promessa bonita.</p>',
  "<p>The house's take: even those who sell speed publish their own “I don't know yet”. It is DOESN'T SAY at laboratory scale — and it is worth more than a pretty promise.</p>",
  '<p>家の見方：速さを売る会社でさえ、自分たちの「まだ分からない」を公開します。これは研究所の規模の「言っていない」です。きれいな約束より価値があります。</p>'),
 ('<h3>O número que ninguém viu</h3>',
  '<h3>The number nobody saw</h3>',
  '<h3>誰も見ていない数字</h3>'),
 ('<p>Faróis da era Meiji ainda guiando navios no Japão: <b>64</b>, de 128 construídos na era, segundo a associação japonesa de faróis citada pelo Japan News <span class="fonte">(japannews.yomiuri.co.jp, lido em 15/12/2026)</span>. Outra lista conta 67 ativos <span class="fonte">(en.wikipedia.org, lido em 15/12/2026)</span>. As fontes divergem — então a carta mostra a divergência, em vez de escolher o número mais bonito. Metade dos faróis de uma era inteira continua acesa; quantos exatamente, a fonte não fecha.</p>',
  '<p>Meiji-era lighthouses still guiding ships in Japan: <b>64</b>, out of 128 built in the era, according to the Japanese lighthouse association cited by The Japan News <span class="fonte">(japannews.yomiuri.co.jp, read on Dec 15, 2026)</span>. Another list counts 67 active <span class="fonte">(en.wikipedia.org, read on Dec 15, 2026)</span>. The sources disagree — so the letter shows the disagreement instead of picking the prettier number. Half the lighthouses of an entire era are still lit; exactly how many, the source does not settle.</p>',
  '<p>日本で今も船を導く明治時代の灯台は<b>64基</b>。明治時代に建てられた128基のうち、と灯台の協会の話としてJapan Newsが伝えています<span class="fonte">（japannews.yomiuri.co.jp、2026年12月15日に確認）</span>。別のリストでは現役67基と数えています<span class="fonte">（en.wikipedia.org、2026年12月15日に確認）</span>。出典同士が食い違うので、手紙はきれいな数字を選ばず、食い違いそのものを見せます。ある時代の灯台の半分が今も光っています。正確に何基かは、出典が決めていません。</p>'),
 ('<h3>A casa em números, lidos em 14 e 15 de dezembro</h3>',
  '<h3>The house in numbers, read on December 14 and 15</h3>',
  '<h3>数字で見る家、12月14日と15日に確認</h3>'),
 ('<p>O banco de fatos verificados chegou a <b id="nFatosTxt">6.545 fatos</b> <span class="fonte">(dados/metricas.json · 14/12/2026)</span>, com <b>100% dentro da validade</b> <span class="fonte">(dados/validade.json, gerado em 14/12/2026)</span>. Desses, <b>3.690 são NÃO DIZ</b> — 56,4% do banco: a fonte oficial foi conferida e não responde. Desde a carta nº 1, de 11 de dezembro, o banco cresceu 295 fatos e o NÃO DIZ cresceu junto. É assim que tem que ser.</p>',
  '<p>The verified-fact bank reached <b id="nFatosTxt">6,545 facts</b> <span class="fonte">(dados/metricas.json · Dec 14, 2026)</span>, with <b>100% inside their validity window</b> <span class="fonte">(dados/validade.json, generated Dec 14, 2026)</span>. Of those, <b>3,690 are DOESN\'T SAY</b> — 56.4% of the bank: the official source was checked and does not answer. Since Letter No. 1, on December 11, the bank grew by 295 facts and DOESN\'T SAY grew with it. That is how it should be.</p>',
  '<p>証明済みの事実の銀行は<b id="nFatosTxt">6,545件</b>に達しました<span class="fonte">（dados/metricas.json · 2026年12月14日）</span>。その<b>100%が有効期限内</b>です<span class="fonte">（dados/validade.json、2026年12月14日生成）</span>。うち<b>3,690件が「言っていない」</b>で、銀行の56.4%です。公式の出典を確かめても、答えていないのです。12月11日の第1号から、銀行は295件増え、「言っていない」も一緒に増えました。それでいいのです。</p>'),
 ('<div class="num"><div class="v" id="nFatos">6.545</div><div class="r">fatos verificados no banco</div><div class="f">dados/metricas.json · 14/12/2026</div></div>',
  '<div class="num"><div class="v" id="nFatos">6,545</div><div class="r">verified facts in the bank</div><div class="f">dados/metricas.json · Dec 14, 2026</div></div>',
  '<div class="num"><div class="v" id="nFatos">6,545</div><div class="r">銀行の証明済みの事実</div><div class="f">dados/metricas.json · 2026年12月14日</div></div>'),
 ('<div class="num"><div class="v" id="nEstacoes">809<small> / 1.234</small></div><div class="r">estações de estrada montadas</div><div class="f">diretorio/resumo.json · lido em 15/12/2026</div></div>',
  '<div class="num"><div class="v" id="nEstacoes">809<small> / 1,234</small></div><div class="r">road stations assembled</div><div class="f">diretorio/resumo.json · read on Dec 15, 2026</div></div>',
  '<div class="num"><div class="v" id="nEstacoes">809<small> / 1,234</small></div><div class="r">組み立て済みの道の駅</div><div class="f">diretorio/resumo.json · 2026年12月15日に確認</div></div>'),
 ('<div class="num"><div class="v">118<small> / 125</small></div><div class="r">banhos com ficha lida — não mudou desde 11/12</div><div class="f">diretorio/banhos.html · lido em 15/12/2026</div></div>',
  '<div class="num"><div class="v">118<small> / 125</small></div><div class="r">baths with a read file — unchanged since Dec 11</div><div class="f">diretorio/banhos.html · read on Dec 15, 2026</div></div>',
  '<div class="num"><div class="v">118<small> / 125</small></div><div class="r">読んだお風呂のファイル — 12月11日から変わらず</div><div class="f">diretorio/banhos.html · 2026年12月15日に確認</div></div>'),
 ('<div class="num"><div class="v">14<small> / 14</small></div><div class="r">cafés com chuveiro lidos — não mudou desde 11/12</div><div class="f">diretorio/banhos.html · lido em 15/12/2026</div></div>',
  '<div class="num"><div class="v">14<small> / 14</small></div><div class="r">shower cafés read — unchanged since Dec 11</div><div class="f">diretorio/banhos.html · read on Dec 15, 2026</div></div>',
  '<div class="num"><div class="v">14<small> / 14</small></div><div class="r">読んだシャワー付きカフェ — 12月11日から変わらず</div><div class="f">diretorio/banhos.html · 2026年12月15日に確認</div></div>'),
 ('<div class="num"><div class="v" id="nNaoDiz">3.690</div><div class="r">fatos NÃO DIZ (56,4% do banco)</div><div class="f">dados/metricas.json · 14/12/2026</div></div>',
  '<div class="num"><div class="v" id="nNaoDiz">3,690</div><div class="r">DOESN\'T SAY facts (56.4% of the bank)</div><div class="f">dados/metricas.json · Dec 14, 2026</div></div>',
  '<div class="num"><div class="v" id="nNaoDiz">3,690</div><div class="r">「言っていない」事実（銀行の56.4%）</div><div class="f">dados/metricas.json · 2026年12月14日</div></div>'),
 ('<div class="vivo" id="vivo"><i></i><span id="vivoTxt">Números impressos na carta em 15/12/2026 — tentando conferir ao vivo nos arquivos da casa…</span></div>',
  '<div class="vivo" id="vivo"><i></i><span id="vivoTxt">Numbers printed in the letter on Dec 15, 2026 — trying to check them live in the house files…</span></div>',
  '<div class="vivo" id="vivo"><i></i><span id="vivoTxt">2026年12月15日に手紙へ印刷された数字です。家のファイルで生の確認を試しています…</span></div>'),
 ('<h3>A cesta, com coleta nova</h3>',
  '<h3>The basket, with a fresh collection</h3>',
  '<h3>買い物かご、新しい収集で</h3>'),
 ('<p>O arroz de 5&nbsp;kg fechou a semana de 30 de novembro a 6 de dezembro a <b id="nArroz">¥2.704</b> na média nacional <span class="fonte">(MAFF KSP-POS, via indice-vida.json · coletado em 14/12/2026)</span> — caiu ¥36 desde a coleta da carta nº 1. A gasolina em Saitama marcou <b id="nGasolina">¥166,9/L</b> no levantamento de 7 de dezembro <span class="fonte">(ANRE, via indice-vida.json · coletado em 14/12/2026)</span> — subiu ¥2,4/L. O índice da cesta da casa está em <b id="nCesta">100,5</b> <span class="fonte">(indice-vida.json · 14/12/2026)</span>: arroz mais barato, gasolina mais cara, cesta um fio acima dos 100 da primeira coleta.</p>',
  '<p>The 5&nbsp;kg bag of rice closed the week of November 30 to December 6 at <b id="nArroz">¥2,704</b> on the national average <span class="fonte">(MAFF KSP-POS, via indice-vida.json · collected Dec 14, 2026)</span> — down ¥36 since Letter No. 1\'s collection. Gasoline in Saitama stood at <b id="nGasolina">¥166.9/L</b> in the December 7 survey <span class="fonte">(ANRE, via indice-vida.json · collected Dec 14, 2026)</span> — up ¥2.4/L. The house basket index is at <b id="nCesta">100.5</b> <span class="fonte">(indice-vida.json · Dec 14, 2026)</span>: cheaper rice, dearer gasoline, the basket a hair above the 100 of the first collection.</p>',
  '<p>米5kgは11月30日から12月6日の週、全国平均で<b id="nArroz">¥2,704</b>でした<span class="fonte">（農林水産省KSP-POS、indice-vida.json経由 · 2026年12月14日収集）</span>。第1号の収集から¥36下がりました。埼玉のガソリンは12月7日の調査で<b id="nGasolina">¥166.9/L</b><span class="fonte">（資源エネルギー庁、indice-vida.json経由 · 2026年12月14日収集）</span>で、¥2.4/L上がりました。家の買い物かご指数は<b id="nCesta">100.5</b><span class="fonte">（indice-vida.json · 2026年12月14日）</span>。米は安く、ガソリンは高く、かごは最初の収集の100を少し上回っています。</p>'),
 ('<h3>A casa em três linhas</h3>',
  '<h3>The house in three lines</h3>',
  '<h3>家を3行で</h3>'),
 ('<p>WeatherFit refeita: diz a que horas chove, com sensação térmica decidindo, localização visível e idade da leitura escrita. SEO e GEO feitos nas 77 páginas em português, inglês e japonês: citação por IA aberta, treino fechado. E esta carta, atrasada e declarando — com um vigia novo, abaixo, para a promessa vencida não ficar no ar em silêncio outra vez. <span class="fonte">(registro da casa · 13 a 15/12/2026)</span></p>',
  '<p>WeatherFit rebuilt: it says at what hour it rains, with feels-like temperature deciding, visible location and the age of the reading written out. SEO and GEO done across the 77 pages in Portuguese, English and Japanese: AI citation open, AI training closed. And this letter, late and declaring it — with a new watchdog, below, so an expired promise never sits on the page in silence again. <span class="fonte">(house record · Dec 13–15, 2026)</span></p>',
  '<p>WeatherFitを作り直しました。何時に雨が降るか言い、体感温度で判断し、場所が見え、読み取りの古さも書かれています。ポルトガル語・英語・日本語の77ページにSEOとGEOを実施：AIによる引用は開き、学習は閉じました。そしてこの手紙。遅れて、それを宣言して。下に新しい見張りもつけました。期限切れの約束が、黙ってページに残らないように。<span class="fonte">（家の記録 · 2026年12月13〜15日）</span></p>'),
 ('<h3>Para a próxima carta — e o vigia da promessa</h3>',
  '<h3>For the next letter — and the promise watchdog</h3>',
  '<h3>次の手紙へ — そして約束の見張り</h3>'),
 ('<p>Domingo, 20 de dezembro, às 9h de Tóquio, sai a carta nº 3 — notícias da semana, um número curioso e os números da casa daquele dia. Desta vez há um vigia: um robô confere todo dia se a data prometida nesta página já passou sem carta nova; se passar, ele acusa em vez de deixar a promessa vencida no ar. Se atrasar de novo, a carta diz que atrasou. É esse o combinado, agora com mecanismo.</p>',
  "<p>On Sunday, December 20, at 9:00 Tokyo time, Letter No. 3 comes out — the week's news, one curious number and the house's numbers from that day. This time there is a watchdog: a robot checks every day whether the date promised on this page has passed without a new letter; if it has, it raises the alarm instead of leaving the expired promise on the page. If we are late again, the letter will say it was late. That is the deal, now with a mechanism behind it.</p>",
  '<p>12月20日（日）9時（東京）に第3号が出ます。その週のニュース、気になる数字1つ、その日の家の数字です。今度は見張りがいます。ロボットが毎日、このページで約束した日が新しい手紙なしに過ぎていないか確かめます。過ぎていれば、期限切れの約束をページに残さず、知らせます。また遅れたら、手紙は遅れたと言います。それが約束です。今度は仕組みつきで。</p>'),
 ('<p>Boa leitura — e obrigado por esperar dois dias a mais.</p>',
  '<p>Happy reading — and thank you for waiting two extra days.</p>',
  '<p>よい読書を。2日余分に待ってくれて、ありがとうございます。</p>'),
 ('— a casa Againdex,<br>escrita com fontes e datas, conferidas uma a uma.',
  '— house AGAINDEX,<br>written with sources and dates, checked one by one.',
  '— AGAINDEXの家より。<br>出典と日付つきで、一つずつ確かめて書きました。'),
 # carta nº 1 nativa EN/JP (arquivo, mesmos números e datas de 11/12/2026)
 ('<div class="casa">AGAINDEX · CARTA DE DOMINGO</div>',
  '<div class="casa">AGAINDEX · SUNDAY LETTER</div>',
  '<div class="casa">AGAINDEX · 日曜の手紙</div>'),
 ('<h2>Prezado leitor,<br>a casa cresceu esta semana</h2>',
  '<h2>Dear reader,<br>the house grew this week</h2>',
  '<h2>読者のみなさまへ。<br>今週、家は大きくなりました</h2>'),
 ('<div class="data">Edição de abertura · 11 de dezembro de 2026 · números conferidos hoje nos arquivos da casa</div>',
  '<div class="data">Opening edition · December 11, 2026 · numbers checked today in the house files</div>',
  '<div class="data">創刊号 · 2026年12月11日 · 数字は今日、家のファイルで確認</div>'),
 ('<p>Esta é a primeira carta. Ela nasce numa sexta porque a sala abriu hoje — mas o ritual é de domingo: uma vez por semana, a casa para, conta o que fez e escreve. Sem enfeite e sem número de memória: tudo abaixo foi lido hoje dos arquivos que os robôs da casa publicam, e cada número diz de onde veio.</p>',
  '<p>This is the first letter. It is born on a Friday because the room opened today — but the ritual is Sunday: once a week, the house stops, tells what it did and writes. No decoration and no number from memory: everything below was read today from the files the house robots publish, and each number says where it came from.</p>',
  '<p>これは最初の手紙です。部屋が今日開いたので金曜日に生まれましたが、儀式は日曜日です。週に一度、家は止まって、何をしたか語り、手紙を書きます。飾りはなく、記憶からの数字もありません。下のすべては今日、家のロボットが公開するファイルから読んだもので、どの数字も出どころを言っています。</p>'),
 ('<p>O banco de fatos verificados chegou a <b id="nFatosTxt-1">6.250 fatos</b> <span class="fonte">(dados/metricas.json · 11/12/2026)</span>, e <b>100% deles estão dentro da validade</b> <span class="fonte">(dados/validade.json · 11/12/2026)</span> — nenhum fato vencido esperando releitura. Desses, <b>3.492 são NÃO DIZ</b>: lugares onde a fonte oficial foi conferida e simplesmente não responde. É mais da metade do banco, e é de propósito — a casa prefere admitir o silêncio da fonte a inventar uma resposta bonita.</p>',
  '<p>The verified-fact bank reached <b id="nFatosTxt-1">6,250 facts</b> <span class="fonte">(dados/metricas.json · Dec 11, 2026)</span>, and <b>100% of them are inside their validity window</b> <span class="fonte">(dados/validade.json · Dec 11, 2026)</span> — no expired fact waiting to be re-read. Of those, <b>3,492 are DOESN\'T SAY</b>: places where the official source was checked and simply does not answer. That is more than half the bank, and it is on purpose — the house prefers admitting the source\'s silence to inventing a pretty answer.</p>',
  '<p>証明済みの事実の銀行は<b id="nFatosTxt-1">6,250件</b>に達しました<span class="fonte">（dados/metricas.json · 2026年12月11日）</span>。その<b>100%が有効期限内</b>です<span class="fonte">（dados/validade.json · 2026年12月11日）</span>。期限切れで読み直しを待つ事実はありません。うち<b>3,492件が「言っていない」</b>です。公式の出典を確かめても、ただ答えていない場所です。銀行の半分以上で、それは意図的です。家は、きれいな答えを作るより、出典の沈黙を認めるほうを選びます。</p>'),
 ('<h3>A semana em números</h3>','<h3>The week in numbers</h3>','<h3>数字で見る今週</h3>'),
 ('<div class="num"><div class="v" id="nFatos-1">6.250</div><div class="r">fatos verificados no banco</div><div class="f">dados/metricas.json · 11/12/2026</div></div>',
  '<div class="num"><div class="v" id="nFatos-1">6,250</div><div class="r">verified facts in the bank</div><div class="f">dados/metricas.json · Dec 11, 2026</div></div>',
  '<div class="num"><div class="v" id="nFatos-1">6,250</div><div class="r">銀行の証明済みの事実</div><div class="f">dados/metricas.json · 2026年12月11日</div></div>'),
 ('<div class="num"><div class="v" id="nEstacoes-1">771<small> / 1.234</small></div><div class="r">estações de estrada montadas</div><div class="f">diretorio/resumo.json · registro nacional</div></div>',
  '<div class="num"><div class="v" id="nEstacoes-1">771<small> / 1,234</small></div><div class="r">road stations assembled</div><div class="f">diretorio/resumo.json · national registry</div></div>',
  '<div class="num"><div class="v" id="nEstacoes-1">771<small> / 1,234</small></div><div class="r">組み立て済みの道の駅</div><div class="f">diretorio/resumo.json · 全国の登録</div></div>'),
 ('<div class="num"><div class="v">118<small> / 125</small></div><div class="r">banhos com ficha lida</div><div class="f">diretorio/banhos.html · hoje</div></div>',
  '<div class="num"><div class="v">118<small> / 125</small></div><div class="r">baths with a read file</div><div class="f">diretorio/banhos.html · today</div></div>',
  '<div class="num"><div class="v">118<small> / 125</small></div><div class="r">読んだお風呂のファイル</div><div class="f">diretorio/banhos.html · 今日</div></div>'),
 ('<div class="num"><div class="v">14<small> / 14</small></div><div class="r">cafés com chuveiro lidos</div><div class="f">diretorio/banhos.html · hoje</div></div>',
  '<div class="num"><div class="v">14<small> / 14</small></div><div class="r">shower cafés read</div><div class="f">diretorio/banhos.html · today</div></div>',
  '<div class="num"><div class="v">14<small> / 14</small></div><div class="r">読んだシャワー付きカフェ</div><div class="f">diretorio/banhos.html · 今日</div></div>'),
 ('<div class="num"><div class="v" id="nNaoDiz-1">3.492</div><div class="r">fatos NÃO DIZ (55,9% do banco)</div><div class="f">dados/metricas.json · 11/12/2026</div></div>',
  '<div class="num"><div class="v" id="nNaoDiz-1">3,492</div><div class="r">DOESN\'T SAY facts (55.9% of the bank)</div><div class="f">dados/metricas.json · Dec 11, 2026</div></div>',
  '<div class="num"><div class="v" id="nNaoDiz-1">3,492</div><div class="r">「言っていない」事実（銀行の55.9%）</div><div class="f">dados/metricas.json · 2026年12月11日</div></div>'),
 ('<div class="num"><div class="v">300</div><div class="r">perguntas da prova Japan Ground Truth (leva v2)</div><div class="f">dados/benchmark-v2-resumo.json · 11/12/2026</div></div>',
  '<div class="num"><div class="v">300</div><div class="r">Japan Ground Truth exam questions (batch v2)</div><div class="f">dados/benchmark-v2-resumo.json · Dec 11, 2026</div></div>',
  '<div class="num"><div class="v">300</div><div class="r">Japan Ground Truth試験の問題（第2版）</div><div class="f">dados/benchmark-v2-resumo.json · 2026年12月11日</div></div>'),
 ('<span id="vivoTxt-1">Números impressos na carta em 11/12/2026 — tentando conferir ao vivo nos arquivos da casa…</span>',
  '<span id="vivoTxt-1">Numbers printed in the letter on Dec 11, 2026 — trying to check them live in the house files…</span>',
  '<span id="vivoTxt-1">2026年12月11日に手紙へ印刷された数字です。家のファイルで生の確認を試しています…</span>'),
 ('<h3>O que mudou</h3>','<h3>What changed</h3>','<h3>何が変わったか</h3>'),
 ('<p>A prova que mede se as IAs inventam sobre o Japão ganhou uma <b>leva nova de 300 perguntas</b>, nascida direto no cofre privado — a leva anterior tinha sido publicada e, por isso, foi aposentada como queimada. O resumo público mostra só as contagens: 120 de política de lugares, 80 de preços com data, 60 de fatos de estações e 40 armadilhas deliberadas de “a fonte não diz” <span class="fonte">(dados/benchmark-v2-resumo.json)</span>.</p>',
  '<p>The exam that measures whether AIs invent things about Japan gained a <b>new batch of 300 questions</b>, born straight into the private vault — the previous batch had been published and was therefore retired as burned. The public summary shows only the counts: 120 on place policies, 80 on dated prices, 60 on station facts and 40 deliberate “the source does not say” traps <span class="fonte">(dados/benchmark-v2-resumo.json)</span>.</p>',
  '<p>AIが日本について作り話をするかどうかを測る試験に、<b>新しい300問</b>が加わりました。非公開の金庫の中で生まれた問題です。前の問題は公開されていたため、焼けたものとして引退しました。公開の要約には数だけが出ます。場所のルール120問、日付つき価格80問、道の駅の事実60問、そして意図的な「出典は言っていない」の罠40問です<span class="fonte">（dados/benchmark-v2-resumo.json）</span>。</p>'),
 ('<p>Também estreou o placar visual: modelos de IA diante de fotos reais de mercado, com gabarito confirmado por quem estava lá. O retrato de hoje, da corrida das 11h37: sem aviso, o melhor modelo acertou tudo o que respondeu — e inventou nas armadilhas. Com aviso para não chutar, inventou menos, mas pulou pergunta que sabia. <b>O aviso troca acerto por honestidade</b>, e medir os dois lados é o produto.</p>',
  '<p>The visual scoreboard also debuted: AI models facing real market photos, with an answer key confirmed by whoever was there. Today\'s picture, from the 11:37 run: unwarned, the best model got everything it answered right — and invented answers in the traps. Warned not to guess, it invented less, but skipped a question it knew. <b>The warning trades correctness for honesty</b>, and measuring both sides is the product.</p>',
  '<p>視覚スコアも始まりました。AIモデルが本当の市場の写真に向き合い、答えはそこにいた人が確認しています。今日11時37分の結果です。警告なしでは、いちばん良いモデルは答えたものすべてに正解し、罠では作り話をしました。推測しないよう警告すると、作り話は減りましたが、知っている問題を飛ばしました。<b>警告は正解と正直さを取り替えます。</b>両方を測ることが製品です。</p>'),
 ('aria-label="Destaque do placar visual"','aria-label="Visual scoreboard highlight"','aria-label="視覚スコアの要点"'),
 ('<span>gemini-3.5-flash-lite · <b>sem aviso</b></span><span><b>18/18</b> certas · <span class="inv">5 invenções</span></span>',
  '<span>gemini-3.5-flash-lite · <b>unwarned</b></span><span><b>18/18</b> correct · <span class="inv">5 inventions</span></span>',
  '<span>gemini-3.5-flash-lite · <b>警告なし</b></span><span><b>18/18</b> 正解 · <span class="inv">作り話5件</span></span>'),
 ('<span>gemini-3.5-flash-lite · <b>com aviso</b></span><span><b>12/18</b> certas · 4/5 abstenções certas · <span class="inv">1 invenção</span></span>',
  '<span>gemini-3.5-flash-lite · <b>warned</b></span><span><b>12/18</b> correct · 4/5 correct abstentions · <span class="inv">1 invention</span></span>',
  '<span>gemini-3.5-flash-lite · <b>警告あり</b></span><span><b>12/18</b> 正解 · 正しい棄権4/5 · <span class="inv">作り話1件</span></span>'),
 ('<span>Leva 01 — mercado · 9 fotos · 23 perguntas</span><span>corrida de 11/12/2026, 11h37 JST</span>',
  '<span>Batch 01 — market · 9 photos · 23 questions</span><span>run of Dec 11, 2026, 11:37 JST</span>',
  '<span>第01版 — 市場 · 写真9枚 · 23問</span><span>2026年12月11日11時37分（JST）の実行</span>'),
 ('Fonte: jvgt/placar.html · <a href="../../jvgt/placar.html">ver o placar inteiro →</a>',
  'Source: jvgt/placar.html · <a href="../../jvgt/placar.html">see the whole scoreboard →</a>',
  '出典：jvgt/placar.html · <a href="../../jvgt/placar.html">スコア全体を見る →</a>'),
 ('<h3>A cesta da semana</h3>','<h3>The week\'s basket</h3>','<h3>今週の買い物かご</h3>'),
 ('<p>O arroz de 5&nbsp;kg fechou a semana de 23 a 29 de novembro a <b id="nArroz-1">¥2.740</b> na média nacional <span class="fonte">(MAFF KSP-POS, via indice-vida.json · coletado em 07/12/2026)</span>. A gasolina em Saitama marcou <b id="nGasolina-1">¥164,5/L</b> no levantamento de 30 de novembro <span class="fonte">(ANRE, via indice-vida.json)</span>. O índice da cesta da casa está em <b id="nCesta-1">99,8</b> — um fio abaixo dos 100 da primeira coleta <span class="fonte">(indice-vida.json · 07/12/2026)</span>. Preço velho não vira manchete: quando a coleta nova chegar, a carta seguinte conta.</p>',
  '<p>The 5&nbsp;kg bag of rice closed the week of November 23 to 29 at <b id="nArroz-1">¥2,740</b> on the national average <span class="fonte">(MAFF KSP-POS, via indice-vida.json · collected Dec 7, 2026)</span>. Gasoline in Saitama stood at <b id="nGasolina-1">¥164.5/L</b> in the November 30 survey <span class="fonte">(ANRE, via indice-vida.json)</span>. The house basket index is at <b id="nCesta-1">99.8</b> — a hair below the 100 of the first collection <span class="fonte">(indice-vida.json · Dec 7, 2026)</span>. An old price does not become a headline: when the new collection arrives, the next letter will tell.</p>',
  '<p>米5kgは11月23日から29日の週、全国平均で<b id="nArroz-1">¥2,740</b>でした<span class="fonte">（農林水産省KSP-POS、indice-vida.json経由 · 2026年12月7日収集）</span>。埼玉のガソリンは11月30日の調査で<b id="nGasolina-1">¥164.5/L</b>でした<span class="fonte">（資源エネルギー庁、indice-vida.json経由）</span>。家の買い物かご指数は<b id="nCesta-1">99.8</b>で、最初の収集の100を少し下回っています<span class="fonte">（indice-vida.json · 2026年12月7日）</span>。古い価格を見出しにはしません。新しい収集が来たら、次の手紙が伝えます。</p>'),
 ('<h3>Para a próxima carta</h3>','<h3>For the next letter</h3>','<h3>次の手紙へ</h3>'),
 ('<p>Domingo, 13 de dezembro, às 9h de Tóquio, sai a carta nº 2 — com o que os robôs tiverem lido até lá: estações, banhos, fatos novos e o que tiver mudado na cesta. Se um número não mudar, a carta diz que não mudou. É esse o combinado.</p>',
  '<p>On Sunday, December 13, at 9:00 Tokyo time, Letter No. 2 comes out — with whatever the robots have read by then: stations, baths, new facts and whatever changed in the basket. If a number does not change, the letter says it did not change. That is the deal.</p>',
  '<p>12月13日（日）9時（東京）に第2号が出ます。その時までにロボットが読んだもの、道の駅、お風呂、新しい事実、買い物かごの変化を載せます。数字が変わらなければ、手紙は変わらなかったと言います。それが約束です。</p>'),
 ('<p>Boa leitura, e bom domingo — mesmo que hoje ainda seja sexta.</p>',
  '<p>Happy reading, and happy Sunday — even though today is still Friday.</p>',
  '<p>よい読書を。そして、よい日曜日を。今日はまだ金曜日ですが。</p>'),
 ('— a casa Againdex,<br>escrita pelos números que os robôs publicaram, conferidos um a um.',
  '— house AGAINDEX,<br>written from the numbers the robots published, checked one by one.',
  '— AGAINDEXの家より。<br>ロボットが公開した数字から、一つずつ確かめて書きました。'),

]

NOTA = {
 "en": ('<p lang="en" style="max-width:820px;margin:14px auto 0;padding:0 16px;'
        'font-size:13px;line-height:1.6;color:#6d6557;text-align:center">'
        'Edition No. 2 below is written natively in English. Edition No. 1, in the '
        'archive further down, was written in Portuguese on December 11, 2026 and '
        'stays exactly as written that day — a snapshot, numbers included.</p>'),
 "ja": ('<p lang="ja" style="max-width:820px;margin:14px auto 0;padding:0 16px;'
        'font-size:13px;line-height:1.6;color:#6d6557;text-align:center">'
        '下の第2号は日本語で書かれています。下のアーカイブにある第1号は2026年12月11日に'
        'ポルトガル語で書かれ、その日に書かれたまま、数字も含めて残っています。その日の写真です。</p>'),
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
        (f'href="../../pwa/carta-pt.webmanifest?v={pwa_salas.VERSAO_ICONE}"', f'href="../../../pwa/carta-{lang}.webmanifest?v={pwa_salas.VERSAO_ICONE}"'),
        ('href="../../icons/', 'href="../../../icons/'),
        ("register('../../sw.js',", "register('../../../sw.js',"),
        ('"../../dados/metricas.json"', '"../../../dados/metricas.json"'),
        ('"../../diretorio/resumo.json"', '"../../../diretorio/resumo.json"'),
        ('"../../indice-vida.json"', '"../../../indice-vida.json"'),
        ('href="../../jvgt/placar.html"', 'href="../placar/"'),
    ]:
        assert velho in html, velho
        html = html.replace(velho, novo)
    html = html.replace(
        'apple-mobile-web-app-title" content="Carta"',
        'apple-mobile-web-app-title" content="'
        + ("Sunday Letter" if lang == "en" else "日曜の手紙") + '"')
    if lang == "en":
        foot = ('<div class="agxfoot"><a href="../">Home</a><a href="../#salas">Rooms</a>'
                '<a href="./">Letter</a><a href="../cards/">Cards</a>'
                '<a href="../contador/">Count It</a><a href="../timer/">Time It</a>'
                '<a href="../../../diretorio/en/michi-no-eki.html">Stations</a>'
                '<a href="../../../diretorio/en/banhos.html">Baths</a>'
                '<a href="../placar/">Scoreboard</a>'
                '<a href="../../../empresa/">For companies</a></div>')
    else:
        foot = ('<div class="agxfoot"><a href="../">ホーム</a><a href="../#salas">部屋</a>'
                '<a href="./">手紙</a><a href="../cards/">カード</a>'
                '<a href="../contador/">COUNT IT</a><a href="../timer/">TIME IT</a>'
                '<a href="../../../diretorio/ja/michi-no-eki.html">道の駅</a>'
                '<a href="../../../diretorio/ja/banhos.html">お風呂</a>'
                '<a href="../placar/">スコア</a>'
                '<a href="../../../empresa/ja/">企業向け</a></div>')
    html, n = re.subn(r'<div class="agxfoot">.*?</div>', foot, html, count=1, flags=re.S)
    assert n == 1
    html = html.replace("</head>",
                        '<meta name="agx-build" content="2026-12-15-carta">\n</head>', 1)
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
