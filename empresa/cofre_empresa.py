#!/usr/bin/env python3
"""Cofre da empresa — banco bruto fora do repo publico.

Projeto Supabase Againdex-empresa (ref gvgffzddncrvdgretbta),
bucket privado cofre-empresa. A frota baixa os cadernos
(facts.json, wants.json) no inicio do turno e sobe no fim;
o repo publico fica com site, salas e agregados.

Chave: SUPABASE_EMPRESA_SECRET (segredo do repo, nunca no codigo).
Sem chave, --baixar/--subir FALHAM: melhor o turno quebrar do
que o banco voltar pro publico em silencio.
"""
import argparse, hashlib, json, os, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
REF = "gvgffzddncrvdgretbta"
SB_URL = f"https://{REF}.supabase.co"
BUCKET = "cofre-empresa"
SECRET = os.environ.get("SUPABASE_EMPRESA_SECRET", "")
CADERNOS = ["facts.json", "wants.json"]

# Limpeza 2026-12-14: banco bruto menor que seguia publico.
# Padroes relativos a raiz; o manifesto no cofre lista os
# arquivos vivos (glob nao se resolve sem ele na descida).
LIMPEZA = [
    "biblioteca/michi/base.json",
    "biblioteca/michi/ondas/*.json",
    "biblioteca/banho/cafes.json",
    "biblioteca/banho/onsen.json",
    "biblioteca/banho/sento.json",
    "biblioteca/esqui/*.json",
    "procedimentos/fatos.json",
    "procedimentos/fatos-toquio.json",
    "procedimentos/fatos-nacionais.json",
    "procedimentos/estacionados.json",
    "procedimentos/estacionados-toquio.json",
    "procedimentos/estacionados-nacionais.json",
    "procedimentos/fontes.json",
    "procedimentos/fontes-toquio.json",
    "procedimentos/plano-gyoda.json",
    "procedimentos/plano-nacional.json",
    "procedimentos/plano-toquio.json",
    "procedimentos/sonda-gyoda.json",
    "procedimentos/sonda-nacional.json",
    "procedimentos/sonda-toquio.json",
    "procedimentos/levas-fabrica.json",
    "procedimentos/resultados-sondas/*.json",
    "fixtures/pacote-b/*",
    "plans.json", "track.json", "rep.json", "changes.json",
    "leve.json", "profundos.json",
    "results-*.json",
    "dificeis.json", "dificeis-resumo.json",
    "licoes/metricas.json", "licoes/propostas.json",
    "releitor/propostas.json",
    "visao/evidencias.json",
    "leitor/relatorio-piloto-marcadores.json",
    "leitor/relatorio-piloto.json",
    "mapa-sites.json", "cache-portais.json", "wave-result.json",
    "diretorio/wave-*.json",
    "avaliacao/resultados/*.json",
    "avaliacao/ab/resultados/*.json",
    "classificador_anuncio_modelo.json",
    "classificador_anuncio_estado.json",
    "gramatica_veredito_estado.json",
    "banhos/fila.json",
    "faxina/fila-releitura.json",
    "revisor/registro.json",
    "arrumador/correcoes.json",
]
# Arquivo pesado (fixture congelada + results da caca): so baixa
# quem precisa (hunt/refaz), nao todo turno que le o banco.
ARQUIVO = ("fixtures/pacote-b/", "results-")
LIMPEZA_LEVE = [p for p in LIMPEZA
                if not p.startswith(ARQUIVO)]
MANIFESTO_LIMPEZA = "banco/manifesto-limpeza.json"
BAIXADO = RAIZ / ".cofre-baixado.json"

def _req(method, path, data=None, ctype="application/octet-stream"):
    if not SECRET:
        raise SystemExit("cofre-empresa: SUPABASE_EMPRESA_SECRET ausente")
    req = urllib.request.Request(SB_URL + path, method=method, data=data)
    req.add_header("apikey", SECRET)
    req.add_header("Authorization", "Bearer " + SECRET)
    if data is not None:
        req.add_header("Content-Type", ctype)
        req.add_header("x-upsert", "true")
    for tentativa in range(5):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            corpo = e.read()
            if e.code not in (429, 500, 502, 503) or tentativa == 4:
                return e.code, corpo
        except urllib.error.URLError:
            if tentativa == 4:
                raise
        time.sleep(2 * (tentativa + 1))

def garantir_bucket():
    st, body = _req("POST", "/storage/v1/bucket",
        json.dumps({"id": BUCKET, "name": BUCKET, "public": False}).encode(),
        "application/json")
    if st in (200, 201):
        return "criado"
    if st in (400, 409) and b"exist" in body.lower():
        return "ja existia"
    raise SystemExit(f"cofre-empresa: bucket falhou HTTP {st}: {body[:200]!r}")

def subir(rel):
    dados = (RAIZ / rel).read_bytes()
    st, body = _req("POST", f"/storage/v1/object/{BUCKET}/banco/{rel}", dados, "application/json")
    if st not in (200, 201):
        raise SystemExit(f"cofre-empresa: subir {rel} HTTP {st}: {body[:200]!r}")
    return {"arquivo": rel, "bytes": len(dados),
            "sha256": hashlib.sha256(dados).hexdigest()}

def baixar(rel):
    st, body = _req("GET", f"/storage/v1/object/{BUCKET}/banco/{rel}")
    if st != 200:
        raise SystemExit(f"cofre-empresa: baixar {rel} HTTP {st}")
    if rel.endswith(".json"):
        json.loads(body)  # nunca grava caderno quebrado
    destino = RAIZ / rel
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(body)
    return {"arquivo": rel, "bytes": len(body),
            "sha256": hashlib.sha256(body).hexdigest()}

def _expandir(padroes):
    achados = []
    for padrao in padroes:
        if any(c in padrao for c in "*?["):
            achados += sorted(
                str(p.relative_to(RAIZ)) for p in RAIZ.glob(padrao)
                if p.is_file())
        elif (RAIZ / padrao).is_file():
            achados.append(padrao)
    return sorted(set(achados))

def _hash(rel):
    return hashlib.sha256((RAIZ / rel).read_bytes()).hexdigest()

def _ler_baixado():
    if BAIXADO.exists():
        return json.loads(BAIXADO.read_text(encoding="utf-8"))
    return {}

def _gravar_baixado(mapa):
    BAIXADO.write_text(json.dumps(mapa, indent=1), encoding="utf-8")

def _manifesto_remoto():
    st, body = _req("GET", f"/storage/v1/object/{BUCKET}/{MANIFESTO_LIMPEZA}")
    if st != 200:
        return {}
    return {i["arquivo"]: i for i in json.loads(body).get("itens", [])}

def baixar_limpeza(arquivo=False):
    remoto = _manifesto_remoto()
    if not remoto:
        # Antes da primeira migracao o manifesto nao existe e os
        # arquivos ainda moram no repo: avisa e segue, sem fingir.
        print("cofre-empresa: manifesto de limpeza ainda nao existe")
        return []
    alvos = [rel for rel in sorted(remoto)
             if arquivo or not rel.startswith(ARQUIVO)]
    with ThreadPoolExecutor(max_workers=4) as ex:
        itens = list(ex.map(baixar, alvos))
    mapa = _ler_baixado()
    mapa.update({i["arquivo"]: i["sha256"] for i in itens})
    _gravar_baixado(mapa)
    return itens

def baixar_resultados():
    """So as entregas results-*.json do manifesto (sem a fixture
    pesada). Quem monta diretorio/fila a partir das entregas
    precisa delas: sem results, o portao de entrega da montagem
    reprova tudo e o diretorio encolhe em silencio (regressao
    2026-12-14: 797 -> 386 fichas)."""
    remoto = _manifesto_remoto()
    if not remoto:
        print("cofre-empresa: manifesto de limpeza ainda nao existe")
        return []
    alvos = [rel for rel in sorted(remoto)
             if rel.startswith("results-") and rel.endswith(".json")]
    with ThreadPoolExecutor(max_workers=4) as ex:
        itens = list(ex.map(baixar, alvos))
    mapa = _ler_baixado()
    mapa.update({i["arquivo"]: i["sha256"] for i in itens})
    _gravar_baixado(mapa)
    return itens

def subir_limpeza(forcar=False):
    """Sobe so o que mudou desde a descida (sem manifesto local,
    sobe tudo: e a migracao). Manifesto remoto e mesclado, nunca
    encolhe por turno parcial."""
    garantir_bucket()
    baixado = _ler_baixado()
    locais = _expandir(LIMPEZA)
    remoto_antes = _manifesto_remoto()
    # Retomada: o que ja esta no cofre com o mesmo hash nao sobe
    # de novo (migracao interrompida continua de onde parou).
    locais = [rel for rel in locais
              if remoto_antes.get(rel, {}).get("sha256") != _hash(rel)]
    if forcar or not baixado:
        alvos = locais
    else:
        alvos = [rel for rel in locais if baixado.get(rel) != _hash(rel)]
    with ThreadPoolExecutor(max_workers=4) as ex:
        itens = list(ex.map(subir, alvos))
    remoto = _manifesto_remoto()
    remoto.update({i["arquivo"]: i for i in itens})
    man = {"quando": datetime.now(timezone.utc).isoformat(),
           "itens": [remoto[k] for k in sorted(remoto)]}
    st, body = _req("POST", f"/storage/v1/object/{BUCKET}/{MANIFESTO_LIMPEZA}",
                    json.dumps(man, indent=1).encode(), "application/json")
    if st not in (200, 201):
        raise SystemExit(f"cofre-empresa: manifesto limpeza HTTP {st}")
    mapa = _ler_baixado()
    mapa.update({i["arquivo"]: i["sha256"] for i in itens})
    _gravar_baixado(mapa)
    return itens, man

def provar():
    estado = garantir_bucket()
    prova = {"prova": "cofre-empresa", "quando": datetime.now(timezone.utc).isoformat()}
    dados = json.dumps(prova).encode()
    st, _ = _req("POST", f"/storage/v1/object/{BUCKET}/prova.json", dados, "application/json")
    if st not in (200, 201):
        raise SystemExit(f"cofre-empresa: prova subir HTTP {st}")
    st, body = _req("GET", f"/storage/v1/object/{BUCKET}/prova.json")
    ok = st == 200 and json.loads(body) == prova
    if not ok:
        raise SystemExit("cofre-empresa: prova baixar nao confere")
    return {"bucket": BUCKET, "bucket_estado": estado, "chave_funciona": True,
            "quando": prova["quando"]}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provar", action="store_true")
    ap.add_argument("--subir-banco", action="store_true")
    ap.add_argument("--baixar-banco", action="store_true")
    ap.add_argument("--subir-limpeza", action="store_true")
    ap.add_argument("--baixar-limpeza", action="store_true")
    ap.add_argument("--baixar-resultados", action="store_true")
    a = ap.parse_args()
    if a.provar:
        r = provar()
        (RAIZ / "empresa/resultado-teste.json").write_text(
            json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
        print("cofre-empresa: chave provada, bucket", r["bucket_estado"])
    elif a.subir_limpeza:
        itens, man = subir_limpeza(forcar=not BAIXADO.exists())
        (RAIZ / "empresa/resultado-limpeza.json").write_text(
            json.dumps({"destino": f"{BUCKET}/banco/",
                        "quando": man["quando"],
                        "arquivos": len(man["itens"]),
                        "bytes": sum(i["bytes"] for i in man["itens"]),
                        "itens": man["itens"]},
                       ensure_ascii=False, indent=1), encoding="utf-8")
        print("cofre-empresa: limpeza subiu", len(itens), "arquivos")
    elif a.baixar_limpeza:
        itens = baixar_limpeza(arquivo=True)
        print("cofre-empresa: limpeza baixou", len(itens), "arquivos")
    elif a.baixar_resultados:
        itens = baixar_resultados()
        print("cofre-empresa: entregas baixaram", len(itens), "arquivos")
    elif a.subir_banco:
        garantir_bucket()
        itens = [subir(c) for c in CADERNOS]
        subir_limpeza()
        man = {"quando": datetime.now(timezone.utc).isoformat(), "itens": itens}
        _req("POST", f"/storage/v1/object/{BUCKET}/banco/manifesto.json",
             json.dumps(man, indent=1).encode(), "application/json")
        (RAIZ / "empresa/resultado-migracao.json").write_text(
            json.dumps({"destino": f"{BUCKET}/banco/", **man},
                       ensure_ascii=False, indent=1), encoding="utf-8")
        print("cofre-empresa: banco subiu", [(i["arquivo"], i["bytes"]) for i in itens])
    elif a.baixar_banco:
        itens = [baixar(c) for c in CADERNOS]
        mapa = _ler_baixado()
        mapa.update({i["arquivo"]: i["sha256"] for i in itens})
        _gravar_baixado(mapa)
        limpeza = baixar_limpeza()
        print("cofre-empresa: banco baixou", [(i["arquivo"], i["bytes"]) for i in itens],
              "+ limpeza", len(limpeza), "arquivos")
    else:
        ap.print_help(); return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
