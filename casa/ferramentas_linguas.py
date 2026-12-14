#!/usr/bin/env python3
"""COUNT IT e TIME IT nativos EN/JP a partir da mesma fonte PT.

Dado/função idênticos nas três línguas; só a moldura escrita é nativa
por língua (rascunho de olho gratuito da frota, revisado — 12/12/2026).
Uso: python3 casa/ferramentas_linguas.py [--check]
--check falha se a fonte PT mudou sem regenerar (vigia de versão velha).
"""
import hashlib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import menu as _menu

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESTADO = os.path.join(RAIZ, "casa", "ferramentas-linguas-estado.json")
SALAS = {"contador": "casa/contador/index.html", "timer": "casa/timer/index.html"}

NAV = {
 "en": ('<nav class="agxnav" aria-label="AGAINDEX navigation"><span class="linha1">'
        '<a class="agxlogo" href="../">AGAINDEX</a>'
        '<span class="agxlang"><a href="../../contador/">PT</a>'
        '<a href="./" aria-current="true">EN</a><a href="../../ja/contador/">日本語</a></span></span>'
        '<span class="agxlinks"><a href="../">Home</a><a href="../#salas">Rooms</a>'
        '<a href="../cards/">Cards</a><a href="../contador/"{cur_c}>Count It</a>'
        '<a href="../timer/"{cur_t}>Time It</a>'
        '<a href="../../../diretorio/en/michi-no-eki.html">Stations</a>'
        '<a href="../../../diretorio/en/banhos.html">Baths</a>'
        '<a href="../placar/">Scoreboard</a>'
        '<a class="agxemp" href="../../../empresa/" title="For companies">Companies ↗</a></span></nav>'),
 "ja": ('<nav class="agxnav" aria-label="AGAINDEX ナビゲーション"><span class="linha1">'
        '<a class="agxlogo" href="../">AGAINDEX</a>'
        '<span class="agxlang"><a href="../../contador/">PT</a>'
        '<a href="../../en/contador/">EN</a><a href="./" aria-current="true">日本語</a></span></span>'
        '<span class="agxlinks"><a href="../">ホーム</a><a href="../#salas">部屋</a>'
        '<a href="../cards/">カード</a><a href="../contador/"{cur_c}>COUNT IT</a>'
        '<a href="../timer/"{cur_t}>TIME IT</a>'
        '<a href="../../../diretorio/ja/michi-no-eki.html">道の駅</a>'
        '<a href="../../../diretorio/ja/banhos.html">お風呂</a>'
        '<a href="../placar/">スコア</a>'
        '<a class="agxemp" href="../../../empresa/ja/" title="企業向け">企業向け ↗</a></span></nav>'),
}
FOOT = {
 "en": ('<div class="agxfoot"><a href="../">Home</a><a href="../#salas">Rooms</a>'
        '<a href="../cards/">Cards</a><a href="../contador/">Count It</a>'
        '<a href="../timer/">Time It</a>'
        '<a href="../../../diretorio/en/michi-no-eki.html">Stations</a>'
        '<a href="../../../diretorio/en/banhos.html">Baths</a>'
        '<a href="../placar/">Scoreboard</a>'
        '<a href="../../../empresa/">For companies</a>'
        '<a href="../../../empresa/terms.html">Terms</a>'
        '<a href="../../../empresa/privacy.html">Privacy</a>'
        '<a href="../../../empresa/legal.html">Legal</a></div>'),
 "ja": ('<div class="agxfoot"><a href="../">ホーム</a><a href="../#salas">部屋</a>'
        '<a href="../cards/">カード</a><a href="../contador/">COUNT IT</a>'
        '<a href="../timer/">TIME IT</a>'
        '<a href="../../../diretorio/ja/michi-no-eki.html">道の駅</a>'
        '<a href="../../../diretorio/ja/banhos.html">お風呂</a>'
        '<a href="../placar/">スコア</a>'
        '<a href="../../../empresa/ja/">企業向け</a>'
        '<a href="../../../empresa/ja/terms.html">規約</a>'
        '<a href="../../../empresa/ja/privacy.html">プライバシー</a>'
        '<a href="../../../empresa/ja/legal.html">法務</a></div>'),
}

# moldura nativa: (texto PT exato, EN, JP)
CONTADOR = [
 ('<html lang="pt-BR">', '<html lang="en">', '<html lang="ja">'),
 ('<title>Contador de caracteres — COUNT IT · AGAINDEX</title>',
  '<title>Character counter — COUNT IT · AGAINDEX</title>',
  '<title>文字数カウンター — COUNT IT · AGAINDEX</title>'),
 ('content="Conte caracteres, palavras e tempo de leitura ao vivo, com os limites famosos medidos na hora. Tudo no seu aparelho, nada sai daqui."',
  'content="Count characters, words and reading time live, measured against the famous limits. Everything stays on your device."',
  'content="文字数・単語数・読了時間をその場でカウント。有名な上限と比べられます。すべて端末の中で完結します。"'),
 ('AGAINDEX · FERRAMENTA', 'AGAINDEX · TOOL', 'AGAINDEX · ツール'),
 ('Cole ou digite. A contagem acontece ao vivo, no seu aparelho — nada do que você escreve sai daqui. Toque num limite pra ele virar a régua do número grande.',
  'Type or paste — the count happens live, right on your device, and nothing you write leaves it. Tap any limit to make it the ruler for the big number.',
  '入力しても、貼り付けても、その場で数えます。書いたものが端末の外に出ることはありません。上限をタップすると、大きな数字の基準になります。'),
 ('>CARACTERES<', '>CHARACTERS<', '>文字数<'),
 ('placeholder="Escreva aqui… o número grande conta junto." aria-label="Texto para contar"',
  'placeholder="Write here… the big number counts along." aria-label="Text to count"',
  'placeholder="ここに書いてください…大きな数字が一緒に数えます。" aria-label="数えるテキスト"'),
 ('>Copiar texto<', '>Copy text<', '>テキストをコピー<'),
 ('>Limpar<', '>Clear<', '>クリア<'),
 ('>Texto de exemplo<', '>Sample text<', '>サンプル文<'),
 ('↩ Desfazer', '↩ Undo', '↩ 元に戻す'),
 ('LIMITES FAMOSOS — TOQUE PRA USAR COMO RÉGUA', 'FAMOUS LIMITS — TAP TO USE AS YOUR RULER', '有名な上限 — タップで基準に'),
 ('O TEXTO POR DENTRO', 'INSIDE THE TEXT', 'テキストの中身'),
 ('>Palavras<', '>Words<', '>単語<'),
 ('>Frases<', '>Sentences<', '>文<'),
 ('>Parágrafos<', '>Paragraphs<', '>段落<'),
 ('>Tempo de leitura<', '>Reading time<', '>読了時間<'),
 ('>Sem espaços<', '>No spaces<', '>空白なし<'),
 ('>Letras por palavra<', '>Letters per word<', '>1単語あたりの文字<'),
 ('>Palavra mais repetida<', '>Most repeated word<', '>いちばん多い単語<'),
 ('Leitura estimada a 200 palavras por minuto; texto em japonês, a 400 caracteres por minuto, com palavras separadas pelo segmentador do aparelho. Cada limite mostra a condição e a fonte; com a régua escolhida, o número grande conta do jeito daquela plataforma.',
  'Reading time assumes 200 words a minute; Japanese text, 400 characters a minute, with words split by your device’s segmenter. Every limit shows its condition and source; with a ruler picked, the big number counts the way that platform counts.',
  '読了時間は1分200語、日本語の文章は1分400文字で計算し、単語は端末のセグメンターで分けます。各上限には条件と出典を表示。基準を選ぶと、大きな数字はそのプラットフォームの数え方になります。'),
 ('{nome:"Post no X / Twitter",sub:"conta grátis · Premium até 25.000",nota:"Japonês e emoji valem 2; link vale 23. Fonte: X, conferido 13/12/2026.",max:280,modo:"x"}',
  '{nome:"Post on X / Twitter",sub:"free account · Premium up to 25,000",nota:"Japanese and emoji count double; a link counts 23. Source: X, checked Dec 13, 2026.",max:280,modo:"x"}',
  '{nome:"X / Twitter の投稿",sub:"無料アカウント · Premiumは25,000まで",nota:"日本語と絵文字は2文字分、リンクは23文字分。出典：X、2026/12/13確認。",max:280,modo:"x"}'),
 ('{nome:"SMS",sub:"alfabeto básico 160 · com emoji ou japonês, 70",nota:"Padrão GSM/UCS-2, conferido 13/12/2026. A régua troca sozinha.",max:160,modo:"sms"}',
  '{nome:"SMS",sub:"basic alphabet 160 · with emoji or Japanese, 70",nota:"GSM/UCS-2 standard, checked Dec 13, 2026. The ruler switches by itself.",max:160,modo:"sms"}',
  '{nome:"SMS",sub:"基本アルファベット160 · 絵文字や日本語で70",nota:"GSM/UCS-2規格、2026/12/13確認。基準は自動で切り替わります。",max:160,modo:"sms"}'),
 ('{nome:"Título de vídeo",sub:"YouTube",nota:"Fonte: ajuda oficial do Google, conferido 13/12/2026.",max:100}',
  '{nome:"Video title",sub:"YouTube",nota:"Source: Google’s official help, checked Dec 13, 2026.",max:100}',
  '{nome:"動画タイトル",sub:"YouTube",nota:"出典：Google公式ヘルプ、2026/12/13確認。",max:100}'),
 ('{nome:"Bio do Instagram",sub:"quem você é, em 150",nota:"Fonte: ajuda oficial do Instagram, conferido 13/12/2026.",max:150}',
  '{nome:"Instagram bio",sub:"who you are, in 150",nota:"Source: Instagram’s official help, checked Dec 13, 2026.",max:150}',
  '{nome:"Instagram のプロフィール",sub:"150文字で自己紹介",nota:"出典：Instagram公式ヘルプ、2026/12/13確認。",max:150}'),
 ('{nome:"Legenda do Instagram",sub:"dá pra escrever um conto",nota:"Fonte: documentação da Meta, conferido 13/12/2026.",max:2200}',
  '{nome:"Instagram caption",sub:"room for a short story",nota:"Source: Meta’s developer docs, checked Dec 13, 2026.",max:2200}',
  '{nome:"Instagram のキャプション",sub:"短編が書ける長さ",nota:"出典：Meta開発者ドキュメント、2026/12/13確認。",max:2200}'),
 ('{nome:"Post no Threads",sub:"500 · anexo de texto até 10.000",nota:"Emoji pesa mais na contagem deles. Fonte: Meta, conferido 13/12/2026.",max:500,modo:"threads"}',
  '{nome:"Threads post",sub:"500 · text attachment up to 10,000",nota:"Emoji weigh more in their count. Source: Meta, checked Dec 13, 2026.",max:500,modo:"threads"}',
  '{nome:"Threads の投稿",sub:"500 · テキスト添付は10,000まで",nota:"絵文字は重めに数えられます。出典：Meta、2026/12/13確認。",max:500,modo:"threads"}'),
 ('{nome:"Mensagem no Discord",sub:"sem Nitro · com Nitro, 4.000",nota:"Fonte: suporte oficial do Discord, conferido 13/12/2026.",max:2000}',
  '{nome:"Discord message",sub:"without Nitro · with Nitro, 4,000",nota:"Source: Discord’s official support, checked Dec 13, 2026.",max:2000}',
  '{nome:"Discord のメッセージ",sub:"Nitroなし · Nitroありで4,000",nota:"出典：Discord公式サポート、2026/12/13確認。",max:2000}'),
 ('{nome:"Descrição de busca",sub:"costume ~160 — não é limite oficial",nota:"O Google declara não haver limite; corta conforme a tela. Conferido 13/12/2026.",max:160}',
  '{nome:"Search description",sub:"custom ~160 — not an official limit",nota:"Google states there is no limit; it trims by screen. Checked Dec 13, 2026.",max:160}',
  '{nome:"検索の説明文",sub:"慣習で約160 — 公式の上限ではありません",nota:"Googleは上限なしと明言。画面に合わせて切られます。2026/12/13確認。",max:160}'),
 ('>RÉGUA<', '>RULER<', '>基準<'),
 ('"pt-BR"', '"en-US"', '"ja-JP"'),
 ('rot.textContent="DE "+fmt(cp.max)+" · "+L.nome.toUpperCase();',
  'rot.textContent="OF "+fmt(cp.max)+" · "+L.nome.toUpperCase();',
  'rot.textContent=fmt(cp.max)+"文字中 · "+L.nome;'),
 ('restam.innerHTML=resta>=0?"restam <b>"+fmt(resta)+"</b>":"passou <b>"+fmt(-resta)+"</b> do limite";',
  'restam.innerHTML=resta>=0?"<b>"+fmt(resta)+"</b> left":"<b>"+fmt(-resta)+"</b> over the limit";',
  'restam.innerHTML=resta>=0?"あと <b>"+fmt(resta)+"</b> 文字":"上限を <b>"+fmt(-resta)+"</b> 文字オーバー";'),
 ('rot.textContent="CARACTERES";', 'rot.textContent="CHARACTERS";', 'rot.textContent="文字数";'),
 ('restam.innerHTML="passou dos <b>280</b> do X — toque num limite pra usar de régua";',
  'restam.innerHTML="past X’s <b>280</b> — tap a limit to use it as your ruler";',
  'restam.innerHTML="Xの<b>280</b>文字を超えています — 上限をタップして基準に";'),
 ('.toFixed(1).replace(".",",")', '.toFixed(1)', '.toFixed(1)'),
 ('ta.value="A casa Againdex verifica fatos do Japão um por um: cada lugar com veredito, fonte e data. Quando a fonte não diz, a ficha diz NÃO DIZ — porque inventar é fácil, difícil é provar.";',
  'ta.value="The Againdex house checks facts about Japan one by one: every place with a verdict, a source and a date. When the source doesn’t say, the file says NOT STATED — inventing is easy; proving is the hard part.";',
  'ta.value="Againdexの家は、日本の事実をひとつずつ確かめます。どの場所にも判定と出典と日付があります。出典に書かれていなければ、カードは「記載なし」と言います。作り話は簡単、証明は難しいからです。";'),
 ('b.textContent="Copiado ✓"', 'b.textContent="Copied ✓"', 'b.textContent="コピーしました ✓"'),
 ('b.textContent="Copiar texto"', 'b.textContent="Copy text"', 'b.textContent="テキストをコピー"'),
]

TIMER = [
 ('<html lang="pt-BR">', '<html lang="en">', '<html lang="ja">'),
 ('content="Temporizador e método Pomodoro completo: foco, pausas, tomates do dia, tarefa atual e interrupções anotadas. Tudo guardado só no seu aparelho."',
  'content="A timer and the full Pomodoro method: focus, breaks, today’s tomatoes, current task and noted interruptions. Everything stays on your device."',
  'content="タイマーとポモドーロ・テクニック全部入り。集中・休憩・今日のトマト・今のタスク・割り込みメモ。すべて端末の中だけに保存されます。"'),
 ('AGAINDEX · FERRAMENTA', 'AGAINDEX · TOOL', 'AGAINDEX · ツール'),
 ('aria-label="Modo"', 'aria-label="Mode"', 'aria-label="モード"'),
 ('>Temporizador<', '>Timer<', '>タイマー<'),
 ('aria-label="Tempo restante"', 'aria-label="Time remaining"', 'aria-label="残り時間"'),
 ('>seu tempo<', '>your time<', '>あなたの時間<'),
 ('aria-label="Pomodoros do ciclo"', 'aria-label="Pomodoros in this cycle"', 'aria-label="このサイクルのポモドーロ"'),
 ('<span class="ou">ou seu tempo:</span>', '<span class="ou">or your own time:</span>', '<span class="ou">または自分の時間：</span>'),
 ('aria-label="Minutos"', 'aria-label="Minutes"', 'aria-label="分"'),
 ('aria-label="Segundos"', 'aria-label="Seconds"', 'aria-label="秒"'),
 ('>seg<', '>sec<', '>秒<'),
 ('<label for="tarefaAtual">Em que você está focando?</label>',
  '<label for="tarefaAtual">What are you focusing on?</label>',
  '<label for="tarefaAtual">何に集中していますか？</label>'),
 ('placeholder="ex.: estudar japonês, escrever o relatório…"',
  'placeholder="e.g. study Japanese, write the report…"',
  'placeholder="例：日本語の勉強、レポートを書く…"'),
 ('>🍅 hoje<', '>🍅 today<', '>🍅 今日<'),
 ('>🍅 nesta sessão<', '>🍅 this session<', '>🍅 このセッション<'),
 ('>interrupções hoje<', '>interruptions today<', '>今日の割り込み<'),
 ('✋ Registrar interrupção', '✋ Note an interruption', '✋ 割り込みを記録'),
 ('Pular fase →', 'Skip phase →', 'フェーズをスキップ →'),
 ('<h2>Ritmo do ciclo</h2>', '<h2>Cycle rhythm</h2>', '<h2>サイクルのリズム</h2>'),
 ('<label for="cfgFoco">Foco (min)</label>', '<label for="cfgFoco">Focus (min)</label>', '<label for="cfgFoco">集中（分）</label>'),
 ('<label for="cfgCurta">Pausa curta</label>', '<label for="cfgCurta">Short break</label>', '<label for="cfgCurta">短い休憩</label>'),
 ('<label for="cfgLonga">Pausa longa</label>', '<label for="cfgLonga">Long break</label>', '<label for="cfgLonga">長い休憩</label>'),
 ('<label for="cfgAte">🍅 até a longa</label>', '<label for="cfgAte">🍅 until the long one</label>', '<label for="cfgAte">長い休憩までの🍅</label>'),
 ('<h2>O método Pomodoro</h2>', '<h2>The Pomodoro method</h2>', '<h2>ポモドーロ・テクニック</h2>'),
 ('Criado por <b>Francesco Cirillo</b> no fim dos anos 1980 — o nome vem do timer de cozinha em formato de tomate que ele usava na universidade. A ideia é simples: em vez de brigar com uma tarefa enorme por horas, você trabalha em <b>blocos curtos de foco total</b>, separados por pausas de verdade.',
  'Francesco Cirillo came up with it in the late 1980s — the name is the tomato-shaped kitchen timer he used at university. The idea is simple: instead of wrestling one huge task for hours, you work in <b>short blocks of total focus</b>, split by real breaks.',
  '1980年代後半、フランチェスコ・シリルが大学生のときに考えました。名前の由来は、彼が使っていたトマト型のキッチンタイマー。考え方はシンプルです。大きな仕事と何時間も格闘する代わりに、<b>短い集中ブロック</b>と本当の休憩を繰り返します。'),
 ('O ciclo clássico: <b>25 minutos de foco</b> numa única tarefa, <b>5 de pausa curta</b>, e depois de <b>4 pomodoros</b>, uma <b>pausa longa de 15 a 30 minutos</b>. Durante o foco, só a tarefa existe. Se algo interromper — uma mensagem, uma ideia, alguém chamando — você <b>anota a interrupção e volta</b>, sem matar o pomodoro. É pra isso que serve o botão ✋ aqui em cima.',
  'The classic cycle: <b>25 minutes of focus</b> on a single task, <b>5 minutes of short break</b>, and after <b>4 pomodoros</b> a <b>long break of 15 to 30 minutes</b>. During focus, only the task exists. If something interrupts — a message, an idea, someone calling — you <b>note it down and come back</b>, without killing the pomodoro. That’s what the ✋ button above is for.',
  '基本のサイクルは、ひとつの仕事に<b>25分集中</b>して<b>5分休憩</b>、<b>4ポモドーロ</b>終わったら<b>15〜30分の長い休憩</b>。集中のあいだ、あるのはその仕事だけ。メッセージや思いつき、誰かの声で割り込まれたら、<b>メモして戻る</b>だけ。ポモドーロは殺しません。上の✋ボタンはそのためのものです。'),
 ('Por que funciona: o bloco curto torna começar fácil (“é só 25 minutos”), a pausa marcada protege o descanso sem culpa, e contar tomates transforma um dia difuso em progresso visível. Se um pomodoro é interrompido de verdade e abandonado, ele não conta — recomeça do zero, sem drama.',
  'Why it works: a short block makes starting easy (“it’s only 25 minutes”), a scheduled break protects your rest without guilt, and counting tomatoes turns a fuzzy day into visible progress. If a pomodoro is truly interrupted and abandoned, it doesn’t count — you start over, no drama.',
  '効く理由は三つ。短いブロックは始めるハードルを下げ（「たった25分」）、決まった休憩は罪悪感なしに休ませてくれて、トマトを数えるとぼんやりした一日が目に見える進み具合になります。本当に中断して投げ出したポモドーロは数えません。ドラマなしで、最初からやり直しです。'),
 ('>Começar · 10:00<', '>Start · 10:00<', '>スタート · 10:00<'),
 ('>Zerar<', '>Reset<', '>リセット<'),
 ('O alarme é gerado no seu aparelho, sem baixar nada. Enquanto conta, a tela fica acordada se o aparelho permitir. Se trocar de aba, o relógio continua certo — ele conta pelo horário real, não por batida.',
  'The alarm is made on your device, nothing to download. While it counts, the screen stays awake if your device allows it. Switch tabs and the clock stays right — it counts by real time, not by ticks.',
  'アラーム音は端末の中で作られます。ダウンロードは不要。カウント中は、端末が許せば画面が起きたままになります。タブを切り替えても時計はずれません。刻みではなく、実時間で数えているからです。'),
 ('{nome:"Ovo mole",detalhe:"gema cremosa",seg:6*60}',
  '{nome:"Soft egg",detalhe:"creamy yolk",seg:6*60}',
  '{nome:"半熟卵",detalhe:"黄身とろとろ",seg:6*60}'),
 ('{nome:"Ovo duro",detalhe:"gema firme",seg:10*60}',
  '{nome:"Hard egg",detalhe:"firm yolk",seg:10*60}',
  '{nome:"固ゆで卵",detalhe:"黄身しっかり",seg:10*60}'),
 ('{nome:"Chá",detalhe:"infusão calma",seg:3*60}',
  '{nome:"Tea",detalhe:"a calm steep",seg:3*60}',
  '{nome:"お茶",detalhe:"ゆっくり抽出",seg:3*60}'),
 ('{nome:"Foco",detalhe:"pomodoro",seg:25*60}',
  '{nome:"Focus",detalhe:"pomodoro",seg:25*60}',
  '{nome:"集中",detalhe:"ポモドーロ",seg:25*60}'),
 ('{nome:"Descanso",detalhe:"pausa do foco",seg:5*60}',
  '{nome:"Break",detalhe:"between focuses",seg:5*60}',
  '{nome:"休憩",detalhe:"集中のあいだに",seg:5*60}'),
 ('{nome:"Cochilo",detalhe:"power nap",seg:20*60}',
  '{nome:"Nap",detalhe:"power nap",seg:20*60}',
  '{nome:"仮眠",detalhe:"パワーナップ",seg:20*60}'),
 ('{nome:"Macarrão",detalhe:"al dente, confira o pacote",seg:9*60}',
  '{nome:"Pasta",detalhe:"al dente — check the packet",seg:9*60}',
  '{nome:"パスタ",detalhe:"アルデンテ、袋を確認",seg:9*60}'),
 ('{nome:"Alongar",detalhe:"mexa o corpo",seg:60}',
  '{nome:"Stretch",detalhe:"move your body",seg:60}',
  '{nome:"ストレッチ",detalhe:"体を動かす",seg:60}'),
 ('{nome:"Escovar os dentes",detalhe:"dois minutos, como manda o dentista",seg:2*60}',
  '{nome:"Brush your teeth",detalhe:"two minutes, dentist rules",seg:2*60}',
  '{nome:"歯みがき",detalhe:"歯医者さんの言う2分",seg:2*60}'),
 ('{nome:"Miojo",detalhe:"confira o pacote",seg:3*60}',
  '{nome:"Instant noodles",detalhe:"check the packet",seg:3*60}',
  '{nome:"カップ麺",detalhe:"袋を確認",seg:3*60}'),
 ('{nome:"Café coado",detalhe:"água passando devagar",seg:4*60}',
  '{nome:"Pour-over coffee",detalhe:"water passing slowly",seg:4*60}',
  '{nome:"ドリップコーヒー",detalhe:"お湯をゆっくり注ぐ",seg:4*60}'),
 ('{nome:"Banho rápido",detalhe:"entra, lava, sai",seg:5*60}',
  '{nome:"Quick shower",detalhe:"in, wash, out",seg:5*60}',
  '{nome:"さっとシャワー",detalhe:"入って、洗って、出る",seg:5*60}'),
 ('{nome:"Meditar",detalhe:"só respirar",seg:10*60}',
  '{nome:"Meditate",detalhe:"just breathe",seg:10*60}',
  '{nome:"瞑想",detalhe:"呼吸だけ",seg:10*60}'),
 ('{nome:"Volta da ISS",detalhe:"uma órbita da estação espacial, ~93 min",seg:93*60}',
  '{nome:"One ISS orbit",detalhe:"the space station circles Earth, ~93 min",seg:93*60}',
  '{nome:"ISS一周",detalhe:"宇宙ステーションが地球を一周、約93分",seg:93*60}'),
 ('estado.textContent="pronto — toque em Começar";',
  'estado.textContent="ready — tap Start";',
  'estado.textContent="準備OK — スタートをタップ";'),
 ('btnPrincipal.textContent="Começar · "+fmt(segundos);',
  'btnPrincipal.textContent="Start · "+fmt(segundos);',
  'btnPrincipal.textContent="スタート · "+fmt(segundos);'),
 ('escolher(tempoDosCampos(),"seu tempo",null);',
  'escolher(tempoDosCampos(),"your time",null);',
  'escolher(tempoDosCampos(),"あなたの時間",null);'),
 ('rotuloAtual||"tempo"', 'rotuloAtual||"time"', 'rotuloAtual||"時間"'),
 ('estado.textContent="acabou. "+(rotuloAtual?"("+rotuloAtual+")":"");',
  'estado.textContent="done. "+(rotuloAtual?"("+rotuloAtual+")":"");',
  'estado.textContent="おわり。"+(rotuloAtual?"（"+rotuloAtual+"）":"");'),
 ('btnPrincipal.textContent="De novo";', 'btnPrincipal.textContent="Again";', 'btnPrincipal.textContent="もう一度";'),
 ('new Notification("TIME IT — acabou",{body:rotuloAtual||"Seu tempo terminou."})',
  'new Notification("TIME IT — done",{body:rotuloAtual||"Your time is up."})',
  'new Notification("TIME IT — おわり",{body:rotuloAtual||"時間になりました。"})'),
 ('rotuloAtual="seu tempo";rotulo.textContent="seu tempo";',
  'rotuloAtual="your time";rotulo.textContent="your time";',
  'rotuloAtual="あなたの時間";rotulo.textContent="あなたの時間";'),
 ('btnPrincipal.textContent="Continuar";', 'btnPrincipal.textContent="Resume";', 'btnPrincipal.textContent="つづける";'),
 ('estado.textContent="pausado em "+fmt(restante);',
  'estado.textContent="paused at "+fmt(restante);',
  'estado.textContent=fmt(restante)+" で一時停止中";'),
 ('btnPrincipal.textContent="Pausar";', 'btnPrincipal.textContent="Pause";', 'btnPrincipal.textContent="一時停止";'),
 ('"foco total — só a tarefa 🍅"', '"total focus — only the task 🍅"', '"完全集中 — 仕事だけ 🍅"'),
 ('"pausa de verdade — levanta, água, janela"', '"a real break — stand up, water, window"', '"本当の休憩 — 立って、水を飲んで、窓の外を"'),
 ('"contando…"', '"counting…"', '"カウント中…"'),
 ('btnPrincipal.textContent="Começar · "+fmt(restante)',
  'btnPrincipal.textContent="Start · "+fmt(restante)',
  'btnPrincipal.textContent="スタート · "+fmt(restante)'),
 ('estado.textContent="fase reiniciada — os tomates ficam";',
  'estado.textContent="phase restarted — the tomatoes stay";',
  'estado.textContent="フェーズをやり直し — トマトはそのまま";'),
 ('var NOME_FASE={foco:"FOCO",curta:"PAUSA CURTA",longa:"PAUSA LONGA"};',
  'var NOME_FASE={foco:"FOCUS",curta:"SHORT BREAK",longa:"LONG BREAK"};',
  'var NOME_FASE={foco:"集中",curta:"短い休憩",longa:"長い休憩"};'),
 ('var diasSemana=["dom","seg","ter","qua","qui","sex","sáb"];',
  'var diasSemana=["Sun","Mon","Tue","Wed","Thu","Fri","Sat"];',
  'var diasSemana=["日","月","火","水","木","金","土"];'),
 ('var html="<h2>Últimos dias</h2><ul>";',
  'var html="<h2>Last days</h2><ul>";',
  'var html="<h2>最近の日々</h2><ul>";'),
 ('return n>=cfg.ate?"depois: pausa longa de "+cfg.longa+" min 🎉":"depois: pausa curta de "+cfg.curta+" min";',
  'return n>=cfg.ate?"next: long break, "+cfg.longa+" min 🎉":"next: short break, "+cfg.curta+" min";',
  'return n>=cfg.ate?"次は長い休憩 "+cfg.longa+"分 🎉":"次は短い休憩 "+cfg.curta+"分";'),
 ('return "depois: foco de "+cfg.foco+" min 🍅";',
  'return "next: focus, "+cfg.foco+" min 🍅";',
  'return "次は集中 "+cfg.foco+"分 🍅";'),
 ('btnPrincipal.textContent=fase==="foco"?"Começar o foco":"Começar a pausa";',
  'btnPrincipal.textContent=fase==="foco"?"Start focusing":"Start the break";',
  'btnPrincipal.textContent=fase==="foco"?"集中をはじめる":"休憩をはじめる";'),
 ('||"sem tarefa nomeada"', '||"unnamed task"', '||"名前のないタスク"'),
 ('pomAvisar("🍅 Ciclo fechado!","Pausa longa de "+cfg.longa+" min. Você merece.");',
  'pomAvisar("🍅 Cycle complete!","Long break, "+cfg.longa+" min. You earned it.");',
  'pomAvisar("🍅 サイクル完了！","長い休憩 "+cfg.longa+"分。おつかれさま。");'),
 ('pomAvisar("Foco completo 🍅","Pausa curta de "+cfg.curta+" min.");',
  'pomAvisar("Focus complete 🍅","Short break, "+cfg.curta+" min.");',
  'pomAvisar("集中完了 🍅","短い休憩 "+cfg.curta+"分。");'),
 ('pomAvisar("Pausa acabou","De volta ao foco: "+cfg.foco+" min.");',
  'pomAvisar("Break over","Back to focus: "+cfg.foco+" min.");',
  'pomAvisar("休憩おわり","集中に戻ります："+cfg.foco+"分。");'),
 ('estado.textContent=(prox.fechouCiclo?"ciclo fechado 🎉 ":"")+(eraFoco?"pomodoro contado 🍅 · ":"")+pomProximoPasso();',
  'estado.textContent=(prox.fechouCiclo?"cycle complete 🎉 ":"")+(eraFoco?"pomodoro counted 🍅 · ":"")+pomProximoPasso();',
  'estado.textContent=(prox.fechouCiclo?"サイクル完了 🎉 ":"")+(eraFoco?"ポモドーロを数えました 🍅 · ":"")+pomProximoPasso();'),
 ('{nome:"Clássico",detalhe:', '{nome:"Classic",detalhe:', '{nome:"定番",detalhe:'),
 ('{nome:"Curto",detalhe:', '{nome:"Short",detalhe:', '{nome:"短め",detalhe:'),
 ('{nome:"Longo",detalhe:', '{nome:"Long",detalhe:', '{nome:"長め",detalhe:'),
]
# strings restantes do timer tratadas por regex abaixo (interrupção/pular)
TIMER_REGEX = [
 (r'estado\.textContent="interrupção anotada ✋ \(".*?\n', None),  # preenchido em gerar()
]

def nav_foot(html, lang, sala):
    nav = NAV[lang].replace("{cur_c}", ' aria-current="page"' if sala == "contador" else "") \
                   .replace("{cur_t}", ' aria-current="page"' if sala == "timer" else "")
    # seletor de língua aponta pra mesma sala
    if sala == "timer":
        nav = nav.replace("../../contador/", "../../timer/").replace("../../ja/contador/", "../../ja/timer/") \
                 .replace("../../en/contador/", "../../en/timer/")
    html = re.sub(r'<nav class="agxnav[^"]*".*?</nav>', nav, html, count=1, flags=re.S)
    html = re.sub(r'<div class="agxfoot">.*?</div>', FOOT[lang], html, count=1, flags=re.S)
    return html

def gerar(sala, lang):
    fonte = open(os.path.join(RAIZ, SALAS[sala]), encoding="utf-8").read()
    html = fonte
    tabela = CONTADOR if sala == "contador" else TIMER
    idx = 1 if lang == "en" else 2
    faltando = []
    for linha in tabela:
        if linha[0] not in html:
            faltando.append(linha[0][:60])
        html = html.replace(linha[0], linha[idx])
    if faltando:
        raise SystemExit(f"{sala}/{lang}: frases PT não encontradas: {faltando}")
    if sala == "timer":
        # interrupção anotada + fase pulada (frases montadas no JS)
        html = re.sub(r'estado\.textContent="[^"]*✋[^;]*;',
                      'estado.textContent="interruption noted ✋ ("+hoje.interrupcoes+" today) — back to the task";'
                      if lang == "en" else
                      'estado.textContent="割り込みを記録しました ✋（今日 "+hoje.interrupcoes+" 回）— 仕事に戻りましょう";',
                      html, count=1)
        html = re.sub(r'estado\.textContent="[^"]*"\+pomProximoPasso\(\);',
                      'estado.textContent="phase skipped · "+pomProximoPasso();'
                      if lang == "en" else
                      'estado.textContent="フェーズをスキップしました · "+pomProximoPasso();',
                      html, count=1)
    # caminhos relativos: casa/<sala>/ -> casa/<lang>/<sala>/ (um nível a mais)
    html = html.replace("../../manifest.webmanifest", "../../../manifest.webmanifest")
    html = html.replace("../../icons/", "../../../icons/")
    html = html.replace("register('../../sw.js')", "register('../../../sw.js')")
    html = nav_foot(html, lang, sala)
    html = html.replace("</head>", '<meta name="agx-build" content="2026-12-12">\n</head>', 1)
    destino = os.path.join(RAIZ, "casa", lang, sala, "index.html")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino, "w", encoding="utf-8").write(html)
    return destino

def hashes():
    return {s: hashlib.sha256(open(os.path.join(RAIZ, p), "rb").read()).hexdigest()
            for s, p in SALAS.items()}

if __name__ == "__main__":
    if "--check" in sys.argv:
        estado = json.load(open(ESTADO, encoding="utf-8"))
        atual = hashes()
        velhas = [s for s in SALAS if estado.get(s) != atual[s]]
        if velhas:
            print("VERSÃO VELHA:", velhas, "— rode casa/ferramentas_linguas.py e revise EN/JP")
            sys.exit(1)
        print("ferramentas EN/JP em dia com a fonte PT")
    else:
        for sala in SALAS:
            for lang in ("en", "ja"):
                destino = gerar(sala, lang)
                html = open(destino, encoding="utf-8").read()
                open(destino, "w", encoding="utf-8").write(
                    _menu.aplicar_html(html, os.path.relpath(destino, RAIZ)))
                print("gerado", destino)
            fonte = os.path.join(RAIZ, SALAS[sala])
            html = open(fonte, encoding="utf-8").read()
            open(fonte, "w", encoding="utf-8").write(
                _menu.aplicar_html(html, SALAS[sala]))
        json.dump(hashes(), open(ESTADO, "w", encoding="utf-8"), indent=1)
        print("estado gravado", ESTADO)
