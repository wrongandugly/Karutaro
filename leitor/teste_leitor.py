#!/usr/bin/env python3
"""Testes da família LEITOR (núcleo + marcadores + cidades +
piloto). Rodar da raiz do repo: python3 -m leitor.teste_leitor

Sem rede: tudo é fixture. O que cada grupo prova:
  - núcleo: charset por conteúdo (Shift_JIS de ministério
    decodifica), o portão de citação (verbatim presente entra;
    ausente não), o registro de fontes (só domínio registrado
    é oficial; nível não funde), as janelas e as frases;
  - marcadores: marcador literal inequívoco resolve (com a
    frase como citação); menção sem marcador NÃO resolve;
    conflito sim×nao NÃO resolve; pergunta de FAQ NÃO resolve;
    citação fora do texto não sai (a frase devolvida está no
    texto por construção — o portão reconferiu);
  - K1-v3 promovida: a regra da lista oficial do くるま旅
    casa só a forma 道の駅<nome> com município confirmando;
    falso amigo nomeado pelo lugar e konbini NÃO casam;
    ambíguo nunca aceita; o fato sai com as duas citações
    e a ressalva do programa;
  - cidades (o molde): plano de fixture executa nos três
    temas; fonte fora do registro estaciona; fato sem
    citação estaciona; nível nacional num plano de cidade
    estaciona (camadas não se fundem);
  - piloto: a conta da medição sobre fixtures (gabarito do
    olho pela regra da montagem; a estimativa de chamadas; o
    portão promovendo e parando).
"""

import copy
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))

from leitor import cidades, marcadores, nucleo, piloto  # noqa: E402

FALHAS = []


def check(nome, cond, detalhe=""):
    if cond:
        print(f"  ok: {nome}")
    else:
        print(f"  FALHOU: {nome} {detalhe}")
        FALHAS.append(nome)


# ---------------- núcleo ----------------
print("núcleo:")
sjis = "転入届は14日以内に届け出てください。".encode("cp932")
check("Shift_JIS decodifica pelo conteúdo",
      "転入届は14日以内" in nucleo.decodificar_html(
          sjis, "text/html; charset=Shift_JIS"))
check("meta charset também vale",
      "転入届は14日以内" in nucleo.decodificar_html(
          b'<meta charset="Shift_JIS">' + sjis))
utf8 = "営業時間：9:00〜20:00".encode("utf-8")
check("UTF-8 segue UTF-8",
      "営業時間" in nucleo.decodificar_html(utf8, "text/html"))

html = ("<html><head><style>.x{}</style></head><body>"
        "<p>ペット同伴 × です。</p><script>lixo()</script>"
        "<p>営業時間：9:00〜20:00</p></body></html>")
texto = nucleo.texto_de(html)
check("texto_de tira script/estilo",
      "lixo" not in texto and "ペット同伴" in texto)
check("citação presente confere",
      nucleo.citacao_presente("ペット同伴 × です。", texto))
check("citação ausente NÃO confere",
      not nucleo.citacao_presente("ドッグランがあります。", texto))
check("citação vazia NÃO confere",
      not nucleo.citacao_presente("", texto))

reg = nucleo.RegistroFontes([
    {"nivel": "nacional", "dominios": {"www.soumu.go.jp"}},
    {"nivel": "local", "dominios": {"www.city.exemplo.lg.jp"}},
])
check("registro: domínio nacional é oficial",
      reg.url_oficial("https://www.soumu.go.jp/x"))
check("registro: domínio estranho não é oficial",
      not reg.url_oficial("https://exemplo.com/x"))
check("registro: nível local confere no domínio local",
      reg.nivel_confere("local", "https://www.city.exemplo.lg.jp/a"))
check("registro: nível local NÃO nasce de órgão nacional",
      not reg.nivel_confere("local", "https://www.soumu.go.jp/a"))
check("registro: nível desconhecido não confere",
      not reg.nivel_confere("estadual", "https://www.soumu.go.jp/a"))

janelas = nucleo.janelas("aaa ペット bbb ペット ccc", ["ペット"],
                         raio=3)
check("janelas ao redor do termo", len(janelas) == 1
      and "ペット" in janelas[0][1])
frases = nucleo.frases("営業時間は9時です。ペット同伴 × です")
check("frases separa nas fronteiras", len(frases) == 2)

# ---------------- marcadores ----------------
print("marcadores:")
r = marcadores.resolver_tema(
    "当駅はペット同伴 × です。ご了承ください。", "dog")
check("dog: ペット同伴 × resolve NÃO",
      r and r["verdict"] == "nao" and "ペット同伴" in r["quote"])
r = marcadores.resolver_tema(
    "ドッグランあります。愛犬とお楽しみください。", "dog")
check("dog: ドッグランあります resolve SIM",
      r and r["verdict"] == "sim")
r = marcadores.resolver_tema(
    "ペット連れのお客様にも好評なテラス席もございます。", "dog")
check("dog: menção sem marcador NÃO resolve", r is None)
r = marcadores.resolver_tema(
    "ペット同伴可。ただしレストラン内はペット同伴 × です。", "dog")
check("dog: conflito sim×nao NÃO resolve", r is None)
r = marcadores.resolver_tema(
    "ペット同伴はできますか？お問い合わせください。", "dog")
check("dog: pergunta de FAQ NÃO resolve", r is None)
r = marcadores.resolver_tema(
    "車中泊は禁止です。駐車場での宿泊はご遠慮ください。", "shachuhaku")
check("shachuhaku: 車中泊禁止 resolve NÃO",
      r and r["verdict"] == "nao")
r = marcadores.resolver_tema(
    "車中泊もできます。夜間は静かにお願いします。", "shachuhaku")
check("shachuhaku: 車中泊できます resolve SIM",
      r and r["verdict"] == "sim")
r = marcadores.resolver_tema(
    "車中泊のマナーについてのお願いです。", "shachuhaku")
check("shachuhaku: menção sem marcador NÃO resolve", r is None)
r = marcadores.resolver_tema(
    "日帰り温泉あります。入浴料700円です。", "onsen")
check("onsen: 日帰り温泉あります resolve SIM",
      r and r["verdict"] == "sim")
r = marcadores.resolver_tema(
    "浅虫温泉駅から徒歩5分です。", "onsen")
check("onsen: nome de lugar com 温泉 NÃO resolve", r is None)
amb = marcadores.ambiguos("ペット連れ歓迎の駅です。")
check("ambíguo: menção sem marcador é dúvida contada",
      amb == ["dog"])
res = marcadores.resolver(
    "ペット同伴 × です。車中泊は禁止です。")
check("resolver: dois temas na mesma página",
      {x["tema"] for x in res} == {"dog", "shachuhaku"})
for x in res:
    check("citação do marcador está no texto (portão)",
          nucleo.citacao_presente(
              x["quote"],
              "ペット同伴 × です。車中泊は禁止です。"))

# ---------------- K1-v3 promovida (くるま旅, lista oficial) ----------------
print("K1-v3 (promovida 2026-12-07):")
LISTA_K1 = """くるま旅施設一覧
RVパーク 道の駅ならは
福島県双葉郡楢葉町山田岡字大堤入22番地の1
RVパーク 道の駅しらぬか 恋問館
北海道白糠郡白糠町恋問3丁目2番地1
ＲＶパーク応徳温泉 道の駅六合
群馬県吾妻郡中之条町小雨21-1
コンビニRVパーク ローソン とみうら店
千葉県南房総市富浦町原岡
RVパークみちのくはしかみ
青森県三戸郡階上町道仏字笹畑53-15
RVパーク 道の駅あいおい
北海道網走郡津別町字相生
RVパーク 道の駅あいおい
青森県青森市浪岡大字"""
r = marcadores.casar_lista_kurumatabi_v3("ならは", "双葉郡楢葉町",
                                         LISTA_K1)
check("K1-v3: 道の駅ならは casa (a estação nova do piloto)",
      r["estado"] == "casa"
      and "ならは" in r["entrada"]["instalacao"])
r = marcadores.casar_lista_kurumatabi_v3("六合", "吾妻郡中之条町",
                                         LISTA_K1)
check("K1-v3: nome curto embutido casa (応徳温泉 道の駅六合)",
      r["estado"] == "casa")
r = marcadores.casar_lista_kurumatabi_v3("はしかみ", "三戸郡階上町",
                                         LISTA_K1)
check("K1-v3: falso amigo nomeado pelo LUGAR NÃO casa",
      r["estado"] == "fora")
r = marcadores.casar_lista_kurumatabi_v3("とみうら", "南房総市",
                                         LISTA_K1)
check("K1-v3: estacionamento de konbini NÃO casa",
      r["estado"] == "fora")
r = marcadores.casar_lista_kurumatabi_v3("あいおい", "網走郡津別町",
                                         LISTA_K1)
check("K1-v3: homônima de outro município não bloqueia",
      r["estado"] == "casa" and r["homonimas"] == 1)
LISTA_K1_AMB = """RVパーク 道の駅あいおい
北海道網走郡津別町字相生
RVパークsmart 道の駅あいおい
北海道網走郡津別町字達美"""
r = marcadores.casar_lista_kurumatabi_v3("あいおい", "網走郡津別町",
                                         LISTA_K1_AMB)
check("K1-v3: duas confirmadas no mesmo município = ambíguo",
      r["estado"] == "ambiguo")
f = marcadores.fato_kurumatabi("ならは", "双葉郡楢葉町", LISTA_K1)
check("K1-v3: o fato é o programa JRVA, nunca PODE seco",
      f and f["fato"] == "membro do programa くるま旅 (JRVA)"
      and f["regra"] == "K1-v3")
check("K1-v3: cadeia de duas citações + ressalva visível",
      f and len(f["citacoes"]) == 2
      and "ならは" in f["citacoes"][0]["texto"]
      and f["citacoes"][1]["texto"] == marcadores.KURUMATABI_DEFINICAO
      and f["ressalva"] == marcadores.KURUMATABI_RESSALVA)
check("K1-v3: sem casamento, sem fato (falso amigo e ambíguo)",
      marcadores.fato_kurumatabi("はしかみ", "三戸郡階上町",
                                 LISTA_K1) is None
      and marcadores.fato_kurumatabi("あいおい", "網走郡津別町",
                                     LISTA_K1_AMB) is None)

# ---------------- cidades (o molde) ----------------
print("cidades (molde):")
REGISTRO = {"cidade": "Exemplópolis",
            "dominio": "www.city.exemplo.lg.jp",
            "temas": ["mudanca", "lixo", "my_number"]}
PAGINA = ("転入届は、転入した日から14日以内に市民課へ"
          "届け出てください。ごみは燃やせるごみを月曜日と"
          "木曜日に出してください。")
PLANO = {"itens": [
    {"procedimento": "mudanca_endereco", "rotulo": "Mudança",
     "nivel": "local", "orgao": "市民課", "campo": "prazo",
     "valor": "14 dias", "veredito": "registrado",
     "citacao": "転入届は、転入した日から14日以内に市民課へ届け出てください",
     "fonte": "site oficial da cidade",
     "url": "https://www.city.exemplo.lg.jp/mudanca",
     "tema": "mudanca"},
    {"procedimento": "coleta_lixo", "rotulo": "Lixo",
     "nivel": "local", "orgao": "環境課", "campo": "dias",
     "valor": "segunda e quinta", "veredito": "registrado",
     "citacao": "ごみは燃やせるごみを月曜日と木曜日に出してください",
     "fonte": "site oficial da cidade",
     "url": "https://www.city.exemplo.lg.jp/lixo",
     "tema": "lixo"},
    {"procedimento": "my_number_balcão", "rotulo": "My Number",
     "nivel": "local", "orgao": "市民課", "campo": "taxa",
     "valor": "", "veredito": "nao_diz", "citacao": "",
     "fonte": "site oficial da cidade",
     "url": "https://www.city.exemplo.lg.jp/mudanca",
     "tema": "my_number"},
    {"procedimento": "mudanca_endereco", "rotulo": "Mudança",
     "nivel": "local", "orgao": "市民課", "campo": "taxa",
     "valor": "300円", "veredito": "registrado",
     "citacao": "手数料は300円です",
     "fonte": "site oficial da cidade",
     "url": "https://www.city.exemplo.lg.jp/mudanca",
     "tema": "mudanca"},
    {"procedimento": "mudanca_endereco", "rotulo": "Mudança",
     "nivel": "nacional", "orgao": "総務省", "campo": "prazo",
     "valor": "14 dias", "veredito": "registrado",
     "citacao": "転入届は、転入した日から14日以内に市民課へ届け出てください",
     "fonte": "órgão nacional",
     "url": "https://www.city.exemplo.lg.jp/mudanca",
     "tema": "mudanca"},
    {"procedimento": "coleta_lixo", "rotulo": "Lixo",
     "nivel": "local", "orgao": "環境課", "campo": "dias",
     "valor": "x", "veredito": "registrado", "citacao": "x",
     "fonte": "blog", "url": "https://blog.exemplo.com/lixo",
     "tema": "lixo"},
]}


def buscar_fixture(url):
    return f"<html><body><p>{PAGINA}</p></body></html>"


fatos, est, stats = cidades.executar_plano(
    REGISTRO, PLANO, buscar_fn=buscar_fixture, hoje="2026-12-03")
check("molde: 3 fatos entram (2 registrados + 1 NÃO DIZ)",
      stats["fatos"] == 3 and stats["nao_diz"] == 1, str(stats))
motivos = {e["motivo"] for e in est}
check("molde: citação inventada estaciona",
      "CITACAO_NAO_CONFERE" in motivos, str(motivos))
check("molde: nível nacional em cidade estaciona (ESQUEMA)",
      "ESQUEMA" in motivos, str(motivos))
check("molde: fonte fora do registro estaciona",
      "FONTE_NAO_OFICIAL" in motivos, str(motivos))
check("molde: fato grava cidade e tema",
      all(f["cidade"] == "Exemplópolis" and f["tema"]
          for f in fatos))
check("molde: registro inválido é recusado",
      cidades.validar_registro({"cidade": "", "dominio": "",
                                "temas": ["praia"]}) != [])

# ---------------- piloto (a conta, em fixture) ----------------
print("piloto:")
ENTREGA = {
    "want_number": 999, "want_what": "道の駅 teste (県市)",
    "eye_calls": 8,
    "places": [{
        "layer": "oficial", "url": "https://exemplo.jp/",
        "read_pages": ["https://exemplo.jp/",
                       "https://exemplo.jp/facility"],
        "answers": [
            {"criterion": "onsen", "verdict": "sim",
             "quote": "日帰り温泉あります"},
            {"criterion": "car_sleep", "verdict": "nao_diz",
             "quote": ""},
            {"criterion": "dog", "verdict": "nao",
             "quote": "ペット同伴 ×"},
            {"criterion": "closed", "verdict": "nao",
             "quote": "営業時間：9:00〜20:00"},
        ]}],
}
PAGINAS = {
    "https://exemplo.jp/": (
        "<html><body><p>ペット同伴 × です。"
        "車中泊は禁止です。日帰り温泉あります。"
        "入浴料700円です。</p></body></html>"),
    "https://exemplo.jp/facility": (
        "<html><body><p>アクセス：駅から徒歩5分です。"
        "</p></body></html>"),
}
med = piloto.medir_estacao(ENTREGA, lambda u: PAGINAS[u])
check("piloto: os 3 temas resolvem nas 2 páginas",
      all(c["texto"] for c in med["comparacoes"]))
check("piloto: estimativa poupa a 2a página pro olho",
      piloto.estimativa_chamadas(med) == 4,
      str(piloto.estimativa_chamadas(med)))
res = piloto.avaliar([med], {
    "divergencias_opostas_max": 0, "concordancia_min_pct": 98,
    "economia_min_pct": 25, "citacao_gate_pct": 100})
check("piloto: portão promove quando tudo confere",
      res["promovido"], str(res["motivos_se_parou"]))
check("piloto: estação concluída pelo texto conta",
      res["estacoes_concluidas_texto"] == 1)
ruim = copy.deepcopy(ENTREGA)
ruim["places"][0]["answers"][2]["verdict"] = "sim"  # olho diz sim
ruim["places"][0]["answers"][2]["quote"] = "ペット同伴可"
med_ruim = piloto.medir_estacao(ruim, lambda u: PAGINAS[u])
res_ruim = piloto.avaliar([med_ruim], {
    "divergencias_opostas_max": 0, "concordancia_min_pct": 98,
    "economia_min_pct": 25, "citacao_gate_pct": 100})
check("piloto: divergência oposta PARA o portão",
      not res_ruim["promovido"]
      and len(res_ruim["divergencias_opostas"]) == 1)
check("piloto: veredito do olho ignora via determinística",
      piloto.veredito_do_olho(
          {"places": [{"layer": "oficial", "answers": [
              {"criterion": "dog", "verdict": "sim",
               "quote": "x", "via": "parser-icone"},
              {"criterion": "dog", "verdict": "nao_diz",
               "quote": ""}]}]}, "dog") == "nao_diz")

print()
if FALHAS:
    print(f"TESTE LEITOR: {len(FALHAS)} FALHA(S): {FALHAS}")
    raise SystemExit(1)
print("TESTE LEITOR: tudo verde")
