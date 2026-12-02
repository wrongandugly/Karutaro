#!/usr/bin/env python3
"""Localizador OTA — acha o cadastro dos lugares estacionados.

Os lugares do backlog sem jalan_id/rakuten_id ficavam
estacionados ("sem localizador OTA — descoberta manual
pendente"). Este robô faz a descoberta sozinho, por REGRA:

- varre as superfícies enumeráveis das OTAs: no Rakuten Travel,
  o índice de áreas de onsen da província -> as páginas de área
  cujo rótulo casa com o município/área do lugar (parse_area +
  o mapa nome<->id da própria página); no Jalan, as páginas de
  ranking de área já conhecidas da frota (banda_url da fila e o
  registro de códigos de área);
- identidade SÓ fecha com as DUAS concordâncias: (1) o nome do
  candidato contém o nome curto do lugar (ou o contrário, contra
  o nome completo); (2) a área da página contém um termo do
  município/área do lugar;
- 2+ candidatos confirmados na mesma OTA, ou nome sem área (ou
  área sem nome) = AMBÍGUO: o lugar continua estacionado e o
  caso inteiro (varredura + candidatos) é gravado em
  analise/duvidas-localizador.json pro Jarbas — nunca se força
  um casamento;
- confirmado: o localizador é SEMEADO na fila
  (jalan_id/rakuten_id/rakuten_area + carimbo do localizador) e
  o escritor da fatia produz a página na mesma corrida.

Educação: a busca é a do motor (≥4s/host, cache por corrida);
zero olho. Províncias v1: Nagano (todos os estacionados atuais).
"""

import argparse
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent  # analise/
sys.path.insert(0, str(BASE.parent))

from analise.motor import adapt_jalan, adapt_rakuten, busca  # noqa: E402
from analise.motor.processa import HOJE  # noqa: E402
from analise.escritores.escritor import _gravar_json, _ler_json  # noqa: E402

PROVINCIAS = {"長野県": "nagano"}
# códigos de ranking do Jalan já conhecidos da frota (por área)
RANKINGS_JALAN = {
    "湯田中": "https://www.jalan.net/ranking/onsen/SML_160605.html",
    "渋温泉": "https://www.jalan.net/ranking/onsen/SML_160605.html",
    "湯田中温泉": "https://www.jalan.net/ranking/onsen/SML_160605.html",
    "蓼科": "https://www.jalan.net/ranking/onsen/LRG_161800.html",
    "蓼科温泉": "https://www.jalan.net/ranking/onsen/LRG_161800.html",
}


def _norm(s):
    s = (s or "").replace("　", "").replace(" ", "")
    s = s.replace("・", "").replace("‐", "").replace("-", "")
    return s.strip()


def _palavras_chave(lugar):
    """Termos de município/área para casar com os rótulos das
    páginas de área: município (com e sem sufixo), nome da área
    termal e o nome do lugar."""
    area = lugar.get("area", "").replace("長野県", "")
    chaves = set()
    for m in re.finditer(r"([一-龯ァ-ヶ]{1,6})(町|市|村)", area):
        chaves.add(m.group(1) + m.group(2))
        chaves.add(m.group(1))
    for tok in re.split(r"[・（(、\s/]", area):
        tok = tok.replace("長野県", "").strip()
        if len(tok) >= 2:
            chaves.add(tok)
    for fonte in (lugar.get("nome", ""), lugar.get("nome_curto", "")):
        m = re.search(r"([一-龯ァ-ヶ]{2,7})温泉", fonte)
        if m:
            chaves.add(m.group(1) + "温泉")
            chaves.add(m.group(1))
        # B24(a): o nome_curto do PRÓPRIO lugar NÃO é palavra de
        # área — incluí-lo enfraquecia a independência das duas
        # concordâncias (nome × área): a "área" casava pelo nome.
    return {c for c in chaves if len(c) >= 2}


def _nome_casa(lugar, cand_nome):
    core = _norm(lugar.get("nome_curto"))
    cand = _norm(cand_nome)
    if not core or not cand:
        return False
    return core in cand or cand in _norm(lugar.get("nome"))


def _varre_rakuten(lugar, chaves):
    """Devolve (candidatos, registro_da_varredura)."""
    reg = {"areas": [], "candidatos": []}
    prov = next((slug for nome, slug in PROVINCIAS.items()
                 if nome in lugar.get("area", "")), None)
    if not prov:
        reg["erro"] = "província fora do mapa v1"
        return [], reg
    indice_url = f"https://travel.rakuten.co.jp/onsen/{prov}/"
    try:
        res = busca.buscar(indice_url)
    except busca.BuscaFalhou as e:
        reg["erro"] = f"índice: {e}"
        return [], reg
    areas = []
    for m in re.finditer(
            r'href="[^"]*/onsen/' + prov + r'/([A-Za-z0-9]+)\.html"'
            r'[^>]*>([^<]+)', res["texto"]):
        rotulo = m.group(2).strip()
        if any(c in rotulo for c in chaves):
            areas.append((m.group(1), rotulo))
    reg["areas"] = [{"codigo": c, "rotulo": r} for c, r in areas[:4]]
    candidatos = []
    for codigo, rotulo in areas[:4]:
        url = f"https://travel.rakuten.co.jp/onsen/{prov}/{codigo}.html"
        try:
            pagina = busca.buscar(url)
        except busca.BuscaFalhou as e:
            reg.setdefault("erros", []).append(f"{codigo}: {e}")
            continue
        nomes = {}
        for m in re.finditer(r'"hotel_no":"(\d+)","hotel_name":"([^"]+)"',
                             pagina["texto"]):
            nomes[m.group(1)] = m.group(2).replace("　", " ").strip()
        for rid, nome in nomes.items():
            if _nome_casa(lugar, nome):
                candidatos.append({
                    "rakuten_id": rid, "nome": nome,
                    "rakuten_area": codigo, "area_rotulo": rotulo,
                    "url": f"https://travel.rakuten.co.jp/HOTEL/{rid}/"})
        reg["candidatos"] = candidatos
    return candidatos, reg


def _varre_jalan(lugar, chaves, bandas_da_fila):
    """Rankings de área conhecidos (registro + banda_url da
    fila). Devolve (candidatos, registro).

    bandas_da_fila: lista de (url, area_do_dono) — B24(b): só
    entra o ranking cuja área do dono casa com as chaves DESTE
    lugar. Antes a lista era global: a banda de OUTRO lugar da
    fila era varrida sem checagem de área nenhuma, e um
    homônimo de outra área seria semeado como confirmado.
    (Aceita também str pura = url sem área, tratada como fora
    da área — nunca varrida.)"""
    reg = {"rankings": [], "candidatos": []}
    urls = {}
    for chave in chaves:
        if chave in RANKINGS_JALAN:
            urls[RANKINGS_JALAN[chave]] = chave
    for item in bandas_da_fila:
        if isinstance(item, (tuple, list)):
            u, area_dono = item[0], (item[1] if len(item) > 1 else "")
        else:
            u, area_dono = item, ""
        if area_dono and any(c in area_dono for c in chaves):
            urls.setdefault(u, "banda da fila (mesma área)")
    candidatos = []
    for url, motivo in list(urls.items())[:3]:
        reg["rankings"].append({"url": url, "selecionado_por": motivo})
        try:
            res = busca.buscar(url)
        except busca.BuscaFalhou as e:
            reg.setdefault("erros", []).append(f"{url}: {e}")
            continue
        for item in adapt_jalan.parse_ranking(res["texto"]):
            nome = item.get("nome") or ""
            if _nome_casa(lugar, nome):
                candidatos.append({
                    "jalan_id": str(item["jalan_id"]), "nome": nome,
                    "ranking_url": url})
    reg["candidatos"] = candidatos
    return candidatos, reg


def localizar(shard):
    fila_path = BASE / "filas" / f"{shard}.json"
    fila = _ler_json(fila_path, {"lugares": []})
    duvidas_path = BASE / "duvidas-localizador.json"
    duvidas = _ler_json(duvidas_path, {})
    estado_path = BASE / "estado" / "localizador.json"
    estado = _ler_json(estado_path, {"resultados": {}})
    bandas = [(l["banda_url"], l.get("area", ""))
              for l in fila.get("lugares", []) if l.get("banda_url")]
    semeados = 0
    for lugar in fila.get("lugares", []):
        lid = lugar["id"]
        if lugar.get("excluido"):
            continue
        if lugar.get("jalan_id") or lugar.get("rakuten_id"):
            continue
        chaves = _palavras_chave(lugar)
        cand_r, reg_r = _varre_rakuten(lugar, chaves)
        cand_j, reg_j = _varre_jalan(lugar, chaves, bandas)
        registro = {"em": HOJE,
                    "varredura": {"rakuten": reg_r, "jalan": reg_j}}
        # ambiguidade DENTRO de uma OTA impede semear dela
        if len(cand_r) == 1:
            lugar["rakuten_id"] = cand_r[0]["rakuten_id"]
            lugar["rakuten_area"] = cand_r[0]["rakuten_area"]
        if len(cand_j) == 1:
            lugar["jalan_id"] = cand_j[0]["jalan_id"]
        if lugar.get("jalan_id") or lugar.get("rakuten_id"):
            lugar["localizador"] = {
                "em": HOJE, "regra": "nome + município/área",
                "fontes": [c.get("url") or c.get("ranking_url")
                           for c in (cand_r + cand_j)
                           if c.get("url") or c.get("ranking_url")]}
            duvidas.pop(lid, None)
            estado["resultados"][lid] = {
                "resultado": "semeado", "em": HOJE,
                "jalan_id": lugar.get("jalan_id"),
                "rakuten_id": lugar.get("rakuten_id")}
            semeados += 1
            print(f"SEMEADO {lid}: jalan={lugar.get('jalan_id')} "
                  f"rakuten={lugar.get('rakuten_id')}")
        else:
            motivo = ("ambíguo: 2+ candidatos na mesma OTA"
                      if len(cand_r) > 1 or len(cand_j) > 1
                      else "sem candidato com nome + município/área")
            registro["motivo"] = motivo
            duvidas[lid] = registro
            estado["resultados"][lid] = {
                "resultado": "sem_match" if motivo.startswith("sem")
                else "ambiguo", "em": HOJE, "motivo": motivo}
            print(f"SEGUE ESTACIONADO {lid}: {motivo}")
    estado["ultima_em"] = HOJE
    _gravar_json(fila_path, fila)
    _gravar_json(duvidas_path, duvidas)
    _gravar_json(estado_path, estado)
    print(f"localizador {shard}: {semeados} semeado(s)")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", default="chubu")
    args = ap.parse_args()
    return localizar(args.shard)


if __name__ == "__main__":
    raise SystemExit(main())
