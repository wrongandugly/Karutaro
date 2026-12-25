#!/usr/bin/env python3
"""Estado publico da frota no ramo `estado-frota` (opcao A, 2026-12-24).

O Supabase estourou o cached egress gratuito (HTTP 402 na
organizacao inteira) e a caca/montagem ficaram degradadas: as
estacoes congelaram em 900/1.234. Decisao do Fabricio (opcao A):
o estado OPERACIONAL que ja e ou sera publico (filas de estacoes,
fatos publicados/a publicar, entregas da caca, biblioteca michi)
mora num ramo proprio do GitHub, `estado-frota`, sob `estado/`.
O Supabase fica so com segredo: gabarito JVGT/Ground Truth, banco
bruto fora da allowlist abaixo, chaves e dados pessoais — nada
disso entra aqui; na duvida, fica no cofre e declara.

Regras duras deste modulo:
- ALLOWLIST fechada: so os padroes PUBLICOS sobem. Qualquer outro
  arquivo (procedimentos, avaliacao, visao, licoes, fixtures,
  plans/track/rep, gabarito...) continua no cofre.
- AUDITORIA antes de subir: padrao de chave/token/senha/gabarito/
  dado pessoal conhecido = falha alto, nada sobe.
- MESCLA 3 vias na subida (base da descida x remoto x local) pela
  mescla canonica existente (empresa.cofre_empresa.mesclar_caderno:
  facts pelo hunter, filas por conjunto, resto uniao do salva.py).
  Conflito impossivel = falha alto, nunca sobrescreve.
- DEDUP declarado: duplicatas por chave natural sao CONTADAS no
  manifesto, nunca removidas em silencio por este modulo.
- Sem estado no ramo: `restaurar` degrada declarado (marcador
  .estado-ausente) e o workflow pula o que depende do banco —
  nao inventa estado.

Comandos:
  python3 estado_frota.py restaurar   # ramo -> disco (+ base)
  python3 estado_frota.py salvar "msg"  # disco -> ramo (mescla)
  python3 estado_frota.py semear      # 1a subida: cache/cofre ->
                                      # reconstrói results que
                                      # faltam -> salvar
  python3 estado_frota.py auditar [arquivos...]
  python3 estado_frota.py reconciliar # cofre voltou: baixar do
                                      # cofre antes (workflow) e
                                      # mesclar sem perda (= salvar)

Rollback: ver estado/README.md no ramo (reverter os workflows
hunt/montagem pro cofre e apagar o ramo; o cofre nunca foi
apagado, entao nao ha perda).
"""
import fnmatch
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
RAMO = "estado-frota"
PREFIXO = "estado"
BASE_SNAPSHOT = RAIZ / ".estado-base"
PRONTO = RAIZ / ".estado-pronto"
AUSENTE = RAIZ / ".estado-ausente"

# Estado operacional publico (ja publicado ou destinado a pagina).
# Fora desta lista = cofre, sem excecao neste modulo.
PUBLICOS = [
    "facts.json",
    "wants.json",
    "leve.json",
    "profundos.json",
    "dificeis.json",
    "dificeis-resumo.json",
    "biblioteca/michi/base.json",
    "biblioteca/michi/ondas/*.json",
    "biblioteca/banho/cafes.json",
    "biblioteca/banho/onsen.json",
    "biblioteca/banho/sento.json",
    "biblioteca/esqui/*.json",
    "banhos/fila.json",
    "banhos/fila-cafes.json",
    "results-*.json",
]
# Sem estes, caca/montagem nao andam sem inventar: degrada.
ESSENCIAIS = ["facts.json", "wants.json",
              "biblioteca/michi/base.json"]

# Auditoria de privacidade: achou = nao sobe, falha alto.
PROIBIDOS = [
    (r"sb_secret_[A-Za-z0-9_-]+", "chave secreta Supabase"),
    (r"service_role", "service_role Supabase"),
    (r"SUPABASE_[A-Z_]*SECRET\s*[:=]\s*\S+", "segredo Supabase"),
    (r"eyJ[A-Za-z0-9_-]{20,}\.eyJ[A-Za-z0-9_-]{10,}", "JWT"),
    (r"sk-[A-Za-z0-9]{20,}", "chave sk-"),
    (r"AIza[0-9A-Za-z_-]{20,}", "chave Google"),
    (r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}",
     "token GitHub"),
    (r"AKIA[0-9A-Z]{16}", "chave AWS"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "chave privada"),
    (r'"(password|senha|token|secret|api_key|apikey|'
     r'access_token|refresh_token)"\s*:\s*"[^"]+"',
     "campo de segredo com valor"),
    (r"(?i)\bgabarito\b", "gabarito"),
    (r"(?i)\bjvgt\b|ground[-_ ]truth|benchmark-v[12]\b",
     "JVGT/Ground Truth"),
    (r"(?i)fabricio[^\s\"']*@[^\s\"']+|akauana[^\s\"']*@[^\s\"']+",
     "e-mail pessoal conhecido"),
]
# Suspeito declarado no manifesto (nao bloqueia sozinho: pagina
# oficial de estacao pode publicar e-mail comercial).
SUSPEITOS = [
    (r"[A-Za-z0-9._%+-]+@(gmail|outlook|hotmail|yahoo)\."
     r"[A-Za-z.]+", "e-mail em dominio pessoal"),
]


def permitido(rel):
    return any(fnmatch.fnmatch(rel, p) for p in PUBLICOS)


def auditar_bytes(rel, dados):
    """Devolve (proibidos, suspeitos) — listas de rotulos."""
    texto = dados.decode("utf-8", "replace")
    proibidos = [rotulo for padrao, rotulo in PROIBIDOS
                 if re.search(padrao, texto)]
    suspeitos = []
    for padrao, rotulo in SUSPEITOS:
        n = len(re.findall(padrao, texto))
        if n:
            suspeitos.append(f"{rotulo}: {n}")
    return proibidos, suspeitos


def _git(*args, cwd=None, ok=(0,)):
    r = subprocess.run(["git", *args], cwd=cwd or RAIZ,
                       capture_output=True, text=True)
    if r.returncode not in ok:
        raise SystemExit(
            f"estado-frota: git {' '.join(args[:3])}... falhou "
            f"({r.returncode}): {r.stderr.strip()[:300]}")
    return r


def _arquivos_locais():
    achados = []
    for padrao in PUBLICOS:
        for caminho in sorted(glob.glob(str(RAIZ / padrao))):
            rel = str(Path(caminho).relative_to(RAIZ))
            if Path(caminho).is_file():
                achados.append(rel)
    return sorted(set(achados))


def _contagem(rel, dados):
    """Contagem por tipo + duplicatas declaradas (sem remover)."""
    try:
        obj = json.loads(dados)
    except Exception:
        return {"bytes": len(dados), "json": False}
    info = {"bytes": len(dados),
            "sha256": hashlib.sha256(dados).hexdigest()[:16]}
    if isinstance(obj, list):
        info["itens"] = len(obj)
        chaves = []
        for it in obj:
            if isinstance(it, dict):
                if rel == "wants.json" and "number" in it:
                    chaves.append(it["number"])
                elif rel == "facts.json":
                    chaves.append((it.get("want_number"),
                                   it.get("name"), it.get("url")))
            elif isinstance(it, (int, str)):
                chaves.append(it)
        if chaves:
            dup = sum(n - 1 for n in Counter(
                map(repr, chaves)).values() if n > 1)
            info["duplicatas_chave_natural"] = dup
    elif isinstance(obj, dict):
        info["chaves"] = len(obj)
        if isinstance(obj.get("itens"), list):
            info["itens"] = len(obj["itens"])
        if isinstance(obj.get("places"), list):
            info["places"] = len(obj["places"])
    return info


def _worktree_ramo():
    """Fetch do ramo e worktree temporaria. None se ramo nao existe."""
    r = _git("fetch", "origin", RAMO, ok=(0, 128))
    if r.returncode != 0:
        return None, None
    tmp = Path(tempfile.mkdtemp(prefix="estado-frota-"))
    _git("worktree", "add", "--detach", str(tmp),
         f"origin/{RAMO}")
    return tmp, f"origin/{RAMO}"


def _limpar_worktree(tmp):
    if tmp:
        _git("worktree", "remove", "--force", str(tmp), ok=(0, 128))


def restaurar():
    PRONTO.unlink(missing_ok=True)
    AUSENTE.unlink(missing_ok=True)
    tmp, _ref = _worktree_ramo()
    if tmp is None:
        AUSENTE.write_text("ramo estado-frota nao existe\n", encoding="utf-8")
        print("estado-frota: AVISO DEGRADADO — ramo nao existe; "
              "turno segue sem banco, nada inventado")
        return 0
    try:
        origem = tmp / PREFIXO
        rels = []
        if origem.is_dir():
            for caminho in sorted(origem.rglob("*.json")):
                rel = str(caminho.relative_to(origem))
                if rel == "MANIFESTO.json":
                    continue
                if not permitido(rel):
                    print(f"estado-frota: IGNORADO fora da "
                          f"allowlist no ramo: {rel}")
                    continue
                rels.append(rel)
        faltam = [e for e in ESSENCIAIS if e not in rels]
        resultados = [r for r in rels
                      if r.startswith("results-")]
        if faltam or not resultados:
            AUSENTE.write_text(
                f"essenciais faltando: {faltam}; "
                f"results: {len(resultados)}\n",
                encoding="utf-8")
            print(f"estado-frota: AVISO DEGRADADO — estado "
                  f"incompleto (faltam {faltam}, "
                  f"{len(resultados)} results); turno segue sem "
                  f"banco, nada inventado")
            return 0
        for rel in rels:
            dados = (origem / rel).read_bytes()
            proibidos, _s = auditar_bytes(rel, dados)
            if proibidos:
                raise SystemExit(
                    f"estado-frota: {rel} no ramo contem "
                    f"{proibidos} — restauracao recusada")
            destino = RAIZ / rel
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_bytes(dados)
            base = BASE_SNAPSHOT / rel
            base.parent.mkdir(parents=True, exist_ok=True)
            base.write_bytes(dados)
        PRONTO.write_text(
            f"{len(rels)} arquivos, {len(resultados)} results\n",
            encoding="utf-8")
        print(f"estado-frota: restaurados {len(rels)} arquivos "
              f"({len(resultados)} results) do ramo {RAMO}")
        return 0
    finally:
        _limpar_worktree(tmp)


def _mesclar(rel, base_b, remoto_b, local_b):
    sys.path.insert(0, str(RAIZ))
    from empresa.cofre_empresa import mesclar_caderno
    return mesclar_caderno(rel, base_b, remoto_b, local_b)


def salvar(mensagem):
    rels = _arquivos_locais()
    if not rels:
        raise SystemExit("estado-frota: nenhum arquivo publico "
                         "no disco — nada a salvar")
    # Auditoria ANTES de qualquer escrita no ramo.
    auditoria = {}
    for rel in rels:
        dados = (RAIZ / rel).read_bytes()
        proibidos, suspeitos = auditar_bytes(rel, dados)
        if proibidos:
            raise SystemExit(
                f"estado-frota: {rel} contem {proibidos} — "
                f"subida recusada, fica no cofre")
        if suspeitos:
            auditoria[rel] = suspeitos
    for volta in range(3):
        tmp, _ref = _worktree_ramo()
        if tmp is None:
            raise SystemExit(
                f"estado-frota: ramo {RAMO} nao existe — criar "
                f"o ramo antes (ver estado/README.md)")
        try:
            destino = tmp / PREFIXO
            destino.mkdir(parents=True, exist_ok=True)
            manifesto = {}
            mudou = False
            for rel in rels:
                local_b = (RAIZ / rel).read_bytes()
                remoto_p = destino / rel
                remoto_b = (remoto_p.read_bytes()
                            if remoto_p.is_file() else None)
                base_p = BASE_SNAPSHOT / rel
                base_b = (base_p.read_bytes()
                          if base_p.is_file() else None)
                if remoto_b is None or remoto_b == local_b:
                    dados = local_b
                elif base_b is not None and remoto_b == base_b:
                    dados = local_b
                else:
                    try:
                        dados = _mesclar(rel, base_b, remoto_b,
                                         local_b)
                    except Exception as e:
                        raise SystemExit(
                            f"estado-frota: {rel} andou no ramo "
                            f"e a mescla falhou ({type(e).__name__}"
                            f": {e}) — subida recusada pra nao "
                            f"apagar trabalho alheio")
                    print(f"estado-frota: {rel} mesclado 3 vias "
                          f"(remoto {len(remoto_b)} + local "
                          f"{len(local_b)} -> {len(dados)} bytes)")
                proibidos, _s = auditar_bytes(rel, dados)
                if proibidos:
                    raise SystemExit(
                        f"estado-frota: {rel} mesclado contem "
                        f"{proibidos} — subida recusada")
                if remoto_b != dados:
                    remoto_p.parent.mkdir(parents=True,
                                          exist_ok=True)
                    remoto_p.write_bytes(dados)
                    mudou = True
                # O fundido volta pro disco e vira a nova base.
                (RAIZ / rel).write_bytes(dados)
                base_p.parent.mkdir(parents=True, exist_ok=True)
                base_p.write_bytes(dados)
                manifesto[rel] = _contagem(rel, dados)
            man = {
                "atualizado_em": datetime.now(
                    timezone.utc).isoformat(),
                "ramo": RAMO,
                "arquivos": manifesto,
                "auditoria_suspeitos": auditoria,
                "reconstrucao": (json.loads(
                    (RAIZ / ".estado-reconstrucao.json")
                    .read_bytes())
                    if (RAIZ / ".estado-reconstrucao.json")
                    .is_file() else None),
                "ficou_no_cofre": (
                    "gabarito JVGT/Ground Truth, banco bruto fora "
                    "da allowlist (procedimentos, avaliacao, "
                    "visao, licoes, fixtures, plans/track/rep/"
                    "changes, mapa-sites, classificador, leitor, "
                    "faxina, revisor, arrumador), chaves e dados "
                    "pessoais"),
            }
            man_b = (json.dumps(man, ensure_ascii=False,
                                indent=1, sort_keys=True)
                     + "\n").encode()
            man_p = destino / "MANIFESTO.json"
            if not man_p.is_file() or man_p.read_bytes() != man_b:
                # Manifesto so muda se o estado mudou (timestamp
                # nao forca commit a cada turno).
                antigo = {}
                if man_p.is_file():
                    try:
                        antigo = json.loads(man_p.read_bytes())
                    except Exception:
                        antigo = {}
                if mudou or antigo.get("arquivos") != manifesto:
                    man_p.write_bytes(man_b)
                    mudou = True
            if not mudou:
                print("estado-frota: estado identico ao ramo — "
                      "sem commit")
                return 0
            _git("add", PREFIXO, cwd=tmp)
            _git("-c", "user.name=karutaro", "-c",
                 "user.email=karutaro@wrongandugly.local",
                 "commit", "-m", mensagem, cwd=tmp)
            r = _git("push", "origin", f"HEAD:{RAMO}", cwd=tmp,
                     ok=(0, 1))
            if r.returncode == 0:
                total = sum(v.get("itens", 0)
                            for v in manifesto.values())
                print(f"estado-frota: salvo no ramo {RAMO}: "
                      f"{len(rels)} arquivos, {total} itens "
                      f"contados")
                return 0
            print(f"estado-frota: push recusado (volta "
                  f"{volta + 1}/3) — refetch e remescla")
        finally:
            _limpar_worktree(tmp)
    raise SystemExit("estado-frota: push nao estabilizou em 3 "
                     "voltas — estado NAO salvo, falha alto")


def _norm(texto):
    return re.sub(r"[\s　]+", "", texto or "")


def reconstruir_results():
    """Results que so existiam no cofre travado: reconstrói SO os
    cuja estacao ja esta publicada com leitura na pagina do
    diretorio e cujos lugares oficiais estao no facts.json (cache).
    Marcado _reconstruido; o resto fica sem entrega, declarado —
    nenhum veredito inventado."""
    facts_p, wants_p = RAIZ / "facts.json", RAIZ / "wants.json"
    pagina_p = RAIZ / "diretorio/michi-no-eki.html"
    if not (facts_p.is_file() and wants_p.is_file()
            and pagina_p.is_file()):
        print("estado-frota: sem facts/wants/pagina — "
              "reconstrucao pulada, declarado")
        return 0
    m = re.search(r"const DATA = (\{.*?\});\n",
                  pagina_p.read_text(encoding="utf-8"), re.S)
    if not m:
        print("estado-frota: DATA da pagina nao achado — "
              "reconstrucao pulada, declarado")
        return 0
    data = json.loads(m.group(1))
    publicadas = set()
    for pref in data.get("prefs") or []:
        for st in pref.get("stations") or []:
            if st.get("v"):
                publicadas.add((_norm(pref.get("jp")),
                                _norm(st.get("m")),
                                _norm(st.get("n"))))
    facts = json.loads(facts_p.read_bytes())
    oficiais = {}
    for it in facts:
        if isinstance(it, dict) and it.get("layer") == "oficial":
            oficiais.setdefault(it.get("want_number"),
                                []).append(it)
    wants = json.loads(wants_p.read_bytes())
    feitos = sem = 0
    for w in wants:
        if not isinstance(w, dict):
            continue
        wn = w.get("number")
        destino = RAIZ / f"results-{wn}.json"
        if destino.is_file():
            continue
        mm = re.match(r"道の駅\s*(.+?)\s*\((.+)\)\s*$",
                      w.get("what") or "")
        if not mm or not oficiais.get(wn):
            continue
        nome, parens = mm.group(1), mm.group(2)
        achou = any(_norm(nome) == n and parens.startswith(jp)
                    and _norm(parens[len(jp):]) == muni
                    for jp, muni, n in
                    [(j, mu, n) for (j, mu, n) in publicadas])
        if not achou:
            sem += 1
            continue
        passada = ("leve" if any(p.get("passada") == "leve"
                                 for p in oficiais[wn])
                   else "completa")
        res = {
            "kind": "fato", "want_number": wn, "eye": "on",
            "parcial": False, "passada": passada,
            "places": oficiais[wn],
            "_reconstruido": {
                "fonte": "facts.json (cache) + estacao publicada "
                         "com leitura em diretorio/michi-no-eki"
                         ".html",
                "motivo": "results original so no cofre Supabase "
                          "travado (402) em 2026-12-24",
                "em": datetime.now(timezone.utc).isoformat(),
            },
        }
        destino.write_text(json.dumps(res, ensure_ascii=False,
                                      indent=1),
                           encoding="utf-8")
        feitos += 1
    print(f"estado-frota: results reconstruidos {feitos}; "
          f"wants michi com fatos mas sem publicacao (ficam sem "
          f"entrega, declarado): {sem}")
    return feitos


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "restaurar":
        return restaurar()
    if cmd == "salvar":
        return salvar(sys.argv[2] if len(sys.argv) > 2
                      else "estado-frota: atualiza estado publico")
    if cmd == "semear":
        faltam = [e for e in ESSENCIAIS
                  if not (RAIZ / e).is_file()]
        if faltam:
            semear_historico()
            faltam = [e for e in ESSENCIAIS
                      if not (RAIZ / e).is_file()]
        if faltam:
            print(f"estado-frota: AVISO DEGRADADO — semeadura "
                  f"sem essenciais {faltam} (cache vazio e cofre "
                  f"travado?); nada sobe, nada inventado")
            return 0
        reconstruir_results()
        reconstruir_complemento()
        return salvar("estado-frota: semeadura do estado publico "
                      "(opcao A, cofre 402)")
    if cmd == "reconciliar":
        # Cofre voltou: o workflow baixa do cofre antes; aqui a
        # mescla 3 vias junta cofre+ramo sem perda (uniao/fatos
        # canonicos), duplicata contada no manifesto.
        return salvar("estado-frota: reconciliacao cofre x ramo")
    if cmd == "auditar":
        alvos = sys.argv[2:] or _arquivos_locais()
        ruim = 0
        for rel in alvos:
            if not permitido(rel):
                print(f"{rel}: FORA DA ALLOWLIST — fica no cofre")
                ruim += 1
                continue
            proibidos, suspeitos = auditar_bytes(
                rel, (RAIZ / rel).read_bytes())
            print(f"{rel}: proibidos={proibidos} "
                  f"suspeitos={suspeitos}")
            ruim += bool(proibidos)
        return 1 if ruim else 0
    print(__doc__)
    return 2




# --- Reconstrucao declarada (cofre travado, cache vazio) ---
# Provado 2026-12-24: cache cofre-banco so guarda ~19 KB (turnos
# degradados salvaram cache quase vazio e os cheios sairam) e o
# cofre responde 402. O estado real mais novo fora do cofre e o
# historico do proprio repo: commit pai da limpeza de 14/12
# (797 fichas montadas; publicadas hoje: 900). Semeadura =
# historico real + complemento reconstruido da pagina publicada
# (fichas com leitura que o historico nao cobre, marcadas
# _reconstruido, citacoes vazias declaradas) + wants/fila pras
# estacoes ainda nao lidas. Cobertura e residuo vao pro
# manifesto; quando o cofre voltar, reconciliar mescla sem perda
# (o estado do cofre, mais novo, entra pela uniao/fatos canonicos
# e as reconstruidas sao substituidas pela leitura real na
# proxima montagem que as cobrir).
SHA_HISTORICO = "0003d19dc4b1a0e691aeb5cd8f7b8d82812ffd02"


def semear_historico(sha=SHA_HISTORICO):
    _git("fetch", "--depth=1", "origin", sha, ok=(0, 128))
    existe = _git("cat-file", "-e", f"{sha}^{{commit}}",
                  ok=(0, 128))
    if existe.returncode != 0:
        _git("fetch", "--unshallow", "origin", ok=(0, 128))
        existe = _git("cat-file", "-e", f"{sha}^{{commit}}",
                      ok=(0, 128))
    if existe.returncode != 0:
        print("estado-frota: historico inacessivel — semeadura "
              "sem ele, declarado")
        return 0
    lista = _git("ls-tree", "-r", "--name-only", sha).stdout
    extraidos = 0
    for rel in lista.splitlines():
        if not permitido(rel) or (RAIZ / rel).is_file():
            continue
        dados = subprocess.run(
            ["git", "show", f"{sha}:{rel}"], cwd=RAIZ,
            capture_output=True).stdout
        if not dados:
            continue
        destino = RAIZ / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(dados)
        extraidos += 1
    print(f"estado-frota: historico {sha[:8]} extraiu "
          f"{extraidos} arquivos da allowlist")
    return extraidos


def _pagina_data():
    pagina = RAIZ / "diretorio/michi-no-eki.html"
    if not pagina.is_file():
        return None
    m = re.search(r"const DATA = (\{.*?\});\n",
                  pagina.read_text(encoding="utf-8"), re.S)
    return json.loads(m.group(1)) if m else None


def reconstruir_complemento():
    data = _pagina_data()
    if not data:
        print("estado-frota: pagina sem DATA — complemento "
              "pulado, declarado")
        return {}
    # Cobertura do estado local: ondas + facts oficiais (via wants)
    cobertas = set()
    for caminho in glob.glob(
            str(RAIZ / "biblioteca/michi/ondas/*.json")):
        if "reconstruidas" in caminho:
            continue
        try:
            onda = json.loads(Path(caminho).read_bytes())
        except Exception:
            continue
        for rec in onda.get("stations") or []:
            cobertas.add((_norm(rec.get("muni")),
                          _norm(rec.get("name"))))
    wants = []
    if (RAIZ / "wants.json").is_file():
        wants = json.loads((RAIZ / "wants.json").read_bytes())
    por_numero = {w.get("number"): w for w in wants
                  if isinstance(w, dict)}
    facts_cobertos = set()
    if (RAIZ / "facts.json").is_file():
        for it in json.loads((RAIZ / "facts.json").read_bytes()):
            if isinstance(it, dict) and \
                    it.get("layer") == "oficial":
                facts_cobertos.add(it.get("want_number"))
    for wn in facts_cobertos:
        w = por_numero.get(wn) or {}
        mm = re.match(r"道の駅\s*(.+?)\s*\((.+)\)\s*$",
                      w.get("what") or "")
        if mm:
            parens = mm.group(2)
            muni = re.sub(r"^.{2,3}[都道府県]", "", parens)
            cobertas.add((_norm(muni), _norm(mm.group(1))))
    # Fichas publicadas com leitura fora da cobertura -> onda
    # reconstruida (veredito publicado, citacao vazia declarada)
    reconstruidas = []
    publicadas = 0
    for pref in data.get("prefs") or []:
        for st in pref.get("stations") or []:
            if not st.get("v"):
                continue
            publicadas += 1
            if (_norm(st.get("m")), _norm(st.get("n"))) in cobertas:
                continue
            v = st["v"]
            lido = None
            mm = re.match(r"(\d{2})/(\d{2})/(\d{4})",
                          v.get("lido") or "")
            if mm:
                lido = f"{mm.group(3)}-{mm.group(2)}-{mm.group(1)}"
            reconstruidas.append({
                "name": st.get("n"), "muni": st.get("m"),
                "banho": v.get("b"),
                "especialidade": v.get("e"),
                "cenario": v.get("c"), "hours": v.get("h"),
                "quotes": {"onsen": "", "car_sleep": "",
                           "dog": "", "status": ""},
                "rv_park": None,
                "shachuhaku_proibido": v.get("proib"),
                "shachuhaku": v.get("shach"),
                "pet": v.get("pet"), "fechamento": v.get("fech"),
                "source": v.get("src") or st.get("u") or "",
                "lido_em": lido, "passada": v.get("passada"),
                "formato": v.get("formato"),
                "pendente": v.get("pend"),
                "_reconstruido": {
                    "fonte": "diretorio/michi-no-eki.html "
                             "publicado (veredito sem citacao)",
                    "motivo": "estado so no cofre 402 e no "
                              "historico de 2026-12-13 (797/900)",
                    "em": datetime.now(timezone.utc).isoformat()},
            })
    destino = RAIZ / ("biblioteca/michi/ondas/"
                      "reconstruidas-2026-12-24.json")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(
        {"gerado_em": datetime.now(timezone.utc).date().isoformat(),
         "nota_geral": "Fichas reconstruidas da pagina publicada "
                       "em 2026-12-24 (cofre Supabase 402); "
                       "veredito publicado, citacoes vazias "
                       "declaradas ate a reconciliacao com o cofre.",
         "stations": reconstruidas},
        ensure_ascii=False, indent=1), encoding="utf-8")
    # Wants pras estacoes do cadastro sem want e sem leitura
    # publicada + fila leve pras nao cobertas
    lidas = {(_norm(st.get("m")), _norm(st.get("n")))
             for pref in data.get("prefs") or []
             for st in pref.get("stations") or [] if st.get("v")}
    tem_want = set()
    for w in wants:
        mm = re.match(r"道の駅\s*(.+?)\s*\((.+)\)\s*$",
                      w.get("what") or "")
        if mm:
            muni = re.sub(r"^.{2,3}[都道府県]", "", mm.group(2))
            tem_want.add((_norm(muni), _norm(mm.group(1))))
    novos_wants = 0
    proximo = max([w.get("number") or 0 for w in wants],
                  default=0) + 1
    cadastro_p = RAIZ / "cadastro-michi.json"
    if cadastro_p.is_file():
        for c in json.loads(cadastro_p.read_bytes()):
            chave = (_norm(c.get("loc")), _norm(c.get("name")))
            if chave in tem_want or chave in lidas:
                continue
            wants.append({
                "number": proximo,
                "what": f"道の駅 {c.get('name')} "
                        f"({c.get('pref')}{c.get('loc')})",
                "ceiling": None,
                "details": "Fila reconstruida 2026-12-24 (cofre "
                           "402): leia a pagina oficial e "
                           "responda banho/pernoite/pet/"
                           "fechamento com citacao literal.",
                "deadline": None, "active": True, "kind": "fato",
                "origem": "fila-estacoes-reconstruida",
                "estado": "ativa",
                "_reconstruido": True})
            tem_want.add(chave)
            proximo += 1
            novos_wants += 1
        (RAIZ / "wants.json").write_text(
            json.dumps(wants, ensure_ascii=False, indent=1),
            encoding="utf-8")
    leve = []
    if (RAIZ / "leve.json").is_file():
        try:
            leve = json.loads((RAIZ / "leve.json").read_bytes())
        except Exception:
            leve = []
    fila = list(leve)
    for w in wants:
        mm = re.match(r"道の駅\s*(.+?)\s*\((.+)\)\s*$",
                      w.get("what") or "")
        if not mm or w.get("number") in facts_cobertos:
            continue
        muni = re.sub(r"^.{2,3}[都道府県]", "", mm.group(2))
        chave = (_norm(muni), _norm(mm.group(1)))
        if chave in lidas or chave in cobertas:
            continue
        if w.get("number") not in fila:
            fila.append(w.get("number"))
    (RAIZ / "leve.json").write_text(json.dumps(fila),
                                    encoding="utf-8")
    resumo = {"publicadas_com_leitura": publicadas,
              "fichas_reconstruidas": len(reconstruidas),
              "wants_novos_reconstruidos": novos_wants,
              "fila_leve": len(fila),
              "fonte_historico": SHA_HISTORICO}
    (RAIZ / ".estado-reconstrucao.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(f"estado-frota: complemento reconstruido {resumo}")
    return resumo


if __name__ == "__main__":
    sys.exit(main())
