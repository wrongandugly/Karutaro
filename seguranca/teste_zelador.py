#!/usr/bin/env python3
"""Testes do zelador — lógica de veredito sobre fixtures + a regra do corpo
descartado (o conteúdo de um caminho sensível NUNCA entra no relatório).
Roda sem rede: python3 teste_zelador.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import zelador  # noqa: E402

falhas = []


def checa(nome, cond):
    print(("OK  " if cond else "FALHA ") + nome)
    if not cond:
        falhas.append(nome)


# --- certificado ---
checa("cert 90 dias = OK", zelador.veredito_certificado(90) == "OK")
checa("cert 10 dias = atenção", zelador.veredito_certificado(10) == "atenção")
checa("cert vencido = problema", zelador.veredito_certificado(-1) == "problema")
checa("cert sem data = problema", zelador.veredito_certificado(None) == "problema")

# --- redirect http->https ---
checa("301 pra https = OK", zelador.veredito_redirect_http(301, "https://x/") == "OK")
checa("200 sem redirect = atenção", zelador.veredito_redirect_http(200, None) == "atenção")

# --- cabeçalhos ---
completos = {"Content-Security-Policy": "default-src 'self'",
             "Strict-Transport-Security": "max-age=31536000",
             "X-Content-Type-Options": "nosniff",
             "Referrer-Policy": "no-referrer",
             "X-Frame-Options": "DENY"}
vs = {v["nome"]: v for v in zelador.vereditos_cabecalhos(completos)}
checa("cabeçalhos completos todos OK", all(v["veredito"] == "OK" for v in vs.values()))
vazios = {v["nome"]: v for v in zelador.vereditos_cabecalhos({})}
checa("sem cabeçalhos todos atenção", all(v["veredito"] == "atenção" for v in vazios.values()))
so_csp = {v["nome"]: v for v in zelador.vereditos_cabecalhos(
    {"Content-Security-Policy": "frame-ancestors 'none'"})}
checa("frame-ancestors no CSP protege o frame",
      so_csp["Proteção de frame (X-Frame-Options/frame-ancestors)"]["veredito"] == "OK")

# --- cookies ---
bom = zelador.analisar_cookie("sess=VALORSECRETO; Secure; HttpOnly; SameSite=Lax")
checa("cookie bom: nome certo", bom["nome"] == "sess")
checa("cookie bom: flags certas", bom["flags"] == {"Secure": True, "HttpOnly": True, "SameSite": "Lax"})
checa("cookie bom = OK", zelador.veredito_cookie(bom["flags"]) == "OK")
checa("valor do cookie NÃO vaza na análise", "VALORSECRETO" not in json.dumps(bom))
ruim = zelador.analisar_cookie("trk=abc; Path=/")
checa("cookie sem Secure/HttpOnly = atenção", zelador.veredito_cookie(ruim["flags"]) == "atenção")

# --- caminhos sensíveis + REGRA DO CORPO DESCARTADO ---
checa("200 em sensível = indício", zelador.veredito_caminho(200) == "indício")
checa("429 em sensível = não conferido", zelador.veredito_caminho(429) == "não conferido")
checa("404 em sensível = OK", zelador.veredito_caminho(404) == "OK")
checa("403 em sensível = OK", zelador.veredito_caminho(403) == "OK")

SEGREDO = "SENHA_DO_BANCO_QUE_NUNCA_PODE APARECER"


def transporte_falso(url, seguir_redirect=True):
    return {"status": 200, "headers": {}, "cookies": [], "local": None,
            "content_type": "text/plain", "tamanho_declarado": "42",
            "corpo": SEGREDO}  # corpo presente na fixture — deve ser ignorado


cam = zelador.conferir_caminho("https://alvo.example/.env", transporte_falso)
checa("fixture 200 em /.env vira indício", cam["veredito"] == "indício")
checa("corpo do /.env NÃO está no relatório",
      SEGREDO not in json.dumps(cam, ensure_ascii=False))

def transporte_quebrado(url, seguir_redirect=True):
    raise TimeoutError("simulado")


cam_err = zelador.conferir_caminho("https://alvo.example/.git/HEAD", transporte_quebrado)
checa("erro de rede vira 'não conferido' (sem inventar estado)",
      cam_err["veredito"] == "não conferido" and cam_err["status_http"] is None)

print()
if falhas:
    print(f"{len(falhas)} FALHA(S)")
    sys.exit(1)
print("TODOS OS TESTES PASSARAM")
