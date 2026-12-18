#!/usr/bin/env python3
"""Robo de reparo padrao da frota (receita escrita, cota gratis).

Vigia paginas/diretorios publicados contra o ultimo estado bom.
Regressao CONHECIDA (encolheu, perdeu marcador, teto vazou no
quadro) -> restaura a ultima versao boa do historico git e
registra evidencia. Defeito NOVO ou restauracao insegura ->
nao chuta conserto: preserva, diagnostica e chama humano (issue).
Nunca inventa conteudo: so restaura o que ja foi publicado bom.
"""
import hashlib, json, os, re, subprocess, sys
from datetime import datetime, timezone

ALVOS = [
    {"path": "diretorio/resumo.json", "json_campo": "montadas", "marcadores": ["montadas"]},
    {"path": "diretorio/michi-no-eki.html", "marcadores": ["AGAINDEX"]},
    {"path": "diretorio/en/michi-no-eki.html", "marcadores": ["AGAINDEX"]},
    {"path": "diretorio/ja/michi-no-eki.html", "marcadores": ["AGAINDEX"]},
    {"path": "diretorio/banhos.html", "marcadores": ["AGAINDEX"]},
    {"path": "casa/index.html", "marcadores": ["AGAINDEX"]},
    {"path": "casa/en/index.html", "marcadores": ["AGAINDEX"]},
    {"path": "casa/ja/index.html", "marcadores": ["AGAINDEX"]},
    {"path": "casa/weatherfit.html", "marcadores": ["weatherfit"]},
    {"path": "board.json", "marcadores": ["quadro"], "sem_teto": True},
]
LIMIAR_BYTES = 0.7  # encolher >30% vs ultimo bom = regressao

def medir(alvo, dados: bytes):
    texto = dados.decode("utf-8", "replace")
    m = {"bytes": len(dados), "sha256": hashlib.sha256(dados).hexdigest(),
         "marcadores_ok": all(x in texto for x in alvo.get("marcadores", [])),
         "contagem": None, "teto_vazado": False}
    if alvo.get("json_campo"):
        try: m["contagem"] = json.loads(texto).get(alvo["json_campo"])
        except Exception: m["contagem"] = None
    if alvo.get("sem_teto"):
        m["teto_vazado"] = bool(re.search(r'"ceiling"\s*:\s*(?!null)[0-9]', texto))
    return m

def diagnosticar(alvo, atual, bom):
    """Retorna (tipo, conhecido). tipo None = saudavel."""
    if atual is None: return ("arquivo_ausente", True)
    if atual["teto_vazado"]: return ("teto_vazado", True)
    if not atual["marcadores_ok"]: return ("marcador_perdido", True)
    if bom:
        if atual["contagem"] is not None and bom.get("contagem") is not None \
           and atual["contagem"] < bom["contagem"]:
            return ("contagem_encolheu", True)
        if atual["bytes"] < bom["bytes"] * LIMIAR_BYTES:
            return ("pagina_encolheu", True)
    if atual["bytes"] == 0: return ("pagina_vazia", True)
    return (None, True)

CAUSAS = {
    "contagem_encolheu": "base/entrega ausente na montagem (ex.: cofre nao baixado)",
    "pagina_encolheu": "montagem sem base ou gerador truncado",
    "marcador_perdido": "gerador/camada sobrescreveu a pagina",
    "pagina_vazia": "geracao falhou e publicou vazio",
    "arquivo_ausente": "limpeza/migracao removeu arquivo publicado",
    "teto_vazado": "quadro regenerado sem a regua de minimizacao",
}

def reparar(raiz, estado, restaurar):
    """restaurar(path, commit) -> bytes|None. Retorna relatorio dict."""
    rel = {"quando": datetime.now(timezone.utc).isoformat(), "saudaveis": [],
           "reparados": [], "chamar_humano": []}
    bons = estado.setdefault("ultimo_bom", {})
    for alvo in ALVOS:
        p = os.path.join(raiz, alvo["path"])
        dados = open(p, "rb").read() if os.path.exists(p) else None
        atual = medir(alvo, dados) if dados is not None else None
        bom = bons.get(alvo["path"])
        tipo, conhecido = diagnosticar(alvo, atual, bom)
        if tipo is None:
            bons[alvo["path"]] = {**atual, "commit": estado.get("commit_atual")}
            rel["saudaveis"].append(alvo["path"]); continue
        entrada = {"path": alvo["path"], "tipo": tipo,
                   "causa_provavel": CAUSAS.get(tipo, "desconhecida"),
                   "atual": atual, "ultimo_bom": bom}
        if tipo == "teto_vazado" and dados is not None:
            novo = re.sub(rb'"ceiling"\s*:\s*[0-9.]+', b'"ceiling": null', dados)
            open(p, "wb").write(novo)
            entrada["acao"] = "teto removido do JSON publico"
            rel["reparados"].append(entrada); continue
        if conhecido and bom and bom.get("commit"):
            versao = restaurar(alvo["path"], bom["commit"])
            if versao is not None:
                conferida = medir(alvo, versao)
                if conferida["marcadores_ok"] and conferida["bytes"] >= bom["bytes"] * LIMIAR_BYTES:
                    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
                    open(p, "wb").write(versao)
                    entrada["acao"] = f"restaurado do ultimo bom ({bom['commit'][:8]})"
                    rel["reparados"].append(entrada); continue
        entrada["acao"] = "sem restauracao segura: preservado, humano chamado"
        rel["chamar_humano"].append(entrada)
    rel["verde"] = not rel["chamar_humano"]
    return rel

def restaurar_git(raiz):
    def _r(path, commit):
        r = subprocess.run(["git", "-C", raiz, "show", f"{commit}:{path}"],
                           capture_output=True)
        return r.stdout if r.returncode == 0 else None
    return _r

def main():
    raiz = os.getcwd()
    estado_path = os.path.join(raiz, "reparo/estado.json")
    estado = json.load(open(estado_path, encoding="utf-8")) if os.path.exists(estado_path) else {}
    head = subprocess.run(["git", "-C", raiz, "rev-parse", "HEAD"],
                          capture_output=True, text=True)
    estado["commit_atual"] = head.stdout.strip() or None
    rel = reparar(raiz, estado, restaurar_git(raiz))
    json.dump(estado, open(estado_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(rel, open(os.path.join(raiz, "reparo/relatorio.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    linhas = [f"# Reparo padrao — {rel['quando']}", "",
              f"Saudaveis: {len(rel['saudaveis'])} · Reparados: {len(rel['reparados'])}"
              f" · Chamar humano: {len(rel['chamar_humano'])}", ""]
    for e in rel["reparados"]:
        linhas.append(f"- REPARADO {e['path']}: {e['tipo']} — {e['acao']}. Causa provavel: {e['causa_provavel']}.")
    for e in rel["chamar_humano"]:
        linhas.append(f"- HUMANO {e['path']}: {e['tipo']} — {e['acao']}. Causa provavel: {e['causa_provavel']}.")
    open(os.path.join(raiz, "reparo/relatorio.md"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")
    print("\n".join(linhas))
    return 0 if rel["verde"] else 1

if __name__ == "__main__":
    sys.exit(main())
