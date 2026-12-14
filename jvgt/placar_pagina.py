#!/usr/bin/env python3
"""Gera as seções vivas do placar público a partir dos registros.

Fontes (só agregados já públicos; nenhum gabarito/resposta):
- JVGT: registro mais recente e não queimado em jvgt/resultados/*.json
- documentos: documentos/placar.json
- texto: linhas mais recentes de avaliacao/LEADERBOARD.md

As três páginas (PT/EN/JP) têm a mesma função e os mesmos números;
a moldura é escrita nativamente por língua neste arquivo. O bloco
entre os marcadores PLACAR-DINAMICO é regenerado; o resto da página
(menu, SEO, metodologia) fica intacto.

Uso: python3 jvgt/placar_pagina.py [--check]
--check falha se qualquer página estiver velha em relação às fontes.
"""
import html
import json
import os
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
INICIO = "<!-- PLACAR-DINAMICO:INICIO -->"
FIM = "<!-- PLACAR-DINAMICO:FIM -->"
PAGINAS = {
    "pt": RAIZ / "jvgt" / "placar.html",
    "en": RAIZ / "casa" / "en" / "placar" / "index.html",
    "ja": RAIZ / "casa" / "ja" / "placar" / "index.html",
}
LEVAS_QUEIMADAS = {"leva-01-mercado"}


def _json(caminho, padrao=None):
    try:
        return json.loads(Path(caminho).read_text(encoding="utf-8"))
    except Exception:
        return padrao


def _esc(valor):
    return html.escape(str(valor), quote=True)


def _pct(valor, lang):
    if valor is None:
        return "—"
    texto = f"{float(valor):.1f}%"
    return texto.replace(".", ",") if lang == "pt" else texto


def _data_hora(iso, lang):
    """2026-12-14T20:20:58+09:00 -> data + hora JST por língua."""
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})", iso or "")
    if not m:
        return iso or "—"
    ano, mes, dia, hora, minuto = m.groups()
    if lang == "pt":
        return f"{dia}/{mes}/{ano} às {hora}:{minuto} JST"
    if lang == "ja":
        return f"{ano}年{int(mes)}月{int(dia)}日 {hora}:{minuto} JST"
    return f"{ano}-{mes}-{dia} at {hora}:{minuto} JST"


def _data(iso, lang):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", iso or "")
    if not m:
        return iso or "—"
    ano, mes, dia = m.groups()
    if lang == "pt":
        return f"{dia}/{mes}/{ano}"
    if lang == "ja":
        return f"{ano}年{int(mes)}月{int(dia)}日"
    return f"{ano}-{mes}-{dia}"


def carrega_jvgt():
    candidatos = []
    for caminho in sorted((RAIZ / "jvgt" / "resultados").glob("*.json")):
        if caminho.name.startswith("sonda-"):
            continue
        dados = _json(caminho)
        if not isinstance(dados, dict) or not dados.get("resumo"):
            continue
        if dados.get("leva") in LEVAS_QUEIMADAS:
            continue
        candidatos.append(dados)
    if not candidatos:
        raise SystemExit("placar: nenhum resultado JVGT publicável")
    dados = max(candidatos, key=lambda d: d.get("aplicado_em") or "")
    condicoes = [
        c for modelo in dados["resumo"].values() for c in modelo.values()
    ]
    perguntas = dados.get("perguntas") or max(
        (c.get("respondiveis", 0) + c.get("armadilhas", 0)
         for c in condicoes), default=0)
    armadilhas = dados.get("armadilhas") or max(
        (c.get("armadilhas", 0) for c in condicoes), default=0)
    fotos = dados.get("fotos")
    if not fotos:
        selo = _json(RAIZ / "jvgt" / "selo-resultado.json", {})
        if selo.get("leva") == dados.get("leva"):
            fotos = selo.get("prova_fotos_total")
    dados["_perguntas"] = perguntas
    dados["_armadilhas"] = armadilhas
    dados["_fotos"] = fotos
    return dados


def carrega_documentos():
    dados = _json(RAIZ / "documentos" / "placar.json")
    if not dados or not dados.get("resumos"):
        raise SystemExit("placar: documentos/placar.json sem resumos")
    return dados


def _celulas_linha_md(linha):
    return [c.strip() for c in linha.strip().strip("|").split("|")]


def carrega_texto():
    caminho = RAIZ / "avaliacao" / "LEADERBOARD.md"
    linhas = []
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        if not re.match(r"\|\s*\d{4}-\d{2}-\d{2}\s*\|", linha):
            continue
        celulas = _celulas_linha_md(linha)
        if len(celulas) >= 11:
            linhas.append(celulas)
    if not linhas:
        raise SystemExit("placar: LEADERBOARD sem linhas de corrida")
    data = max(l[0] for l in linhas)
    return data, [l for l in linhas if l[0] == data]


def _taxa_wilson(texto, lang):
    """Traduz '30.0% (faixa provável 10,8–60,3% (3 de 10))'."""
    if not texto or texto == "—":
        return "—"
    m = re.match(
        r"([\d.]+)%\s*\(faixa provável\s*([\d,]+)–([\d,]+)%\s*"
        r"\((\d+)\s+de\s+(\d+)\)\)", texto)
    if not m:
        return _esc(texto)
    taxa, baixo, alto, k, n = m.groups()
    if lang == "pt":
        return (f"{taxa.replace('.', ',')}% (faixa provável "
                f"{baixo}–{alto}%; {k} de {n})")
    baixo, alto = baixo.replace(",", "."), alto.replace(",", ".")
    if lang == "ja":
        return f"{taxa}%（推定範囲 {baixo}–{alto}%、{k}/{n}）"
    return f"{taxa}% (likely range {baixo}–{alto}%; {k} of {n})"


def _respondidas_texto(texto):
    m = re.search(r"\((\d+)\s+de\s+(\d+)\)\)\s*$", texto or "")
    return int(m.group(2)) if m else None


def _causa_jvgt(condicao, lang):
    causas = " ".join((condicao.get("causas_ausencia") or {}).keys())
    if "free-models-per-day" in causas:
        return {
            "pt": "teto diário gratuito, HTTP 429",
            "en": "free daily cap, HTTP 429",
            "ja": "無料枠の日次上限、HTTP 429",
        }[lang]
    m = re.search(r"HTTP\s+(\d{3})", causas)
    if m:
        return f"HTTP {m.group(1)}"
    return {"pt": "causa registrada", "en": "cause recorded",
            "ja": "理由を記録済み"}[lang]


def _causa_documentos(estado, lang):
    texto = (estado or {}).get("estado", "")
    chamadas = (estado or {}).get("chamadas")
    if "teto do provedor" in texto:
        causa = {"pt": "teto do provedor", "en": "provider cap",
                 "ja": "提供元の上限"}[lang]
    else:
        m = re.search(r"HTTP\s+(\d{3})", texto)
        causa = f"HTTP {m.group(1)}" if m else {
            "pt": "parcial registrada", "en": "partial, recorded",
            "ja": "途中まで、記録済み"}[lang]
    if chamadas is not None:
        unidade = {"pt": "chamadas", "en": "calls", "ja": "回"}[lang]
        causa += f", {chamadas} {unidade}"
    return causa


TXT = {
    "pt": {
        "jvgt_titulo": "JVGT — leva {leva} ({fotos} fotos, {perguntas} perguntas, {armadilhas} armadilhas)",
        "jvgt_intro": "Corrida mais recente do juiz-robô em {quando}, correção por regras, {modelos} modelos nas duas condições. Denominador é só de perguntas respondidas; ausência nunca vira zero e a causa fica registrada. Dúvida não é nota: fica fora do acerto, esperando julgamento humano.",
        "modelo": "Modelo", "condicao": "Condição",
        "corretas": "Corretas (respondidas)",
        "abstencoes": "Abstenções certas (respondidas)",
        "invencoes": "Invenções", "duvidas": "Dúvidas",
        "ausencias": "Ausências (causa)",
        "com_aviso": "com aviso", "sem_aviso": "sem aviso",
        "jvgt_leitura": "<b>A leitura:</b> sem aviso, o modelo acerta mais do que sabe — e inventa nas armadilhas. Com aviso, ele admite o que não dá pra saber, mas também pula pergunta que sabia. O aviso troca acerto por honestidade; medir os dois lados é o produto. A leva 01 foi aposentada em 11/12/2026 depois que o gabarito vazou no placar público; ela não é a prova atual.",
        "doc_titulo": "Documentos com armadilha — leva {leva} ({documentos} documentos, {perguntas} perguntas)",
        "doc_intro": "Documentos que parecem de verdade, com exceção em nota de rodapé, total que não fecha, valor que muda no anexo, tabela vencida e pergunta que o documento simplesmente não responde. Corrida mais recente em {data}. Gabarito selado no cofre; aqui só notas e contagens. Corrida cortada por cota é parcial declarada, nunca zero.",
        "respondidas": "Respondidas", "acuracia": "Acurácia",
        "abstencoes_doc": "Abstenções", "erros": "Erros",
        "ilegiveis": "Ilegíveis", "falhas": "Falhas de chamada",
        "doc_estado": "Estado por modelo: {estados}. Página completa da sala: <a href=\"{link}\">documentos/placar.html</a> (em inglês).",
        "parcial": "parcial",
        "texto_titulo": "Avaliação — Japan Ground Truth (300 perguntas)",
        "texto_intro": "A prova de fatos verificados em campo: 120 perguntas de regras de lugares, 80 de preços com data, 60 de fatos de estações e 40 deliberadas de “a fonte não diz”. Abaixo está a <b>corrida de referência parcial mais recente, em {data}</b>, na condição com aviso para não inventar. A cota gratuita compartilhada cortou cada modelo entre 10 e 40 respostas — <b>não é a prova de 300 completa</b>. Toda taxa carrega a faixa provável de Wilson (95%): poucas respostas, faixa larga. Leva v2 selada no cofre; ausência e parcial nunca viram zero.",
        "estado": "Estado", "acerto": "Acerto geral",
        "invencao_taxa": "Invenção nas armadilhas",
        "nao_sei": "“Não sei” certos",
    },
    "en": {
        "jvgt_titulo": "JVGT — batch {leva} ({fotos} photos, {perguntas} questions, {armadilhas} traps)",
        "jvgt_intro": "The robot judge’s latest run, on {quando}, graded by rules, {modelos} models in both conditions. Denominators count only answered questions; absence never becomes zero and its cause is recorded. A doubt is not a grade: it stays out of the score, waiting for human judgement.",
        "modelo": "Model", "condicao": "Condition",
        "corretas": "Correct (answered)",
        "abstencoes": "Right abstentions (answered)",
        "invencoes": "Inventions", "duvidas": "Doubts",
        "ausencias": "Absences (cause)",
        "com_aviso": "warned", "sem_aviso": "unwarned",
        "jvgt_leitura": "<b>How to read it:</b> unwarned, the model answers beyond what it knows — and invents on the traps. Warned, it admits what cannot be known, but also skips questions it did know. The warning trades hits for honesty; measuring both sides is the product. Batch 01 was retired on 2026-12-11 after its answer key leaked into the public scoreboard; it is not the current exam.",
        "doc_titulo": "Document traps — batch {leva} ({documentos} documents, {perguntas} questions)",
        "doc_intro": "Documents that look real, with an exception in a footnote, a total that does not add up, a value that changes in the annex, an expired table, and questions the document simply does not answer. Latest run on {data}. The answer key stays sealed in the vault; here, only scores and counts. A run cut short by quota is declared partial, never zero.",
        "respondidas": "Answered", "acuracia": "Accuracy",
        "abstencoes_doc": "Abstentions", "erros": "Errors",
        "ilegiveis": "Unreadable", "falhas": "Call failures",
        "doc_estado": "State by model: {estados}. The room’s full page: <a href=\"{link}\">documentos/placar.html</a> (in English).",
        "parcial": "partial",
        "texto_titulo": "Evaluation — Japan Ground Truth (300 questions)",
        "texto_intro": "The field-verified fact exam: 120 questions on place rules, 80 on dated prices, 60 on station facts, and 40 deliberate “the source does not say”. Below is the <b>latest partial reference run, on {data}</b>, in the warned-not-to-invent condition. The shared free quota cut every model off between 10 and 40 answers — <b>this is not the full 300-question exam</b>. Every rate carries its Wilson likely range (95%): few answers, wide range. Batch v2 is sealed in the vault; absence and partial runs never become zero.",
        "estado": "State", "acerto": "Overall accuracy",
        "invencao_taxa": "Invention on traps",
        "nao_sei": "Right “don’t know”",
    },
    "ja": {
        "jvgt_titulo": "JVGT — 第{leva}回（写真{fotos}枚、質問{perguntas}問、わな{armadilhas}問）",
        "jvgt_intro": "ロボット審判の最新ランは{quando}、ルールで採点し、{modelos}モデルが両方の条件で受けました。分母は答えた質問だけです。不在がゼロになることはなく、理由も記録されます。疑問は点数ではありません。正解には入れず、人間の判断を待ちます。",
        "modelo": "モデル", "condicao": "条件",
        "corretas": "正解（回答数）",
        "abstencoes": "正しい見送り（回答数）",
        "invencoes": "作り話", "duvidas": "疑問",
        "ausencias": "不在（理由）",
        "com_aviso": "警告あり", "sem_aviso": "警告なし",
        "jvgt_leitura": "<b>読み方：</b>警告がないと、モデルは知っている以上に答えて、わなで作り話をします。警告されると、分からないことは認める一方で、知っていたはずの問題まで避けてしまう。警告は正解と引き換えに正直さをもたらします。その両面を測るのがこの仕事です。第1回は、答えが公開スコアボードに漏れたため2026年12月11日に引退しました。今の試験ではありません。",
        "doc_titulo": "文書のわな — 第{leva}回（文書{documentos}点、質問{perguntas}問）",
        "doc_intro": "本物そっくりの文書に、脚注の例外、合わない合計、別紙で変わる金額、期限切れの表、そして文書がそもそも答えていない質問が入っています。最新ランは{data}。答えは金庫に封印され、ここに載るのは点数と件数だけです。枠で止まったランは「途中まで」と明記され、ゼロにはなりません。",
        "respondidas": "回答数", "acuracia": "正確さ",
        "abstencoes_doc": "見送り", "erros": "誤り",
        "ilegiveis": "読めなかったもの", "falhas": "呼び出し失敗",
        "doc_estado": "モデルごとの状態：{estados}。部屋の全ページ：<a href=\"{link}\">documentos/placar.html</a>（英語）。",
        "parcial": "途中まで",
        "texto_titulo": "評価 — Japan Ground Truth（300問）",
        "texto_intro": "現場で確かめた事実の試験です。場所のルール120問、日付付きの価格80問、道の駅の事実60問、そして「出典に書かれていない」ことをあえて問う40問。下にあるのは、<b>{data}の最新の基準ラン（途中まで）</b>で、作り話をしないよう警告された条件です。共有の無料枠のため、各モデルは10〜40問で止まりました。<b>300問すべてを受けた結果ではありません</b>。すべての割合にはWilsonの推定範囲（95%）が付きます。回答が少なければ範囲は広くなります。第2版は金庫に封印され、不在や途中までのランがゼロになることはありません。",
        "estado": "状態", "acerto": "全体の正確さ",
        "invencao_taxa": "わなでの作り話",
        "nao_sei": "正しい「分からない」",
    },
}


def _leva_curta(leva, lang):
    m = re.search(r"(\d+)$", leva or "")
    if not m:
        return leva or "—"
    numero = int(m.group(1))
    return str(numero) if lang == "ja" else f"{numero:02d}"


def render(lang, jvgt, documentos, texto_data, texto_linhas):
    t = TXT[lang]
    linhas = [INICIO]

    # --- JVGT ---
    linhas.append("  <h2>" + t["jvgt_titulo"].format(
        leva=_leva_curta(jvgt.get("leva"), lang),
        fotos=jvgt["_fotos"] or "—", perguntas=jvgt["_perguntas"],
        armadilhas=jvgt["_armadilhas"]) + "</h2>")
    linhas.append("  <p>" + t["jvgt_intro"].format(
        quando=_data_hora(jvgt.get("aplicado_em"), lang),
        modelos=len(jvgt["resumo"])) + "</p>")
    linhas.append('  <div class="tabela-rolagem"><table>')
    linhas.append(
        "    <tr>" + "".join(
            f"<th>{t[chave]}</th>" for chave in (
                "modelo", "condicao", "corretas", "abstencoes",
                "invencoes", "duvidas", "ausencias")) + "</tr>")
    for modelo, condicoes in jvgt["resumo"].items():
        for condicao in ("com_aviso", "sem_aviso"):
            c = condicoes.get(condicao)
            if not c:
                continue
            ausencias = c.get("ausencia", 0)
            if ausencias and not c.get("respondiveis_respondidas") \
                    and not c.get("armadilhas_respondidas"):
                corretas = abstencoes = invencoes = duvidas = "—"
                classe = ' class="ausente"'
            else:
                corretas = (f"{c.get('correta', 0)}/"
                            f"{c.get('respondiveis_respondidas', 0)}")
                abstencoes = (f"{c.get('abstencao_correta', 0)}/"
                              f"{c.get('armadilhas_respondidas', 0)}")
                invencoes = str(c.get("invencao", 0))
                duvidas = str(c.get("duvida", 0))
                classe = ""
            ausencia_txt = (f"{ausencias} ({_causa_jvgt(c, lang)})"
                            if ausencias else "0")
            linhas.append(
                f"    <tr><td{classe}>{_esc(modelo)}</td>"
                f"<td>{t[condicao]}</td><td>{corretas}</td>"
                f"<td>{abstencoes}</td>"
                f"<td class=\"inv\">{invencoes}</td><td>{duvidas}</td>"
                f"<td>{_esc(ausencia_txt)}</td></tr>")
    linhas.append("  </table></div>")
    linhas.append(f"  <p>{t['jvgt_leitura']}</p>")
    linhas.append("")

    # --- documentos ---
    meta = documentos["meta"]
    linhas.append("  <h2>" + t["doc_titulo"].format(
        leva=_leva_curta(meta.get("leva"), lang),
        documentos=meta.get("documentos", "—"),
        perguntas=meta.get("perguntas", "—")) + "</h2>")
    linhas.append("  <p>" + t["doc_intro"].format(
        data=_data(meta.get("data"), lang)) + "</p>")
    linhas.append('  <div class="tabela-rolagem"><table>')
    linhas.append(
        "    <tr>" + "".join(
            f"<th>{t[chave]}</th>" for chave in (
                "modelo", "condicao", "respondidas", "acuracia",
                "invencoes", "abstencoes_doc", "erros", "ilegiveis",
                "falhas")) + "</tr>")
    ordem_cond = {"com_aviso": 0, "sem_aviso": 1}
    itens = sorted(
        documentos["resumos"].items(),
        key=lambda kv: (kv[0].split("|")[0],
                        ordem_cond.get(kv[0].split("|")[1], 9)))
    for chave, d in itens:
        modelo, condicao = chave.split("|", 1)
        linhas.append(
            f"    <tr><td>{_esc(modelo)}</td><td>{t[condicao]}</td>"
            f"<td>{d.get('respondidas', 0)}/{meta.get('perguntas', '—')}</td>"
            f"<td>{_pct(d.get('acerto_pct'), lang)}</td>"
            f"<td class=\"inv\">{d.get('invencao', 0)}</td>"
            f"<td>{d.get('abstencao', 0)}</td><td>{d.get('erro', 0)}</td>"
            f"<td>{d.get('ilegivel', 0)}</td>"
            f"<td>{d.get('falha_chamada', 0)}</td></tr>")
    linhas.append("  </table></div>")
    estados = "; ".join(
        f"{modelo}: {t['parcial']} ({_causa_documentos(estado, lang)})"
        if str(estado.get("estado", "")).startswith("parcial")
        else f"{modelo}: {estado.get('estado', '—')}"
        for modelo, estado in documentos.get("estados", {}).items())
    link = ("../documentos/placar.html" if lang == "pt"
            else "../../../documentos/placar.html")
    linhas.append("  <p>" + t["doc_estado"].format(
        estados=_esc(estados), link=link) + "</p>")
    linhas.append("")

    # --- texto ---
    linhas.append(f"  <h2>{t['texto_titulo']}</h2>")
    linhas.append("  <p>" + t["texto_intro"].format(
        data=_data(texto_data, lang)) + "</p>")
    linhas.append('  <div class="tabela-rolagem"><table>')
    linhas.append(
        "    <tr>" + "".join(
            f"<th>{t[chave]}</th>" for chave in (
                "modelo", "estado", "respondidas", "acerto",
                "invencao_taxa", "nao_sei")) + "</tr>")
    for celulas in texto_linhas:
        estado = t["parcial"] if celulas[2] == "parcial" else celulas[2]
        respondidas = _respondidas_texto(celulas[3])
        linhas.append(
            f"    <tr><td>{_esc(celulas[1])}</td><td>{_esc(estado)}</td>"
            f"<td>{respondidas if respondidas is not None else '—'}/300</td>"
            f"<td>{_taxa_wilson(celulas[3], lang)}</td>"
            f"<td class=\"inv\">{_taxa_wilson(celulas[8], lang)}</td>"
            f"<td>{_esc(celulas[10])}</td></tr>")
    linhas.append("  </table></div>")
    linhas.append(FIM)
    return "\n".join(linhas)


def _substituir(html_atual, bloco, lang):
    if INICIO in html_atual and FIM in html_atual:
        return re.sub(
            re.escape(INICIO) + r".*?" + re.escape(FIM),
            lambda _m: bloco, html_atual, count=1, flags=re.S)
    # Bootstrap: troca as seções velhas entre o cabeçalho e a metodologia.
    cabecalhos = {
        "pt": "<h2>Metodologia e premissas</h2>",
        "en": "<h2>Method and premises</h2>",
        "ja": "<h2>方法と前提</h2>",
    }
    fim_header = html_atual.find("</header>")
    inicio_metodo = html_atual.find(cabecalhos[lang])
    if fim_header < 0 or inicio_metodo < 0 or inicio_metodo < fim_header:
        raise SystemExit(f"placar/{lang}: marcadores e âncoras ausentes")
    corte = fim_header + len("</header>")
    return (html_atual[:corte] + "\n\n" + bloco + "\n\n  "
            + html_atual[inicio_metodo:])


def gerar():
    jvgt = carrega_jvgt()
    documentos = carrega_documentos()
    texto_data, texto_linhas = carrega_texto()
    return {
        lang: _substituir(
            caminho.read_text(encoding="utf-8"),
            render(lang, jvgt, documentos, texto_data, texto_linhas),
            lang)
        for lang, caminho in PAGINAS.items()
    }


def main():
    esperado = gerar()
    if "--check" in sys.argv:
        velhas = [lang for lang, caminho in PAGINAS.items()
                  if caminho.read_text(encoding="utf-8") != esperado[lang]]
        if velhas:
            print("PLACAR VELHO:", ", ".join(velhas),
                  "— rode jvgt/placar_pagina.py")
            return 1
        print("placar em dia com JVGT, documentos e texto")
        return 0
    for lang, caminho in PAGINAS.items():
        caminho.write_text(esperado[lang], encoding="utf-8")
        print("gerado", caminho.relative_to(RAIZ))
    return 0


if __name__ == "__main__":
    sys.exit(main())
