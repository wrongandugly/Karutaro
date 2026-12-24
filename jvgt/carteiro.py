#!/usr/bin/env python3
"""JVGT — robô-carteiro: drena a caixa de entrada das fotos.

A caixa (tabela jvgt_envios + bucket jvgt-fotos) é correio, não arquivo:
1) Par completo (foto + gabarito com o mesmo envio_id) é arquivado no
   bucket PRIVADO jvgt-arquivo (foto + gabarito.json) e SÓ ENTÃO apagado
   da caixa. Arquivar falhou -> nada é apagado.
2) Foto sem gabarito fica na caixa esperando (não é lixo, é pendência).
3) O índice público (jvgt/indice-caixa.json) guarda só metadados —
   id, categoria, datas. A verdade da cena NUNCA vai pro repo público:
   ela é material de gabarito.
4) Pedido de apagamento (tipo "apagar", inserido pela página): o anon
   nunca apaga direto; o carteiro executa — foto e linhas saem da caixa.
   Se já arquivado, NÃO apaga o arquivo sozinho: registra pedido tardio
   pra decisão do Jarbas/Fabricio.
5) Relatório de tamanho: quantos itens e bytes na caixa; aviso se o
   bucket passar de metade do plano gratuito (~500 MB de margem).

Sem a chave secreta no ambiente, imprime e sai com 0 (nunca derruba nada).
A chave é a SUPABASE_AGAINDEX_SECRET que a frota já usa (intake_sb.py).
"""
import json, os, re, sys, urllib.parse, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ficha as ficha_mod

BASE = Path(__file__).resolve().parent
INDICE = BASE / "indice-caixa.json"
SB_URL = "https://epfntdlcewejocymrmxh.supabase.co"
SECRET = os.environ.get("SUPABASE_AGAINDEX_SECRET") or ""
JST = timezone(timedelta(hours=9))
LIMITE_AVISO_BYTES = 500 * 1024 * 1024  # metade de ~1 GB do plano gratuito


def log(msg):
    print(f"carteiro: {msg}", flush=True)


def sb(method, path, payload=None, raw=False, content_type="application/json"):
    req = urllib.request.Request(SB_URL + path, method=method)
    req.add_header("apikey", SECRET)
    req.add_header("Authorization", "Bearer " + SECRET)
    data = None
    if payload is not None:
        req.add_header("Content-Type", content_type)
        data = payload if isinstance(payload, (bytes, bytearray)) \
            else json.dumps(payload).encode("utf-8")
    with urllib.request.urlopen(req, data=data, timeout=60) as r:
        corpo = r.read()
        if raw:
            return r.status, corpo
        return r.status, (json.loads(corpo) if corpo.strip() else None)


def _id_seguro(envio_id):
    """envio_id vem da caixa (anon insere): so slug simples pode
    virar caminho de bucket / filtro REST com a chave secreta."""
    return bool(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*",
                             str(envio_id or ""))) \
        and ".." not in str(envio_id)


def _caminho_seguro(caminho):
    """foto_path idem: sem .., sem absoluto; devolve quoted."""
    partes = str(caminho or "").split("/")
    if not caminho or any(p in ("", ".", "..") for p in partes):
        return None
    return "/".join(urllib.parse.quote(p, safe="") for p in partes)


def pedidos_apagar(linhas):
    """envio_ids com pedido de apagamento (tipo apagar)."""
    return sorted({l["envio_id"] for l in linhas if l.get("tipo") == "apagar"})


def parear(linhas):
    """Agrupa linhas por envio_id; devolve (completos, pendentes).
    Pedidos de apagar não entram no pareamento."""
    por_envio = {}
    for l in linhas:
        if l.get("tipo") == "apagar":
            continue
        partes = por_envio.setdefault(l["envio_id"], {})
        if l["tipo"] in partes:
            partes["_duplicado"] = True  # nao arquiva nem apaga
        partes[l["tipo"]] = l
    completos, pendentes = [], []
    for envio_id, partes in sorted(por_envio.items()):
        if "foto" in partes and "gabarito" in partes \
                and "_duplicado" not in partes:
            completos.append((envio_id, partes["foto"], partes["gabarito"]))
        else:
            pendentes.append((envio_id, partes))
    return completos, pendentes


def arquivar(envio_id, foto, gabarito):
    """Copia foto+gabarito pro bucket privado; True só se os dois subiram."""
    if not _id_seguro(envio_id):
        log("envio_id fora do formato seguro — não arquiva, não apaga")
        return False
    caminho = _caminho_seguro(foto.get("foto_path"))
    if not caminho:
        log(f"{envio_id}: foto_path ausente/inseguro — não arquiva, não apaga")
        return False
    status, dados = sb("GET", f"/storage/v1/object/jvgt-fotos/{caminho}", raw=True)
    if status != 200 or not dados:
        log(f"{envio_id}: download da caixa HTTP {status} — não apaga")
        return False
    destino = f"{envio_id}.jpg"
    try:
        sb("POST", f"/storage/v1/object/jvgt-arquivo/{destino}",
           payload=bytes(dados), content_type="image/jpeg")
    except urllib.error.HTTPError as e:
        if e.code != 409:  # 409 = já arquivado numa rodada anterior
            log(f"{envio_id}: upload arquivo HTTP {e.code} — não apaga")
            return False
    ficha = ficha_mod.criar_ficha(
        bytes(dados), arquivo=destino,
        categoria=gabarito.get("categoria"),
        registrado_em=foto.get("criado_em"))
    registro = {
        "envio_id": envio_id,
        "categoria": gabarito.get("categoria"),
        "verdade": gabarito.get("verdade"),
        "nao_da": gabarito.get("nao_da"),
        "foto_recebida_em": foto.get("criado_em"),
        "gabarito_recebido_em": gabarito.get("criado_em"),
        "arquivado_em": datetime.now(JST).isoformat(timespec="seconds"),
        "bytes": len(dados),
        "ficha": ficha,
    }
    try:
        sb("POST", f"/storage/v1/object/jvgt-arquivo/{envio_id}.ficha.json",
           payload=ficha)
    except urllib.error.HTTPError as e:
        if e.code != 409:
            log(f"{envio_id}: upload ficha HTTP {e.code} — não apaga")
            return False
    try:
        sb("POST", f"/storage/v1/object/jvgt-arquivo/{envio_id}.json",
           payload=registro)
    except urllib.error.HTTPError as e:
        if e.code != 409:
            log(f"{envio_id}: upload gabarito HTTP {e.code} — não apaga")
            return False
    return ficha


def apagar_da_caixa(envio_id, foto):
    caminho = _caminho_seguro(foto.get("foto_path"))
    if caminho:
        sb("DELETE", f"/storage/v1/object/jvgt-fotos/{caminho}")
    sb("DELETE", "/rest/v1/jvgt_envios?envio_id=eq."
       + urllib.parse.quote(str(envio_id), safe=""))


def tamanho_caixa():
    """Bytes ocupados no bucket da caixa (via listagem com metadados)."""
    try:
        _, objetos = sb("POST", "/storage/v1/object/list/jvgt-fotos",
                        payload={"prefix": "", "limit": 1000})
        total = 0
        for o in objetos or []:
            meta = o.get("metadata") or {}
            total += int(meta.get("size") or 0)
        return len(objetos or []), total
    except Exception as e:
        log(f"tamanho da caixa indisponível: {e}")
        return None, None


def main():
    if not SECRET:
        log("SUPABASE_AGAINDEX_SECRET ausente — rodada pulada")
        return 0
    _, linhas = sb("GET", "/rest/v1/jvgt_envios?select=*&order=criado_em.asc")
    linhas = linhas or []
    completos, pendentes = parear(linhas)
    log(f"caixa: {len(linhas)} linha(s), {len(completos)} par(es) completo(s), "
        f"{len(pendentes)} pendente(s)")

    indice = {"arquivados": [], "atualizado_em": None}
    if INDICE.exists():
        try:
            indice = json.loads(INDICE.read_text(encoding="utf-8"))
        except Exception:
            # indice corrompido != indice vazio: nao zera o historico
            log("indice-caixa.json ilegivel — rodada abortada, "
                "nada arquivado nem apagado")
            return 1
    ja = {a["envio_id"] for a in indice.get("arquivados", [])}

    apagados_agora = 0
    for envio_id in pedidos_apagar(linhas):
        if not _id_seguro(envio_id):
            log(f"{envio_id}: pedido de apagar com id inseguro — ignorado")
            continue
        if envio_id in ja:
            log(f"{envio_id}: pedido de apagar TARDIO (já arquivado) — "
                "arquivo preservado, decisão do Jarbas/Fabricio")
            continue
        foto = next((l for l in linhas if l["envio_id"] == envio_id
                     and l.get("tipo") == "foto"), {})
        apagar_da_caixa(envio_id, foto)
        apagados_agora += 1
        log(f"{envio_id}: apagado da caixa a pedido")
    if apagados_agora:
        linhas = [l for l in linhas
                  if l["envio_id"] not in set(pedidos_apagar(linhas))]
        completos, pendentes = parear(linhas)

    arquivados_agora = 0
    for envio_id, foto, gabarito in completos:
        ficha = arquivar(envio_id, foto, gabarito)
        if ficha:
            apagar_da_caixa(envio_id, foto)
            arquivados_agora += 1
            if envio_id not in ja:
                indice["arquivados"].append({
                    "envio_id": envio_id,
                    "foto_id": ficha["foto_id"],
                    "categoria": gabarito.get("categoria"),
                    "foto_recebida_em": foto.get("criado_em"),
                    "gabarito_recebido_em": gabarito.get("criado_em"),
                    "arquivado_em": datetime.now(JST).isoformat(timespec="seconds"),
                })
            log(f"{envio_id}: arquivado e caixa drenada")
        else:
            log(f"{envio_id}: arquivamento falhou — fica na caixa")

    cats = {}
    for a in indice.get("arquivados", []):
        c = a.get("categoria") or "sem-categoria"
        cats[c] = cats.get(c, 0) + 1
    indice["inventario"] = {"fotos_arquivadas": len(indice.get("arquivados", [])),
                            "por_categoria": cats}
    indice["atualizado_em"] = datetime.now(JST).isoformat(timespec="seconds")
    indice["pendentes_na_caixa"] = len(pendentes)
    INDICE.write_text(json.dumps(indice, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")

    n_obj, bytes_caixa = tamanho_caixa()
    if bytes_caixa is not None:
        log(f"bucket da caixa: {n_obj} objeto(s), {bytes_caixa} bytes")
        if bytes_caixa > LIMITE_AVISO_BYTES:
            log("AVISO: caixa passou de metade do armazenamento gratuito")
    log(f"fim: {arquivados_agora} arquivado(s) nesta rodada, "
        f"{len(pendentes)} pendente(s) esperando gabarito")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except urllib.error.HTTPError as e:
        if e.code == 402:
            # Cota da organizacao Supabase (2026-12-24): caixa
            # fica como esta, nada arquivado nem apagado;
            # degrada declarado em vez de vermelho de hora em hora.
            log("DEGRADADO: Supabase HTTP 402 (cota) — rodada "
                "pulada, caixa intacta")
            sys.exit(0)
        raise
