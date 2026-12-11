# WeatherFit — textos EN/JP prontos para aplicar

Arquivo de tradução da sala WeatherFit (`casa/weatherfit.html`),
levantado string a string da página em 2026-12-11. **A página não foi
editada** — este arquivo é o material pronto para a frente que for
aplicar i18n. Convenções da casa mantidas: nome da sala (WeatherFit)
não se traduz; selos viram REAL / LABELED FICTION / DOESN'T SAY em EN
e 本当 / フィクション明記 / 言っていない em JP; "NÃO DIZ" nunca vira
"desconhecido" genérico — é a fonte que não diz.

Onde aplicar: `<title>`, meta description, header, seção veredito,
cartões da grade, caixa de sorte, footer, e as strings do `<script>`
(dias/meses, temporadas, cores/itens da sorte, atividades e regras,
mensagens de falha e de localização). Variáveis entre `{chaves}` são
os valores que o script já injeta.

## Cabeçalho e estrutura

| PT (atual) | EN | JP |
|---|---|---|
| WeatherFit — o veredito de hoje · AGAINDEX | WeatherFit — today's verdict · AGAINDEX | WeatherFit — 今日の判定 · AGAINDEX |
| O bom-dia da casa: tempo, céu, calendário, temporada, bolso e rua — o real com selo, a ficção rotulada. | The house's good morning: weather, sky, calendar, season, pocket and street — the real carries a seal, fiction carries a label. | 家のおはよう：天気・空・カレンダー・季節・財布・街 — 本当には印、フィクションにはラベル。 |
| AGAINDEX · TODO DIA | AGAINDEX · EVERY DAY | AGAINDEX · 毎日 |
| O veredito de hoje em um minuto — e, embaixo, as abas pra decidir o dia. O real leva selo; a ficção, rótulo. | Today's verdict in one minute — and below, the tabs to decide your day. The real gets a seal; fiction gets a label. | 今日の判定を1分で — 下には1日を決めるタブ。本当には印、フィクションにはラベル。 |
| VEREDITO DE HOJE | TODAY'S VERDICT | 今日の判定 |
| REAL | REAL | 本当 |
| FICÇÃO ROTULADA | LABELED FICTION | フィクション明記 |
| NÃO DIZ | DOESN'T SAY | 言っていない |
| Lendo o céu… | Reading the sky… | 空を読んでいます… |
| Buscando a previsão da sua região (Open-Meteo). Se não responder, a casa diz NÃO DIZ — não inventa. | Fetching your area's forecast (Open-Meteo). If it doesn't answer, the house says DOESN'T SAY — it doesn't invent. | あなたの地域の予報を取得中（Open-Meteo）。応答がなければ、家は「言っていない」と言います — 作り話はしません。 |

## Cartões

| PT | EN | JP |
|---|---|---|
| TEMPO | WEATHER | 天気 |
| CÉU | SKY | 空 |
| CALENDÁRIO | CALENDAR | カレンダー |
| TEMPORADA | SEASON | 季節 |
| BOLSO | POCKET | 財布 |
| RUA | STREET | 街 |
| A cesta da semana mora na sala QUANTO? — aqui a casa não repete número sem a data do lado. | The week's basket lives in the HOW MUCH? room — here the house doesn't repeat a number without its date beside it. | 今週の買い物かごは「いくら？」の部屋にあります — ここでは日付なしの数字は繰り返しません。 |
| Trânsito e rua ao vivo ainda não têm fonte ligada nesta sala. Quando tiver, entra com selo e hora. | Live traffic and street data have no source wired into this room yet. When they do, they'll arrive with a seal and a timestamp. | 交通と街のライブ情報は、まだこの部屋に情報源がつながっていません。つながったら、印と時刻つきで入ります。 |
| SORTE DO DIA | LUCK OF THE DAY | 今日の運 |
| Talismã de hoje: cor {cor} e {item}. É jogo, não dado — a regra é a data virando número, publicada aqui mesmo. | Today's talisman: the color {color} and {item}. It's a game, not data — the rule is the date turned into a number, published right here. | 今日のお守り：色は{色}、アイテムは{item}。これは遊びで、データではありません — ルールは日付を数字に変えるだけ、ここに公開しています。 |
| Tempo e céu: Open-Meteo, buscados agora no seu aparelho. | Weather and sky: Open-Meteo, fetched now on your device. | 天気と空：Open-Meteo、今あなたの端末で取得。 |
| ← voltar pra casa | ← back to the house | ← 家に戻る |

Cores da sorte — PT: azul, vermelho, verde, amarelo, roxo, rosa,
branco, preto · EN: blue, red, green, yellow, purple, pink, white,
black · JP: 青、赤、緑、黄、紫、ピンク、白、黒.
Itens — PT: uma moeda no bolso, o guarda-chuva pequeno, um lenço, a
garrafa cheia, um caderno, fones de ouvido, uma bala · EN: a coin in
your pocket, the small umbrella, a handkerchief, a full bottle, a
notebook, earphones, a candy · JP: ポケットのコイン、小さな傘、
ハンカチ、満タンのボトル、ノート、イヤホン、飴1個.

## Calendário e temporada (script)

- PT: `Hoje é {dia}, {d} de {mês} de {ano}` + feriado: ` — feriado no Japão ({nome}).` / comum: `. Dia comum no calendário japonês.`
- EN: `Today is {weekday}, {month} {d}, {year}` + ` — a holiday in Japan ({name}).` / `. An ordinary day on the Japanese calendar.`
- JP: `今日は{年}年{月}月{日}日（{曜日}）` + ` — 日本の祝日（{名前}）。` / `。日本のカレンダーでは普通の日です。`
- Dias EN: Sunday…Saturday · JP: 日曜、月曜、火曜、水曜、木曜、金曜、土曜.
- Meses EN: January…December · JP: 1月…12月.
- Temporada PT: `{mês} no Japão — {frase}.` · EN: `{month} in Japan — {phrase}.` · JP: `日本の{月} — {フレーズ}。`
  Frases mensais (jan→dez):
  EN: deep winter: onsen and snow run the weekend / late winter: plum blossoms, the cold easing / early spring: sakura on the radar / sakura and the start of the fiscal year / fresh green, Golden Week at the month's start / tsuyu: an umbrella becomes equipment / summer: heat and humidity at full tilt / high summer: festivals and kakigori / late summer: typhoons on the radar / autumn: koyo descending from the north / koyo and the cold arriving / winter arriving: illuminations and onsen.
  JP: 冬本番：週末は温泉と雪が主役 / 冬の終わり：梅が咲き、寒さがゆるむ / 春の始まり：桜がレーダーに / 桜と新年度の始まり / 新緑、月初めはゴールデンウィーク / 梅雨：傘が装備になる / 夏：暑さと湿気が全開 / 夏本番：祭りとかき氷 / 夏の終わり：台風がレーダーに / 秋：紅葉が北から下りてくる / 紅葉と寒さの到来 / 冬の到来：イルミネーションと温泉.

## Atividades (abas e regras)

| PT | EN | JP |
|---|---|---|
| 🚶 Sair | 🚶 Go out | 🚶 外出 |
| 🏃 Correr | 🏃 Run | 🏃 ランニング |
| 👕 Lavar roupa | 👕 Laundry | 👕 洗濯 |
| 🚗 Dirigir | 🚗 Drive | 🚗 運転 |
| ♨️ Banho | ♨️ Bath | ♨️ お風呂 |
| 🌙 Dormir | 🌙 Sleep | 🌙 睡眠 |
| Sem previsão lida ainda — a casa não chuta veredito. | No forecast read yet — the house doesn't guess a verdict. | まだ予報を読んでいません — 家は判定を当てずっぽうで出しません。 |
| Regra da casa sobre a previsão de hoje. | House rule applied to today's forecast. | 今日の予報に家のルールを当てはめたものです。 |
| Leva guarda-chuva / Chance de chuva de {n}% hoje. | Take an umbrella / {n}% chance of rain today. | 傘を持って / 今日の降水確率は{n}%。 |
| Sai sem guarda-chuva / Chance de chuva de só {n}% hoje. | Leave the umbrella / Only a {n}% chance of rain today. | 傘なしで大丈夫 / 今日の降水確率は{n}%だけ。 |
| Corre cedo ou à noite / Máxima de {n}°C — meio-dia é castigo. | Run early or at night / High of {n}°C — midday is punishment. | 早朝か夜に走って / 最高{n}°C — 真昼は罰ゲーム。 |
| Dá pra correr / Máxima de {n}°C, vento de {n} km/h. | Good to run / High of {n}°C, wind {n} km/h. | 走れます / 最高{n}°C、風速{n} km/h。 |
| Seca dentro de casa / Chuva provável ({n}%). | Dry indoors / Rain likely ({n}%). | 室内干しで / 雨の可能性（{n}%）。 |
| Estende fora / Chuva improvável ({n}%), vento de {n} km/h ajuda a secar. | Hang it outside / Rain unlikely ({n}%), {n} km/h wind helps it dry. | 外に干して / 雨はなさそう（{n}%）、風速{n} km/hが乾かしてくれます。 |
| Vento forte na estrada / Rajadas de {n} km/h — duas mãos no volante. | Strong wind on the road / Gusts of {n} km/h — both hands on the wheel. | 道路は強風 / 突風{n} km/h — ハンドルは両手で。 |
| Estrada tranquila pelo tempo / Vento de {n} km/h, chuva {n}%. Trânsito: NÃO DIZ nesta sala. | Calm road, weather-wise / Wind {n} km/h, rain {n}%. Traffic: DOESN'T SAY in this room. | 天気的には穏やかな道路 / 風速{n} km/h、降水{n}%。交通情報はこの部屋では「言っていない」。 |
| Dia de onsen / Mínima de {n}°C pede água quente. Veja os banhos lidos no diretório da casa. | Onsen day / A low of {n}°C calls for hot water. See the baths read in the house directory. | 温泉の日 / 最低{n}°Cはお湯を求めます。家の目録で読んだお風呂を見てください。 |
| Banho normal resolve / Mínima de {n}°C — onsen é gosto, não necessidade. | A normal bath will do / Low of {n}°C — onsen is taste, not need. | 普通のお風呂で十分 / 最低{n}°C — 温泉は好みで、必需品ではありません。 |
| Cobertor pesado / Mínima de {n}°C esta noite. | Heavy blanket / Low of {n}°C tonight. | 厚い布団で / 今夜の最低は{n}°C。 |
| Noite amena / Mínima de {n}°C esta noite. | Mild night / Low of {n}°C tonight. | 穏やかな夜 / 今夜の最低は{n}°C。 |

## Veredito, tempo e falha (script)

| PT | EN | JP |
|---|---|---|
| Hoje chove. Guarda-chuva na mão. | Rain today. Umbrella in hand. | 今日は雨。傘を手に。 |
| Hoje esquenta. Água e sombra. | Hot today. Water and shade. | 今日は暑い。水と日陰を。 |
| Hoje gela. Casaco de verdade. | Freezing today. A real coat. | 今日は凍える。本物のコートを。 |
| Hoje o dia está a seu favor. | Today is on your side. | 今日は味方です。 |
| {onde}: agora {n}°C, máxima {n}°C, mínima {n}°C, chance de chuva {n}%, vento até {n} km/h. Fonte: Open-Meteo, lida agora. | {where}: {n}°C now, high {n}°C, low {n}°C, {n}% chance of rain, wind up to {n} km/h. Source: Open-Meteo, read just now. | {場所}：現在{n}°C、最高{n}°C、最低{n}°C、降水確率{n}%、風は最大{n} km/h。出典：Open-Meteo、今読んだもの。 |
| Na sua região | In your area | あなたの地域 |
| Em Gyoda, Saitama (sem sua localização) | In Gyoda, Saitama (without your location) | 埼玉県行田市（位置情報なし） |
| Agora {n}°C · máxima {n}°C · mínima {n}°C · chuva {n}% · vento {n} km/h. | Now {n}°C · high {n}°C · low {n}°C · rain {n}% · wind {n} km/h. | 現在{n}°C · 最高{n}°C · 最低{n}°C · 降水{n}% · 風速{n} km/h。 |
| Sol nasce às {hh:mm} e se põe às {hh:mm} (hora de Tóquio). | Sunrise {hh:mm}, sunset {hh:mm} (Tokyo time). | 日の出{hh:mm}、日の入り{hh:mm}（東京時間）。 |
| Hoje a casa diz: NÃO DIZ. | Today the house says: DOESN'T SAY. | 今日、家は言います：「言っていない」。 |
| A previsão não respondeu. Sem fonte, sem veredito — tente de novo daqui a pouco. | The forecast didn't answer. No source, no verdict — try again in a bit. | 予報が応答しませんでした。出典なしに判定なし — 少ししてからもう一度。 |
| NÃO DIZ — fonte do tempo fora do ar agora. | DOESN'T SAY — weather source is down right now. | 言っていない — 天気の出典が今つながりません。 |
| NÃO DIZ — sem leitura do céu agora. | DOESN'T SAY — no sky reading right now. | 言っていない — 今は空が読めません。 |

Nota de aplicação: a navegação unificada (Casa/Salas/Estações/
Banhos/Placar/Para empresas) é compartilhada entre páginas — traduzir
junto com a frente da casa, não só nesta sala. Os nomes de feriados
já estão em japonês na página e ficam como estão nas três línguas.
