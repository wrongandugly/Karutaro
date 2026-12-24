# -*- coding: utf-8 -*-
"""
banhos/teste_confianca.py — vigia das regras de confiança
(2026-12-14). Falha se qualquer defeito voltar:

1. preço fora de contexto publicado como adulto;
2. agregador com selo OFICIAL/SEGUNDO A FONTE;
3. day-use PODE sustentado só por título/rótulo;
4. divergência sem nomear o campo na página montada.

Uso: python3 -m banhos.teste_confianca
"""
import copy
import glob
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from banhos import confianca, leitor, montagem  # noqa: E402

_falhas = []


def ok(cond, nome):
    print(("  ok  " if cond else "FALHA ") + nome)
    if not cond:
        _falhas.append(nome)


def main():
    print("[1] preço por contexto")
    ok(confianca.contexto_preco(
        "【深夜料金】22時以降 大人+100円 ※通年", 100) == "taxa_noturna",
        "Zuisho ¥100 é taxa noturna, não adulto")
    ok(confianca.contexto_preco(
        "リフト券 1日券 大人3,500円", 3500) == "ingresso_esqui",
        "Trip7 ¥3.500 é ingresso de esqui, não adulto")
    ok(confianca.contexto_preco(
        "入場料 330円/1打席（一般）220円/1打席（会員）", 220)
        == "outro_servico", "rebatida de membro não é adulto")
    ok(confianca.contexto_preco("大人650円、小中学生300円です。", 650)
        == "entrada", "entrada de adulto continua entrada")
    # classe 2026-12-22: imposto e escalda-pés não são entrada,
    # mas entrada com imposto dentro continua entrada
    ok(confianca.contexto_preco("入湯税大人150円別途頂きます。", 150)
       == "imposto_banho", "入湯税 ¥150 é imposto, não adulto")
    ok(confianca.contexto_preco(
        "入浴料金：大人850円 （入湯税150円含む）", 850) == "entrada",
       "entrada com imposto dentro continua entrada")
    ok(confianca.contexto_preco("足湯利用料大人100円（税込）", 100)
       == "escalda_pes", "足湯 ¥100 é escalda-pés, não adulto")
    fato, _ = leitor._extrai_preco([("https://zaospa.co.jp/", [
        "料金", "お湯処", "大人……………1,000円（税込）",
        "足湯利用料", "大人……………100円（税込）"])])
    ok(fato["valor"] == 1000
       and fato["precos_contexto"]["escalda_pes"]["valor"] == 100,
       "zaospa: entrada ¥1.000, escalda-pés ¥100 à parte")
    ok("100円" not in leitor._texto_de_html(
        "<p>大人1,000円</p><!-- 足湯 大人100円 -->"),
       "preço em comentário HTML não vira fato")
    fato, _ = leitor._extrai_preco(
        [("https://exemplo.jp/", ["入浴料金 【深夜料金】大人+100円"])])
    ok(fato["veredito"] == "NAO_DIZ"
       and fato["precos_contexto"]["taxa_noturna"]["valor"] == 100,
       "leitor guarda taxa noturna em campo próprio")

    print("[2] selo AGREGADOR")
    ok(confianca.nome_agregador("https://yuru-to.net/x"),
       "yuru-to é agregador")
    ok(confianca.nome_agregador("https://niigata-kankou.or.jp/x"),
       "niigata-kankou é agregador")
    ok(not confianca.nome_agregador("https://zuisho.com/"),
       "site da casa não é agregador")
    fato = leitor._fato(True, "PODE", "https://yuru-to.net/x",
                        "日帰り入浴 10:00〜21:00", "日帰り入浴")
    ok(fato["camada"] == "AGREGADOR",
       "fato de agregador nasce AGREGADOR no leitor")

    print("[3] day-use só com prova")
    ok(not confianca.day_use_substantivo(
        "【公式】湯の華銭湯 瑞祥 | 長野県千曲市の日帰り温泉施設"),
        "título de página não sustenta day-use")
    ok(not confianca.day_use_substantivo("日帰り入浴"),
       "rótulo solto não sustenta day-use")
    ok(not confianca.day_use_substantivo("日帰りプラン"),
       "rótulo de plano não sustenta day-use")
    ok(confianca.day_use_substantivo("日帰り入浴 10:00〜21:00"),
       "horário sustenta day-use")
    ok(confianca.day_use_substantivo(
        "当館は、日帰り入浴をはじめ幅広くご利用いただけます。"),
       "frase de uso sustenta day-use")
    fato, _ = leitor._extrai_day_use(
        [("https://exemplo.jp/", ["日帰り入浴", "日帰り温泉｜公式"])])
    ok(fato["veredito"] == "NAO_DIZ",
       "leitor não marca PODE por título/rótulo")

    print("[4] fichas gravadas limpas")
    sujas = []
    for arq in sorted(glob.glob(str(RAIZ / "banhos/fichas/*.json"))):
        ficha = json.loads(Path(arq).read_text(encoding="utf-8"))
        if ficha.get("tipo") == "cafe_chuveiro":
            continue
        mudancas = confianca.corrigir_ficha(copy.deepcopy(ficha))
        if mudancas:
            sujas.append((ficha["id"], mudancas))
    ok(not sujas, f"nenhuma ficha com defeito ({sujas[:3]})")

    print("[5] divergência nomeia o campo na página")
    lugares, fichas = montagem.carregar()
    pagina = montagem.montar(lugares, fichas)
    ok("Há divergência registrada nesta ficha</b>" not in pagina,
       "divergência muda não aparece")
    ok("divergência registrada nesta ficha no campo" in pagina,
       "divergência nomeia o campo")
    ok("[AGREGADOR]" in pagina, "selo AGREGADOR aparece na página")
    # Escopo (2026-12-24): ¥3.500 virou entrada legitima de
    # adulto em Niigata (Hotel Fujiya, trecho "大人 3,500 円") e
    # o teste global derrubou o leitor. O defeito e da ficha
    # Zuisho (taxa noturna) e Trip7 (ingresso de esqui): nelas,
    # e so nelas, o valor fora de contexto nao e adulto.
    for fid, valor in (("zuisho", 100),
                       ("places-25574637598873345", 3500)):
        f = next((x for x in fichas.values() if x.get("id") == fid), {})
        adulto = (f.get("ficha", {}).get("preco_adulto") or {})
        ok(adulto.get("valor") != valor,
           f"preço fora de contexto não é adulto em {fid}")
    fujiya = next((x for x in fichas.values()
                   if x.get("id") == "niigata-61e02077f5"), {})
    ok((fujiya.get("ficha", {}).get("preco_adulto") or {})
       .get("valor") == 3500,
       "¥3.500 legítimo de adulto continua publicado")

    if _falhas:
        print(f"\n{len(_falhas)} FALHA(S) DE CONFIANÇA")
        return 1
    print("\nTODOS OS TESTES DE CONFIANÇA PASSARAM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
