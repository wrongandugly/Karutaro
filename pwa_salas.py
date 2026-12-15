#!/usr/bin/env python3
"""Instalação PWA por sala da Againdex (15/12/2026).

Decisão do Fabricio: instalar a partir de uma sala abre aquela sala,
com nome e ícone dela; instalar a partir da casa abre a casa. Cada
sala/língua tem manifesto próprio, com identidade (`id`) única,
`start_url` na própria página e escopo da sala. A casa continua
separada, também nas três línguas.

Este módulo é o registro e o aplicador idempotente. `seo.py` chama
`aplicar_html` em toda página registrada, então gerador de língua,
montador ou robô que regenere uma sala não reverte o manifesto da
sala para o manifesto da casa. O vigia é `teste_pwa_salas.py`.

Uso:
  python3 pwa_salas.py aplicar       # manifestos + páginas
  python3 pwa_salas.py conferir      # só relata divergência
  python3 pwa_salas.py gerar-icones  # ícones a partir das capas
  python3 pwa_salas.py gerar         # ícones + manifestos + páginas
"""
import html as _html
import json
import os
import posixpath
import re
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
BASE = "https://wrongandugly.github.io/Karutaro/"
LINGUAS = ("pt", "en", "ja")
LANG_MANIFESTO = {"pt": "pt-BR", "en": "en", "ja": "ja"}


def _sala(chave, paginas, nomes, capa=None, rotulo=None, cor="#111111",
          fundo="#fbfbfa", escopos=None, icone=None, foco=0.5):
    return {
        "chave": chave,
        "paginas": paginas,
        "nomes": nomes,          # língua -> (nome, nome curto, descrição)
        "capa": capa,
        "rotulo": rotulo,        # texto do ícone quando a capa é dividida
        "cor": cor,
        "fundo": fundo,
        "escopos": escopos or {},
        "icone": icone or chave,
        "foco": foco,
    }


# Registro das salas. Os caminhos são conferidos contra seo.py pelo
# vigia: sala nova no registro de SEO sem entrada aqui falha no teste.
SALAS = [
    _sala("weatherfit",
          {"pt": "casa/weatherfit.html", "en": "casa/en/weatherfit.html",
           "ja": "casa/ja/weatherfit.html"},
          {"pt": ("WeatherFit", "WeatherFit",
                  "O tempo de hoje com hora, sensação térmica e dica útil lida do tempo na hora."),
           "en": ("WeatherFit", "WeatherFit",
                  "Today's weather with the hour, feels-like temperature and a useful tip read from the weather right now."),
           "ja": ("WeatherFit", "WeatherFit",
                  "今日の天気を時刻と体感温度で。いまの天気から読んだ役立つヒントつき。")},
          capa="casa/capas/weatherfit.webp", cor="#1d6f8e", fundo="#dff2fb", foco=0.52),
    _sala("cards",
          {"pt": "casa/cards/index.html", "en": "casa/en/cards/index.html",
           "ja": "casa/ja/cards/index.html"},
          {"pt": ("COLLECT IT", "Collect It",
                  "Cards de verdade com preço verificado, fonte e data — e a sua coleção no aparelho."),
           "en": ("COLLECT IT", "Collect It",
                  "Real cards with verified prices, source and date — plus your own collection on your device."),
           "ja": ("COLLECT IT", "Collect It",
                  "実在カードの相場を出典と日付付きで。あなたのコレクションは端末の中に。")},
          capa="casa/capas/collect-it.webp", cor="#7a3b12", fundo="#f7ead9"),
    _sala("contador",
          {"pt": "casa/contador/index.html", "en": "casa/en/contador/index.html",
           "ja": "casa/ja/contador/index.html"},
          {"pt": ("COUNT IT", "Count It",
                  "Conte caracteres, palavras e limites famosos ao vivo, enquanto digita."),
           "en": ("COUNT IT", "Count It",
                  "Count characters, words and famous limits live, as you type."),
           "ja": ("COUNT IT", "Count It",
                  "入力しながら文字数・単語数・有名な上限を数えます。")},
          capa="casa/capas/count-it.webp", cor="#31572c", fundo="#eef6e9"),
    _sala("timer",
          {"pt": "casa/timer/index.html", "en": "casa/en/timer/index.html",
           "ja": "casa/ja/timer/index.html"},
          {"pt": ("TIME IT", "Time It",
                  "Temporizador com anel de luz: ovo, chá, foco e cochilo, com alarme no aparelho."),
           "en": ("TIME IT", "Time It",
                  "A timer with a ring of light: egg, tea, focus and nap, with the alarm on your device."),
           "ja": ("TIME IT", "Time It",
                  "光の輪のタイマー。卵、お茶、集中、昼寝。アラームは端末で鳴ります。")},
          capa="casa/capas/time-it.webp", cor="#1d3557", fundo="#e8eef8"),
    _sala("garra",
          {"pt": "casa/garra/index.html", "en": "casa/en/garra/index.html",
           "ja": "casa/ja/garra/index.html"},
          {"pt": ("Máquina de Garra", "Garra",
                  "Quanto sai o prêmio de verdade: chance, custo típico e quando comprar na loja ganha."),
           "en": ("Claw Machine", "Claw Machine",
                  "What the prize really costs: chance, typical cost, and when buying in a shop wins."),
           "ja": ("クレーンゲームの現実", "クレーンゲーム",
                  "景品はだいたいいくらで取れるか。確率、目安の費用、お店で買う方が得な境目。")},
          capa="casa/capas/claw-machine.webp", cor="#7b2d8b", fundo="#f7f3f8"),
    _sala("pet",
          {"pt": "casa/pet/index.html", "en": "casa/en/pet/index.html",
           "ja": "casa/ja/pet/index.html"},
          {"pt": ("Vai Comigo?", "Vai Comigo?",
                  "Pode ir comigo? Dog run, hospedagem e banho com bicho — com fonte e data."),
           "en": ("Can My Dog Come?", "Can My Dog?",
                  "Dog runs, stays and baths with pets — with source and date."),
           "ja": ("一緒に行ける？", "一緒に行ける？",
                  "ドッグラン、宿、お風呂。ペットと行けるかを出典と日付付きで。")},
          capa="casa/capas/can-my-dog-come.webp", cor="#3e7c4f", fundo="#eef7ef"),
    _sala("gaste",
          {"pt": "casa/gaste-salario/index.html",
           "en": "casa/en/gaste-salario/index.html",
           "ja": "casa/ja/gaste-salario/index.html"},
          {"pt": ("Gaste Seu Salário", "Gaste Salário",
                  "Vitrine de coisas reais: encha o carrinho e veja quanto do salário — e da vida — foi embora."),
           "en": ("Spend Your Salary", "Spend Salary",
                  "A showcase of real things: fill the cart and watch your salary — and your life — leave."),
           "ja": ("給料を使え", "給料を使え",
                  "本物のもののショーケース。カートを満たして、給料と人生がどれだけ消えたか見よう。")},
          capa="casa/capas/spend-your-salary.webp", cor="#8a5a00", fundo="#0d0b07", foco=0.32),
    _sala("cesta",
          {"pt": "cesta/index.html", "en": "cesta/en/index.html",
           "ja": "cesta/ja/index.html"},
          {"pt": ("Quanto Tá?", "Cesta",
                  "A cesta da vida fotografada toda semana: a vida ficou mais cara ou mais barata?"),
           "en": ("How Much Now?", "Basket",
                  "The basket of life photographed every week: did life get pricier or cheaper?"),
           "ja": ("今いくら？", "買い物かご",
                  "暮らしの買い物かごを毎週撮影。生活は高くなった？安くなった？")},
          capa="casa/capas/how-much.webp", rotulo="BASKET",
          cor="#9c3d1e", fundo="#fbf1e8"),
    _sala("vale",
          {"pt": "casa/vale-laudo2.html", "en": "casa/en/vale-laudo2.html",
           "ja": "casa/ja/vale-laudo2.html"},
          {"pt": ("Quanto Vale?", "Quanto Vale?",
                  "Quanto vale o seu usado no Japão: laudo com preços conferidos, fonte e data."),
           "en": ("What's It Worth?", "Worth?",
                  "What your used item is worth in Japan: a report with checked prices, source and date."),
           "ja": ("いくらの価値？", "価値は？",
                  "日本で中古はいくらの価値？出典と日付付きで確かめた価格の査定レポート。")},
          capa="casa/capas/how-much.webp", cor="#5b4a8a", fundo="#f1eef8"),
    _sala("listas",
          {"pt": "casa/listas/index.html",
           "en": "casa/en/weekly-lists/index.html",
           "ja": "casa/ja/weekly-lists/index.html"},
          {"pt": ("Listas da Semana", "Listas",
                  "Listas cortadas do banco provado da casa, cada número com fonte e data."),
           "en": ("Weekly Lists", "Weekly Lists",
                  "Lists cut from the house's proven bank, every number with source and date."),
           "ja": ("今週のリスト", "今週のリスト",
                  "家の証明済みデータから切り出したリスト。すべての数字に出典と日付付き。")},
          capa="casa/capas/weekly-lists.webp", cor="#b3541e", fundo="#fdf3e7"),
    _sala("listas-arquivo",
          {"pt": "casa/listas/arquivo-banhos.html",
           "en": "casa/en/weekly-lists/bath-archive.html",
           "ja": "casa/ja/weekly-lists/bath-archive.html"},
          {"pt": ("Arquivo das Listas", "Arquivo",
                  "Arquivo declarado das listas de banho geradas do banco provado da Againdex."),
           "en": ("Lists Archive", "Lists Archive",
                  "Declared archive of the bath lists generated from the Againdex proven bank."),
           "ja": ("リストのアーカイブ", "アーカイブ",
                  "Againdexの証明済みデータから生成したお風呂リストの宣言済みアーカイブ。")},
          capa="casa/capas/weekly-lists.webp", rotulo="ARCHIVE",
          cor="#7a4a21", fundo="#f7efe4",
          escopos={"pt": "casa/listas/", "en": "casa/en/weekly-lists/",
                   "ja": "casa/ja/weekly-lists/"}),
    _sala("ceu",
          {"pt": "casa/ceu-cenas.html", "en": "casa/en/the-sky-now/index.html",
           "ja": "casa/ja/the-sky-now/index.html"},
          {"pt": ("O Céu Agora", "Céu Agora",
                  "O planeta ao vivo, cena por cena: aviões, terremotos e a estação espacial."),
           "en": ("The Sky Now", "Sky Now",
                  "The planet live, scene by scene: planes, earthquakes and the space station."),
           "ja": ("いまの空", "いまの空",
                  "地球をライブで、場面ごとに。飛行機、地震、宇宙ステーション。")},
          capa="casa/capas/the-sky-now.webp", cor="#14213d", fundo="#0b1026", foco=0.32),
    _sala("banhos",
          {"pt": "diretorio/banhos.html", "en": "diretorio/en/banhos.html",
           "ja": "diretorio/ja/banhos.html"},
          {"pt": ("Banhos", "Banhos",
                  "Banhos no Japão com veredito: uso diurno, tatuagem, banho privativo e preço — fonte e data."),
           "en": ("Baths", "Baths",
                  "Baths in Japan with a verdict: day use, tattoos, private baths and prices — source and date."),
           "ja": ("お風呂", "お風呂",
                  "日本の温泉に判定付き：日帰り入浴、タトゥー、貸切風呂、料金。出典と日付付き。")},
          capa="casa/capas/can-cant.webp", rotulo="BATHS",
          cor="#17616b", fundo="#e9f5f6",
          escopos={"pt": "diretorio/", "en": "diretorio/en/",
                   "ja": "diretorio/ja/"}),
    _sala("estacoes",
          {"pt": "diretorio/michi-no-eki.html",
           "en": "diretorio/en/michi-no-eki.html",
           "ja": "diretorio/ja/michi-no-eki.html"},
          {"pt": ("Estações de Estrada", "Estações",
                  "As 1.234 michi-no-eki do Japão com veredito, fonte e data em cada ficha."),
           "en": ("Roadside Stations", "Stations",
                  "Japan's 1,234 michi-no-eki roadside stations with a verdict, source and date on every card."),
           "ja": ("道の駅", "道の駅",
                  "全国1,234の道の駅に判定付き。各カードに出典と日付付き。")},
          capa="casa/capas/can-cant.webp", rotulo="STATIONS",
          cor="#31572c", fundo="#eef6e9",
          escopos={"pt": "diretorio/", "en": "diretorio/en/",
                   "ja": "diretorio/ja/"}),
    _sala("duelo",
          {"pt": "casa/duelo.html", "en": "casa/en/duelo/index.html",
           "ja": "casa/ja/duelo/index.html"},
          {"pt": ("Duelo — Battle Draw", "Duelo",
                  "Dois desenhos entram. Um fica de pé."),
           "en": ("Battle Draw", "Battle Draw",
                  "Draw. Deploy. Crash."),
           "ja": ("Battle Draw", "Battle Draw",
                  "描いて、戦って、眺める。")},
          rotulo="BATTLE DRAW", cor="#8c2f39", fundo="#fbf0f1"),
    _sala("this-or-that",
          {"pt": "casa/this-or-that/index.html",
           "en": "casa/en/this-or-that/index.html",
           "ja": "casa/ja/this-or-that/index.html"},
          {"pt": ("This or That?", "This or That",
                  "Doze escolhas rápidas — e no fim, um retrato de quem você é."),
           "en": ("This or That?", "This or That",
                  "Twelve quick choices — and at the end, a portrait of who you are."),
           "ja": ("This or That?", "This or That",
                  "12の素早い選択。その先に、あなたの肖像。")},
          rotulo="THIS OR THAT", cor="#6d597a", fundo="#f7f3ea"),
    _sala("survive",
          {"pt": "casa/survive-tokyo/index.html",
           "en": "casa/en/survive-tokyo/index.html",
           "ja": "casa/ja/survive-tokyo/index.html"},
          {"pt": ("Sobreviva a Tóquio", "Survive Tokyo",
                  "Um toque por dia pra sobreviver à cidade grande."),
           "en": ("Survive Tokyo", "Survive Tokyo",
                  "One tap a day to survive the big city."),
           "ja": ("SURVIVE TOKYO — 東京を生き抜く", "Survive Tokyo",
                  "大都会を生き延びるための、一日一タップ。")},
          rotulo="SURVIVE TOKYO", cor="#b5651d", fundo="#fdf1e3"),
    _sala("sofar",
          {"pt": "casa/sofar.html", "en": "casa/en/so-far/index.html",
           "ja": "casa/ja/so-far/index.html"},
          {"pt": ("So Far — Até Aqui", "So Far",
                  "A sua vida em números que celebram o que já foi vivido."),
           "en": ("So Far", "So Far",
                  "Your life in numbers that celebrate what has already been lived."),
           "ja": ("SO FAR — ここまで", "So Far",
                  "すでに生きた時間を祝う、数字で見るあなたの人生。")},
          rotulo="SO FAR", cor="#355070", fundo="#edf2f7"),
    _sala("carta",
          {"pt": "casa/carta/index.html",
           "en": "casa/en/sunday-letter/index.html",
           "ja": "casa/ja/sunday-letter/index.html"},
          {"pt": ("Carta de Domingo", "Carta",
                  "Toda semana: notícias, dados curiosos e o número da semana da casa."),
           "en": ("Sunday Letter", "Sunday Letter",
                  "Every week: news, curious data and the house's number of the week."),
           "ja": ("日曜の手紙", "日曜の手紙",
                  "毎週、ニュースと気になるデータと、家の今週の数字。")},
          rotulo="SUNDAY LETTER", cor="#9a6b2f", fundo="#f7f2e7"),
    _sala("karutaro",
          {"pt": "index.html", "en": "casa/en/karutaro/index.html",
           "ja": "casa/ja/karutaro/index.html"},
          {"pt": ("Karutaro", "Karutaro",
                  "O caçador da casa: peça um fato ou um preço e ele traz a prova."),
           "en": ("Karutaro", "Karutaro",
                  "The house hunter: ask for a fact or a price and he brings back the proof."),
           "ja": ("カルタロ", "カルタロ",
                  "家の狩人。事実や価格を頼めば、証拠を持ち帰ります。")},
          rotulo="KARUTARO", cor="#bb141d", fundo="#fdf0f0",
          escopos={"pt": "", "en": "casa/en/karutaro/",
                   "ja": "casa/ja/karutaro/"}),
    _sala("placar",
          {"pt": "jvgt/placar.html", "en": "casa/en/placar/index.html",
           "ja": "casa/ja/placar/index.html"},
          {"pt": ("Placar", "Placar",
                  "Placar do JVGT, dos documentos e da avaliação: invenção medida, ausência declarada."),
           "en": ("Scoreboard", "Scoreboard",
                  "JVGT, documents and evaluation scoreboard: invention measured, absence declared."),
           "ja": ("スコアボード", "スコア",
                  "JVGT・文書・評価のスコアボード。作り話を測り、不在は不在と明記。")},
          rotulo="SCOREBOARD", cor="#22333b", fundo="#edf2f4",
          escopos={"pt": "jvgt/", "en": "casa/en/placar/",
                   "ja": "casa/ja/placar/"}),
    _sala("baby-map",
          {"ja": "casa/baby-map.html"},
          {"ja": ("HELLO / GOODBYE — 生まれる日本、亡くなる日本",
                  "Hello/Goodbye",
                  "生まれる日本、亡くなる日本：自治体ごとの出生と死亡を、公式統計の出典付きで地図に。")},
          rotulo="HELLO / GOODBYE", cor="#386641", fundo="#eef7ee"),
    _sala("ski",
          {"pt": "casa/ski.html"},
          {"pt": ("Estações de Esqui", "Esqui",
                  "Estações de esqui do Japão na casa Againdex: o que se sabe de cada uma, com fonte e data.")},
          rotulo="SKI", cor="#1d6f8e", fundo="#e8f4fa"),
]

CASA = _sala(
    "casa",
    {"pt": "casa/index.html", "en": "casa/en/index.html",
     "ja": "casa/ja/index.html"},
    {"pt": ("AGAINDEX — a casa", "AGAINDEX",
            "Fatos do Japão real, conferidos na fonte — com data. Salas, diretórios e ferramentas da casa Againdex."),
     "en": ("AGAINDEX — the house", "AGAINDEX",
            "Facts from the real Japan, checked at the source — with a date. Rooms, directories and tools of the Againdex house."),
     "ja": ("AGAINDEX — 家", "AGAINDEX",
            "本物の日本の事実を、出典で確認して日付付きで。Againdexの家の部屋、名鑑、道具。")},
    cor="#fbfbfa", fundo="#fbfbfa",
    escopos={"pt": "", "en": "", "ja": ""}, icone="casa")

INSTALAR = {
    "pt": "casa/instalar/index.html",
    "en": "casa/instalar/en/index.html",
    "ja": "casa/instalar/ja/index.html",
}

# caminho da página -> (registro, língua, tipo)
PAGINAS = {}
for _s in SALAS:
    for _lang, _path in _s["paginas"].items():
        PAGINAS[_path] = (_s, _lang, "sala")
for _lang, _path in CASA["paginas"].items():
    PAGINAS[_path] = (CASA, _lang, "casa")
for _lang, _path in INSTALAR.items():
    PAGINAS[_path] = (CASA, _lang, "instalar")


def url_caminho(path):
    """Caminho de arquivo -> caminho de URL (index.html vira pasta)."""
    if path == "index.html":
        return ""
    if path.endswith("/index.html"):
        return path[: -len("index.html")]
    return path


def caminho_manifesto(chave, lang):
    return f"pwa/{chave}-{lang}.webmanifest"


def _relativo_de_pwa(caminho_url):
    """URL relativa a partir de pwa/ para um caminho da raiz do repo."""
    return "../" + caminho_url if caminho_url else "../"


def manifesto(sala, lang):
    """Dicionário do manifesto da sala/língua (arquivo em pwa/)."""
    nome, curto, desc = sala["nomes"][lang]
    inicio = url_caminho(sala["paginas"][lang])
    escopo = sala["escopos"].get(lang, inicio)
    icone = sala["icone"]
    if icone == "casa":
        icones = [
            {"src": "../icons/icon-192.png", "sizes": "192x192",
             "type": "image/png", "purpose": "any"},
            {"src": "../icons/icon-512.png", "sizes": "512x512",
             "type": "image/png", "purpose": "any"},
            {"src": "../icons/icon-maskable-512.png", "sizes": "512x512",
             "type": "image/png", "purpose": "maskable"},
        ]
    else:
        icones = [
            {"src": f"../icons/salas/{icone}-192.png", "sizes": "192x192",
             "type": "image/png", "purpose": "any"},
            {"src": f"../icons/salas/{icone}-512.png", "sizes": "512x512",
             "type": "image/png", "purpose": "any"},
            {"src": f"../icons/salas/{icone}-maskable-512.png",
             "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ]
    return {
        "id": _relativo_de_pwa(inicio) + f"?app={sala['chave']}-{lang}",
        "name": nome,
        "short_name": curto,
        "description": desc,
        "lang": LANG_MANIFESTO[lang],
        "start_url": _relativo_de_pwa(inicio),
        "scope": _relativo_de_pwa(escopo),
        "display": "standalone",
        "orientation": "portrait",
        "background_color": sala["fundo"],
        "theme_color": sala["cor"],
        "icons": icones,
    }


def manifesto_raiz():
    """manifest.webmanifest da raiz: a casa em português (compatível
    com quem já instalou por ele), agora com identidade própria."""
    m = manifesto(CASA, "pt")
    m["id"] = "casa/?app=casa-pt"
    m["start_url"] = "casa/"
    m["scope"] = "./"
    m["icons"] = [
        {"src": "icons/icon-192.png", "sizes": "192x192",
         "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-512.png", "sizes": "512x512",
         "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-maskable-512.png", "sizes": "512x512",
         "type": "image/png", "purpose": "maskable"},
    ]
    return m


def todos_manifestos():
    """caminho no repo -> dicionário, de todos os manifestos."""
    out = {"manifest.webmanifest": manifesto_raiz()}
    for sala in [CASA] + SALAS:
        for lang in sala["paginas"]:
            out[caminho_manifesto(sala["chave"], lang)] = manifesto(sala, lang)
    return out


def _texto_manifesto(dados):
    return json.dumps(dados, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def garantir_manifestos():
    """Escreve os manifestos que divergirem. Devolve os caminhos."""
    mudou = []
    for path, dados in sorted(todos_manifestos().items()):
        full = os.path.join(RAIZ, path)
        texto = _texto_manifesto(dados)
        atual = (open(full, encoding="utf-8").read()
                 if os.path.exists(full) else None)
        if atual != texto:
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as f:
                f.write(texto)
            mudou.append(path)
    return mudou


def _href_relativo(pagina, alvo):
    """Href de `alvo` (arquivo na raiz do repo) visto de `pagina`."""
    base = posixpath.dirname(pagina) or "."
    return posixpath.relpath(alvo, base)


def _limpar_pwa_antigo(html):
    html = re.sub(r"<!-- PWA (?:SALA|CASA) AGAINDEX.*?<!-- /PWA (?:SALA|CASA) AGAINDEX -->\n?",
                  "", html, flags=re.S)
    html = re.sub(r'<link[^>]+rel=["\'](?:manifest|apple-touch-icon)["\'][^>]*>\n?',
                  "", html, flags=re.I)
    html = re.sub(
        r'<meta[^>]+name=["\'](?:theme-color|mobile-web-app-capable|'
        r'apple-mobile-web-app-capable|apple-mobile-web-app-title|'
        r'apple-mobile-web-app-status-bar-style)["\'][^>]*>\n?',
        "", html, flags=re.I)

    def _script(m):
        trecho = m.group(0)
        # o script da página de instalar também cuida do botão de um
        # toque: esse fica; registro simples/duplicado sai e o bloco
        # canônico abaixo registra uma vez só, no caminho certo.
        if "serviceWorker" in trecho and "beforeinstallprompt" not in trecho \
                and len(trecho) < 2000:
            return ""
        return trecho

    html = re.sub(r"<script[^>]*>.*?</script>", _script, html, flags=re.S | re.I)
    # página de instalar: o script do botão fica, mas o registro
    # duplicado sai (o bloco canônico registra uma vez só)
    html = re.sub(
        r"/\* registra o service worker[^*]*\*/\s*"
        r"if \('serviceWorker' in navigator\) \{\s*"
        r"navigator\.serviceWorker\.register\([^)]*\)"
        r"\.catch\(function \(\) \{\}\);\s*\}\s*",
        "", html)
    return html


def bloco_html(pagina, sala, lang, tipo):
    manifesto_href = _href_relativo(
        pagina, caminho_manifesto(sala["chave"], lang))
    if sala["icone"] == "casa":
        apple = _href_relativo(pagina, "icons/apple-touch-icon.png")
    else:
        apple = _href_relativo(
            pagina, f"icons/salas/{sala['icone']}-apple.png")
    sw = _href_relativo(pagina, "sw.js")
    curto = sala["nomes"][lang][1]
    rotulo = "SALA" if tipo == "sala" else "CASA"
    return "\n".join([
        f"<!-- PWA {rotulo} AGAINDEX (pwa_salas.py) -->",
        f'<link rel="manifest" href="{manifesto_href}">',
        f'<meta name="theme-color" content="{sala["cor"]}">',
        f'<link rel="apple-touch-icon" href="{apple}">',
        '<meta name="mobile-web-app-capable" content="yes">',
        '<meta name="apple-mobile-web-app-capable" content="yes">',
        f'<meta name="apple-mobile-web-app-title" content="{_html.escape(curto, quote=True)}">',
        "<script>if('serviceWorker' in navigator){"
        f"navigator.serviceWorker.register('{sw}',{{updateViaCache:'none'}})"
        ".then(function(r){return r.update();}).catch(function(){});}</script>",
        f"<!-- /PWA {rotulo} AGAINDEX -->",
    ])


SECAO_INSTALAR = {
    "pt": """<!-- PWA SALAS AGAINDEX (pwa_salas.py) -->
<section id="salas">
<h2><span class="onde">Uma sala, um ícone</span>Instalar só a sala que você usa</h2>
<p class="nota">Cada sala também instala sozinha: abra a sala que você
quer — por exemplo o <a href="../weatherfit.html">WeatherFit</a> — e
use o mesmo caminho de instalação do seu aparelho a partir dela. O
ícone nasce com o nome e a cara da sala e abre direto nela. Instalar a
partir da casa, como nesta página, abre a casa. Dá pra ter a casa e
várias salas lado a lado.</p>
<p class="nota">Limite honesto: alguns navegadores agrupam salas do
mesmo site ou mostram só uma opção de instalar. Se acontecer no seu
aparelho, o atalho continua abrindo a página de onde você instalou —
e a sala segue funcionando no navegador, sem instalar nada.</p>
</section>
<!-- /PWA SALAS AGAINDEX -->""",
    "en": """<!-- PWA SALAS AGAINDEX (pwa_salas.py) -->
<section id="salas">
<h2><span class="onde">One room, one icon</span>Install just the room you use</h2>
<p class="nota">Each room also installs on its own: open the room you
want — <a href="../../en/weatherfit.html">WeatherFit</a>, for example — and
use your device's same install path from there. The icon is born with
the room's name and face, and opens straight into it. Installing from
the house, as on this page, opens the house. You can keep the house
and several rooms side by side.</p>
<p class="nota">Honest limit: some browsers group rooms from the same
site, or show only one install option. If that happens on your
device, the shortcut still opens the page you installed from — and
the room keeps working in the browser, with nothing installed.</p>
</section>
<!-- /PWA SALAS AGAINDEX -->""",
    "ja": """<!-- PWA SALAS AGAINDEX (pwa_salas.py) -->
<section id="salas">
<h2><span class="onde">部屋ごとにアイコン</span>使う部屋だけ入れる</h2>
<p class="nota">各部屋は単独でも入れられます。入れたい部屋 —
たとえば<a href="../../ja/weatherfit.html">WeatherFit</a> — を開いて、
そのページから端末の同じ手順で入れてください。アイコンは部屋の
名前と顔で生まれ、その部屋を直接開きます。このページのように家から
入れると、家が開きます。家と複数の部屋を並べて置けます。</p>
<p class="nota">正直な限界：ブラウザによっては、同じサイトの部屋を
まとめたり、入れる選択肢を一つだけ表示したりします。その場合でも、
ショートカットは入れたページを開きます。部屋は入れなくても
ブラウザでそのまま使えます。</p>
</section>
<!-- /PWA SALAS AGAINDEX -->""",
}


def aplicar_html(html, path):
    """Aplica o bloco PWA da sala/casa. Idempotente; página fora do
    registro volta intacta."""
    if path not in PAGINAS:
        return html
    sala, lang, tipo = PAGINAS[path]
    novo = _limpar_pwa_antigo(html)
    bloco = bloco_html(path, sala, lang, tipo)
    if "</head>" in novo:
        novo = novo.replace("</head>", bloco + "\n</head>", 1)
    else:
        novo = bloco + "\n" + novo
    if tipo == "instalar":
        secao = SECAO_INSTALAR[lang]
        novo = re.sub(r"<!-- PWA SALAS AGAINDEX.*?<!-- /PWA SALAS AGAINDEX -->\n?",
                      "", novo, flags=re.S)
        if '<section id="depois">' in novo:
            novo = novo.replace('<section id="depois">',
                                secao + '\n<section id="depois">', 1)
        elif "</body>" in novo:
            novo = novo.replace("</body>", secao + "\n</body>", 1)
    return novo


def divergencias():
    """Manifestos e páginas que divergem do registro, sem escrever."""
    fora = []
    for path, dados in sorted(todos_manifestos().items()):
        full = os.path.join(RAIZ, path)
        atual = (open(full, encoding="utf-8").read()
                 if os.path.exists(full) else None)
        if atual != _texto_manifesto(dados):
            fora.append(path)
    for path in sorted(PAGINAS):
        full = os.path.join(RAIZ, path)
        if not os.path.exists(full):
            fora.append(path + " (falta)")
            continue
        atual = open(full, encoding="utf-8").read()
        if aplicar_html(atual, path) != atual:
            fora.append(path)
    return fora


def aplicar_tudo():
    mudou = garantir_manifestos()
    for path in sorted(PAGINAS):
        full = os.path.join(RAIZ, path)
        atual = open(full, encoding="utf-8").read()
        novo = aplicar_html(atual, path)
        if novo != atual:
            with open(full, "w", encoding="utf-8") as f:
                f.write(novo)
            mudou.append(path)
    return mudou


# --- ícones -----------------------------------------------------------

def _fonte(tamanho):
    from PIL import ImageFont
    for caminho in (
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc"):
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def _quadrado(im, foco=0.5):
    lado = min(im.size)
    x = int(foco * im.width - lado / 2)
    x = max(0, min(im.width - lado, x))
    y = (im.height - lado) // 2
    return im.crop((x, y, x + lado, y + lado))


def _rotular(im, rotulo, cor):
    """Faixa com o nome da sala embaixo do ícone (capa dividida ou
    sala sem capa própria): o ícone continua reconhecível na tela."""
    from PIL import ImageDraw
    if not rotulo:
        return im
    d = ImageDraw.Draw(im, "RGBA")
    altura = 92
    d.rectangle([0, im.height - altura, im.width, im.height],
                fill=(17, 17, 17, 225))
    tamanho = 54
    while tamanho > 20:
        fonte = _fonte(tamanho)
        caixa = d.textbbox((0, 0), rotulo, font=fonte)
        if caixa[2] - caixa[0] <= im.width - 36:
            break
        tamanho -= 4
    fonte = _fonte(tamanho)
    caixa = d.textbbox((0, 0), rotulo, font=fonte)
    x = (im.width - (caixa[2] - caixa[0])) // 2 - caixa[0]
    y = im.height - altura + (altura - (caixa[3] - caixa[1])) // 2 - caixa[1]
    d.text((x, y), rotulo, font=fonte, fill=(255, 255, 255, 255))
    return im


def _salvar_png(im, caminho):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    im.convert("RGB").quantize(colors=256, method=2).save(
        caminho, "PNG", optimize=True)


def gerar_icones():
    """Ícones 192/512/maskable/apple de cada sala, da capa dela.
    Sala sem capa usa o mascote da casa com faixa do nome."""
    from PIL import Image
    feitos = []
    for sala in SALAS:
        if sala["capa"]:
            fonte = Image.open(os.path.join(RAIZ, sala["capa"])).convert("RGB")
        else:
            fonte = Image.open(os.path.join(
                RAIZ, "icons/icon-512.png")).convert("RGB")
        base = _quadrado(fonte, sala["foco"]).resize((512, 512), Image.LANCZOS)
        if not sala["capa"]:
            # moldura na cor da sala pra separar do ícone da casa
            from PIL import ImageDraw
            d = ImageDraw.Draw(base)
            d.rectangle([0, 0, 511, 511], outline=sala["cor"], width=26)
        qualquer = _rotular(base.copy(), sala["rotulo"], sala["cor"])

        fundo = tuple(int(sala["fundo"][i:i + 2], 16) for i in (1, 3, 5))
        maskable = Image.new("RGB", (512, 512), fundo)
        miolo = base.resize((400, 400), Image.LANCZOS)
        maskable.paste(miolo, (56, 56))
        maskable = _rotular(maskable, sala["rotulo"], sala["cor"])

        destino = os.path.join(RAIZ, "icons", "salas")
        arquivos = {
            f"{sala['icone']}-512.png": qualquer,
            f"{sala['icone']}-192.png": qualquer.resize((192, 192),
                                                         Image.LANCZOS),
            f"{sala['icone']}-maskable-512.png": maskable,
            f"{sala['icone']}-apple.png": qualquer.resize((180, 180),
                                                           Image.LANCZOS),
        }
        for nome, im in arquivos.items():
            caminho = os.path.join(destino, nome)
            _salvar_png(im, caminho)
            feitos.append(os.path.relpath(caminho, RAIZ))
    return feitos


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "conferir"
    if cmd == "gerar-icones":
        feitos = gerar_icones()
        print(f"ícones gerados: {len(feitos)} arquivo(s)")
        return
    if cmd == "gerar":
        feitos = gerar_icones()
        print(f"ícones gerados: {len(feitos)} arquivo(s)")
        cmd = "aplicar"
    if cmd == "aplicar":
        mudou = aplicar_tudo()
        print(f"aplicado: {len(mudou)} arquivo(s)")
        for m in mudou:
            print(" ", m)
        return
    if cmd == "conferir":
        fora = divergencias()
        print(f"diverge: {len(fora)} arquivo(s)")
        for m in fora:
            print(" ", m)
        if fora:
            sys.exit(1)
        return
    print("uso: pwa_salas.py aplicar|conferir|gerar-icones|gerar",
          file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    main()
