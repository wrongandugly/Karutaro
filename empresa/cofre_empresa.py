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
# Mescla na subida (2026-12-23, estações paradas em 835): a subida
# era upsert cego. O montador enfileirou a onda de Tokushima
# (wants.json 720.273 -> 737.694 bytes às 23:38 JST de 22/12) e a
# caça seguinte, que tinha baixado o banco ANTES da onda, subiu o
# wants velho por cima (737.694 -> 720.273 às 23:49 JST) — a onda
# sumiu sem erro nenhum. Cada workflow tem sua concurrency própria,
# então baixar->trabalhar->subir de workflows sobrepostos apaga o
# trabalho um do outro. Cura: na descida, guarda a cópia-base dos
# cadernos e das filas; na subida, relê o remoto e, se ele andou
# desde a descida, MESCLA em 3 vias (base x remoto x local) em vez
# de sobrescrever. Onda nova nunca mais é apagada por turno velho.
BASE_SNAPSHOT = RAIZ / ".cofre-base"
# Restricao de cota (2026-12-24): a organizacao Supabase estourou
# o cached egress do plano gratuito (baixar o banco inteiro a
# cada 15-30 min em varios robos) e TODOS os projetos respondem
# HTTP 402 exceed_cached_egress_quota ate o ciclo virar ou o
# plano subir. Classe do conserto: (1) 402 de cota NUNCA vira
# "manifesto nao existe" nem derruba turno que tem fallback no
# repo — degrada declarado, marcador .cofre-restrito pro
# workflow pular o que depende do banco; (2) egress cortado na
# raiz: arquivo local com hash igual ao manifesto NAO baixa de
# novo (cache do Actions segura a copia entre turnos) e quem so
# precisa de um arquivo baixa so ele (--baixar-so).
RESTRITO = RAIZ / ".cofre-restrito"

class CofreRestrito(Exception):
    """HTTP 402 de cota: cofre fora do ar ate o ciclo virar."""

def _restrito(e):
    RESTRITO.write_text(str(e) + "\n", encoding="utf-8")
    print(f"cofre-empresa: AVISO DEGRADADO — {e}; turno segue "
          f"com o que o repo tem, nada e sobrescrito")
COM_SNAPSHOT = CADERNOS + ["leve.json", "profundos.json"]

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
    if st == 402:
        raise CofreRestrito(f"bucket HTTP 402 cota: {body[:160]!r}")
    raise SystemExit(f"cofre-empresa: bucket falhou HTTP {st}: {body[:200]!r}")

def _subir_bytes(rel, dados):
    st, body = _req("POST", f"/storage/v1/object/{BUCKET}/banco/{rel}", dados, "application/json")
    if st == 402:
        raise CofreRestrito(f"subir {rel} HTTP 402 cota")
    if st not in (200, 201):
        raise SystemExit(f"cofre-empresa: subir {rel} HTTP {st}: {body[:200]!r}")
    return {"arquivo": rel, "bytes": len(dados),
            "sha256": hashlib.sha256(dados).hexdigest()}

def _remoto_bytes(rel):
    st, body = _req("GET", f"/storage/v1/object/{BUCKET}/banco/{rel}")
    if st == 402:
        raise CofreRestrito(f"ler {rel} HTTP 402 cota")
    return body if st == 200 else None

def _snapshot_gravar(rel, dados):
    if rel not in COM_SNAPSHOT:
        return
    destino = BASE_SNAPSHOT / rel
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(dados)

def _snapshot_ler(rel):
    caminho = BASE_SNAPSHOT / rel
    return caminho.read_bytes() if caminho.exists() else None

def mesclar_caderno(rel, base_b, remoto_b, local_b):
    """Mescla 3 vias de um caderno/fila JSON. Devolve bytes.
    facts.json pela mescla canônica do hunter; o resto pela união
    3 vias do salva.py (listas por chave natural — wants por
    'number', filas de números por identidade). Sem base (turno
    que não baixou), a união ainda conserva o que só o remoto tem:
    onda nova sobrevive mesmo assim."""
    remoto = json.loads(remoto_b)
    local = json.loads(local_b)
    if isinstance(remoto, list) and isinstance(local, list) \
            and all(isinstance(n, int) for n in remoto + local):
        # Fila de números (leve/profundos): 3 vias por conjunto —
        # número novo de qualquer lado entra, baixa de qualquer
        # lado sai. União simples ressuscitaria número entregue.
        base = set(json.loads(base_b)) if base_b else set()
        fica = (set(local) & set(remoto)) | (set(local) - base) \
            | (set(remoto) - base)
        fundido = [n for n in local if n in fica] + \
            [n for n in remoto if n in fica and n not in local]
        return json.dumps(fundido, ensure_ascii=False).encode()
    if rel == "facts.json" and isinstance(remoto, list) \
            and isinstance(local, list):
        try:
            sys.path.insert(0, str(RAIZ))
            import hunter
            fundido = hunter._fatos_mesclar(remoto, local)
            return json.dumps(fundido, ensure_ascii=False,
                              indent=1).encode()
        except Exception:
            pass  # cai na união genérica abaixo
    sys.path.insert(0, str(RAIZ))
    import salva
    base = json.loads(base_b) if base_b else None
    fundido = salva._uniao_json(base, remoto, local)
    return json.dumps(fundido, ensure_ascii=False,
                      indent=1).encode()

def subir(rel):
    """Sobe um arquivo SEM apagar trabalho alheio: se o remoto
    andou desde a descida deste turno, mescla antes de subir e
    grava o fundido também no disco local. Verifica depois da
    subida; se outro turno subiu no meio, mescla de novo (até 3
    voltas). Mescla impossível = falha alto, nunca sobrescreve."""
    local_b = (RAIZ / rel).read_bytes()
    if not rel.endswith(".json"):
        return _subir_bytes(rel, local_b)
    base_b = _snapshot_ler(rel)
    for volta in range(3):
        remoto_b = _remoto_bytes(rel)
        if remoto_b is None or remoto_b == local_b:
            dados = local_b
        elif base_b is not None and remoto_b == base_b:
            dados = local_b  # remoto parado desde a descida
        elif base_b is None and rel not in COM_SNAPSHOT \
                and _ler_baixado().get(rel) == \
                hashlib.sha256(remoto_b).hexdigest():
            dados = local_b  # limpeza: remoto = o que baixamos
        else:
            try:
                dados = mesclar_caderno(rel, base_b, remoto_b,
                                        local_b)
            except Exception as e:
                raise SystemExit(
                    f"cofre-empresa: {rel} andou no cofre durante "
                    f"o turno e a mescla falhou ({type(e).__name__}: "
                    f"{e}) — subida recusada pra nao apagar trabalho "
                    f"alheio")
            print(f"cofre-empresa: {rel} andou durante o turno — "
                  f"mesclado (remoto {len(remoto_b)} + local "
                  f"{len(local_b)} -> {len(dados)} bytes)")
            (RAIZ / rel).write_bytes(dados)
        item = _subir_bytes(rel, dados)
        # Outro turno pode ter subido entre a nossa leitura e a
        # nossa escrita: confere e, se o cofre não guarda o que
        # subimos, mescla com o que lá estiver agora. Nos cadernos
        # e filas a conferencia espera e rele: sem a pausa, dois
        # turnos no mesmo segundo conferem a propria escrita e o
        # segundo apaga o primeiro em silencio (corrida provada
        # em simulacao, 2026-12-23 — a caca das 01:45 JST, com
        # codigo anterior a mescla, apagou a onda de Tokushima
        # as 02:25; rota nenhuma pode voltar a ser cega).
        if rel in COM_SNAPSHOT or rel == "banhos/fila.json":
            time.sleep(2)
        conferencia = _remoto_bytes(rel)
        if conferencia == dados:
            _snapshot_gravar(rel, dados)
            return item
        base_b, local_b = dados, dados
        print(f"cofre-empresa: {rel} foi sobrescrito no meio da "
              f"subida (volta {volta + 1}) — mesclando de novo")
    raise SystemExit(f"cofre-empresa: {rel} nao estabilizou em 3 "
                     f"voltas de mescla — subida nao confirmada")

def baixar(rel, sha_esperado=None):
    # Corte de egress: copia local (cache do Actions) com o hash
    # do manifesto dispensa a descida — era baixar o banco
    # inteiro a cada turno que estourou a cota.
    destino = RAIZ / rel
    if sha_esperado and destino.is_file() and \
            hashlib.sha256(destino.read_bytes()).hexdigest() == sha_esperado:
        dados = destino.read_bytes()
        _snapshot_gravar(rel, dados)
        return {"arquivo": rel, "bytes": len(dados),
                "sha256": sha_esperado, "cache": True}
    st, body = _req("GET", f"/storage/v1/object/{BUCKET}/banco/{rel}")
    if st == 402:
        raise CofreRestrito(f"baixar {rel} HTTP 402 cota")
    if st != 200:
        raise SystemExit(f"cofre-empresa: baixar {rel} HTTP {st}")
    if rel.endswith(".json"):
        json.loads(body)  # nunca grava caderno quebrado
    destino = RAIZ / rel
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(body)
    _snapshot_gravar(rel, body)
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
    if st == 402:
        raise CofreRestrito("manifesto HTTP 402 cota")
    if st != 200:
        return {}
    return {i["arquivo"]: i for i in json.loads(body).get("itens", [])}

def baixar_limpeza(arquivo=False, so=None):
    try:
        remoto = _manifesto_remoto()
    except CofreRestrito as e:
        _restrito(e)
        return []
    if not remoto:
        # Antes da primeira migracao o manifesto nao existe e os
        # arquivos ainda moram no repo: avisa e segue, sem fingir.
        print("cofre-empresa: manifesto de limpeza ainda nao existe")
        return []
    alvos = [rel for rel in sorted(remoto)
             if (so is None or rel in so)
             and (arquivo or not rel.startswith(ARQUIVO))]
    try:
        with ThreadPoolExecutor(max_workers=4) as ex:
            itens = list(ex.map(
                lambda rel: baixar(rel, remoto[rel].get("sha256")),
                alvos))
    except CofreRestrito as e:
        _restrito(e)
        return []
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
    try:
        remoto = _manifesto_remoto()
    except CofreRestrito as e:
        _restrito(e)
        return []
    if not remoto:
        print("cofre-empresa: manifesto de limpeza ainda nao existe")
        return []
    alvos = [rel for rel in sorted(remoto)
             if rel.startswith("results-") and rel.endswith(".json")]
    try:
        with ThreadPoolExecutor(max_workers=4) as ex:
            itens = list(ex.map(
                lambda rel: baixar(rel, remoto[rel].get("sha256")),
                alvos))
    except CofreRestrito as e:
        _restrito(e)
        return []
    mapa = _ler_baixado()
    mapa.update({i["arquivo"]: i["sha256"] for i in itens})
    _gravar_baixado(mapa)
    return itens

def mesclar_manifesto(remoto_itens, novos):
    """Uniao de manifestos por arquivo: o novo vence no seu
    arquivo, o remoto conserva o resto — manifesto de turno
    parcial nunca encolhe o do outro (2026-12-23)."""
    mapa = {i["arquivo"]: i for i in remoto_itens}
    mapa.update({i["arquivo"]: i for i in novos})
    return [mapa[k] for k in sorted(mapa)]


def _postar_manifesto(rel_manifesto, novos):
    """Posta o manifesto mesclado e CONFERE: se outro turno
    postou no meio e os nossos itens sumiram, mescla de novo
    (ate 3 voltas). Post cego apagava arquivo alheio do indice
    — o arquivo ficava no bucket, invisivel pra descida."""
    for volta in range(3):
        if rel_manifesto == MANIFESTO_LIMPEZA:
            remoto = list(_manifesto_remoto().values())
        else:
            st, body = _req(
                "GET", f"/storage/v1/object/{BUCKET}/{rel_manifesto}")
            remoto = json.loads(body).get("itens", []) \
                if st == 200 else []
        man = {"quando": datetime.now(timezone.utc).isoformat(),
               "itens": mesclar_manifesto(remoto, novos)}
        st, body = _req(
            "POST", f"/storage/v1/object/{BUCKET}/{rel_manifesto}",
            json.dumps(man, indent=1).encode(), "application/json")
        if st == 402:
            raise CofreRestrito(
                f"manifesto {rel_manifesto} HTTP 402 cota")
        if st not in (200, 201):
            raise SystemExit(
                f"cofre-empresa: manifesto {rel_manifesto} HTTP {st}")
        time.sleep(1)
        if rel_manifesto == MANIFESTO_LIMPEZA:
            conferido = _manifesto_remoto()
        else:
            st, body = _req(
                "GET", f"/storage/v1/object/{BUCKET}/{rel_manifesto}")
            conferido = {i["arquivo"]: i for i in
                         json.loads(body).get("itens", [])} \
                if st == 200 else {}
        if all(conferido.get(i["arquivo"], {}).get("sha256")
               == i["sha256"] for i in novos):
            return man
        print(f"cofre-empresa: manifesto {rel_manifesto} "
              f"sobrescrito no meio (volta {volta + 1}) — "
              f"mesclando de novo")
    raise SystemExit(f"cofre-empresa: manifesto {rel_manifesto} "
                     f"nao estabilizou em 3 voltas")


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
    man = _postar_manifesto(MANIFESTO_LIMPEZA, itens)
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
    ap.add_argument("--baixar-so", default="",
                    help="lista separada por virgula: baixa so "
                         "esses arquivos da limpeza")
    a = ap.parse_args()
    if a.provar:
        r = provar()
        (RAIZ / "empresa/resultado-teste.json").write_text(
            json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
        print("cofre-empresa: chave provada, bucket", r["bucket_estado"])
    elif a.subir_limpeza:
        try:
            itens, man = subir_limpeza(forcar=not BAIXADO.exists())
        except CofreRestrito as e:
            _restrito(e)
            print("cofre-empresa: limpeza NAO subiu (cota) — "
                  "repo segue sendo a copia viva")
            return 0
        (RAIZ / "empresa/resultado-limpeza.json").write_text(
            json.dumps({"destino": f"{BUCKET}/banco/",
                        "quando": man["quando"],
                        "arquivos": len(man["itens"]),
                        "bytes": sum(i["bytes"] for i in man["itens"]),
                        "itens": man["itens"]},
                       ensure_ascii=False, indent=1), encoding="utf-8")
        print("cofre-empresa: limpeza subiu", len(itens), "arquivos")
    elif a.baixar_limpeza:
        so = {s for s in a.baixar_so.split(",") if s} or None
        itens = baixar_limpeza(arquivo=so is None, so=so)
        print("cofre-empresa: limpeza baixou", len(itens), "arquivos")
    elif a.baixar_resultados:
        itens = baixar_resultados()
        print("cofre-empresa: entregas baixaram", len(itens), "arquivos")
    elif a.subir_banco:
        try:
            garantir_bucket()
            itens = [subir(c) for c in CADERNOS]
            subir_limpeza()
        except CofreRestrito as e:
            _restrito(e)
            print("cofre-empresa: banco NAO subiu (cota)")
            return 0
        man = _postar_manifesto("banco/manifesto.json", itens)
        (RAIZ / "empresa/resultado-migracao.json").write_text(
            json.dumps({"destino": f"{BUCKET}/banco/", **man},
                       ensure_ascii=False, indent=1), encoding="utf-8")
        print("cofre-empresa: banco subiu", [(i["arquivo"], i["bytes"]) for i in itens])
    elif a.baixar_banco:
        try:
            # Hash do manifesto dispensa descida do caderno que
            # o cache ja guarda igual (corte de egress).
            st, body = _req("GET", f"/storage/v1/object/{BUCKET}/"
                                   "banco/manifesto.json")
            if st == 402:
                raise CofreRestrito("manifesto banco HTTP 402 cota")
            hashes = {i["arquivo"]: i.get("sha256") for i in
                      json.loads(body).get("itens", [])} \
                if st == 200 else {}
            itens = [baixar(c, hashes.get(c)) for c in CADERNOS]
        except CofreRestrito as e:
            _restrito(e)
            print("cofre-empresa: banco NAO baixou (cota) — "
                  "turno degradado, workflow pula o que "
                  "depende do banco")
            return 0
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
