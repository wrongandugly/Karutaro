#!/usr/bin/env python3
"""
Zelador — robô de segurança de FACHADA PÚBLICA da AGAINDEX.

REGRA DE OURO (desenho aprovado pelo Fabricio, 2026-12-02):
só leitura do que qualquer navegador recebe ao visitar a página inicial.
PROIBIDO: tentar login, submeter formulário, fuzzing de parâmetros,
varredura de portas, crawlear além da página inicial + a lista fixa de
caminhos sensíveis, explorar qualquer coisa. Ritmo de visitante:
no máximo MAX_REQUISICOES requisições HTTP por alvo, user-agent de
navegador comum, uma única passada.

Nos caminhos sensíveis, o corpo da resposta é DESCARTADO SEM LER:
registra-se apenas {caminho, status_http, content-type, tamanho_declarado}.
Status 200 nesses caminhos vira veredito "indício de exposição" —
indício, nunca confirmação.

Uso:  python3 zelador.py            (roda os alvos do CONFIG e grava os relatórios)
"""
import json
import socket
import ssl
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))
PASTA = Path(__file__).resolve().parent

# ------------------------------------------------------------------ CONFIG
# v1: o alvo pedido pelo Fabricio hoje. Análises novas = acrescentar a URL
# raiz canônica aqui (ver README).
ALVOS = ["https://www.eupreciso.com.br/"]

# Lista FIXA e curta de caminhos sensíveis clássicos (só o estado, nunca o corpo).
CAMINHOS_SENSIVEIS = [
    "/.env",
    "/.git/HEAD",
    "/.git/config",
    "/backup.zip",
    "/wp-config.php.bak",
    "/.DS_Store",
]

MAX_REQUISICOES = 15  # teto duro por alvo, ritmo de visitante
USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
              "AppleWebKit/537.36 (KHTML, like Gecko) "
              "Chrome/120.0.0.0 Safari/537.36")
TIMEOUT = 15

_contador = {"n": 0}


# ------------------------------------------------------------------ TRANSPORTE
class _SemRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # não segue: devolve o 3xx como resposta


def _transporte_real(url, seguir_redirect=True):
    """Faz UMA requisição e devolve {status, headers, cookies, local}.
    O corpo NUNCA é lido — só cabeçalhos. Conta no teto de requisições."""
    _contador["n"] += 1
    if _contador["n"] > MAX_REQUISICOES:
        raise RuntimeError(f"teto de {MAX_REQUISICOES} requisições atingido")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT},
                                 method="GET")
    handlers = [urllib.request.HTTPSHandler(context=ssl.create_default_context())]
    if not seguir_redirect:
        handlers.append(_SemRedirect())
    opener = urllib.request.build_opener(*handlers)
    try:
        resp = opener.open(req, timeout=TIMEOUT)
        status, headers = resp.status, resp.headers
    except urllib.error.HTTPError as e:
        status, headers = e.code, e.headers
    # corpo descartado sem ler: só status + cabeçalhos interessam
    return {
        "status": status,
        "headers": {k: v for k, v in headers.items()},
        "cookies": headers.get_all("Set-Cookie") or [],
        "local": headers.get("Location"),
        "content_type": headers.get("Content-Type"),
        "tamanho_declarado": headers.get("Content-Length"),
    }


# ------------------------------------------------------------------ VEREDITOS (puros, testáveis)
def veredito_certificado(dias_restantes):
    if dias_restantes is None:
        return "problema"
    if dias_restantes < 0:
        return "problema"      # vencido
    if dias_restantes <= 30:
        return "atenção"       # perto de vencer
    return "OK"


def veredito_redirect_http(status, local):
    if status in (301, 302, 307, 308) and local and local.startswith("https://"):
        return "OK"
    return "atenção"


CABECALHOS_ESPERADOS = [
    "Content-Security-Policy",
    "Strict-Transport-Security",
    "X-Content-Type-Options",
    "Referrer-Policy",
]


def vereditos_cabecalhos(headers):
    """headers: dict com chaves em qualquer caixa. Devolve lista de conferências."""
    caixa_baixa = {k.lower(): v for k, v in headers.items()}
    saida = []
    for nome in CABECALHOS_ESPERADOS:
        valor = caixa_baixa.get(nome.lower())
        saida.append({"nome": nome, "presente": valor is not None,
                      "valor": valor,
                      "veredito": "OK" if valor is not None else "atenção"})
    # proteção de frame: X-Frame-Options OU frame-ancestors no CSP
    xfo = caixa_baixa.get("x-frame-options")
    csp = caixa_baixa.get("content-security-policy") or ""
    frame_ok = xfo is not None or "frame-ancestors" in csp
    saida.append({"nome": "Proteção de frame (X-Frame-Options/frame-ancestors)",
                  "presente": frame_ok,
                  "valor": xfo if xfo is not None else ("frame-ancestors no CSP" if frame_ok else None),
                  "veredito": "OK" if frame_ok else "atenção"})
    return saida


def analisar_cookie(set_cookie):
    """Extrai nome + bandeiras de um Set-Cookie. O VALOR nunca é devolvido."""
    partes = [p.strip() for p in set_cookie.split(";")]
    nome = partes[0].split("=", 1)[0] if partes else "?"
    flags = {"Secure": False, "HttpOnly": False, "SameSite": None}
    for p in partes[1:]:
        baixa = p.lower()
        if baixa == "secure":
            flags["Secure"] = True
        elif baixa == "httponly":
            flags["HttpOnly"] = True
        elif baixa.startswith("samesite="):
            flags["SameSite"] = p.split("=", 1)[1]
    return {"nome": nome, "flags": flags}


def veredito_cookie(flags):
    if not flags["Secure"] or not flags["HttpOnly"]:
        return "atenção"
    return "OK"


def veredito_caminho(status):
    """200 em caminho sensível = INDÍCIO (nunca confirmação).
    429 = o servidor nos limitou: NÃO conferido (não é prova de nada).
    Demais estados (404/403/3xx/5xx) = não exposto pela fachada."""
    if status == 200:
        return "indício"
    if status == 429:
        return "não conferido"
    return "OK"


# ------------------------------------------------------------------ CONFERÊNCIAS
def conferir_tls(host):
    ctx = ssl.create_default_context()
    try:
        ctx.set_alpn_protocols(["h2", "http/1.1"])
    except NotImplementedError:
        pass
    with socket.create_connection((host, 443), timeout=TIMEOUT) as sock:
        with ctx.wrap_socket(sock, server_hostname=host) as ssock:
            cert = ssock.getpeercert()
            versao = ssock.version()
    emissor = ""
    for parte in cert.get("issuer", ()):  # tuplas (chave, valor)
        d = dict(parte)
        emissor = d.get("organizationName") or d.get("commonName") or emissor
    expira = None
    dias = None
    if cert.get("notAfter"):
        # formato do ssl: 'Dec  2 12:00:00 2026 GMT'
        expira_dt = datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z")
        expira_dt = expira_dt.replace(tzinfo=timezone.utc)
        expira = expira_dt.astimezone(JST).strftime("%Y-%m-%d")
        dias = (expira_dt - datetime.now(timezone.utc)).days
    return {"valido": True, "emissor": emissor, "expira_em": expira,
            "dias_restantes": dias, "protocolo_negociado": versao,
            "veredito": veredito_certificado(dias)}


def conferir_caminho(url, transporte):
    caminho = urllib.parse.urlparse(url).path
    try:
        r = transporte(url, seguir_redirect=False)
    except Exception as e:
        # erro de rede/timeout: registra como não conferido — nunca inventa estado
        return {"caminho": caminho, "status_http": None,
                "content_type": None, "tamanho_declarado": None,
                "erro": type(e).__name__, "veredito": "não conferido"}
    # r pode trazer 'corpo' em testes — é IGNORADO por desenho: nunca copiado.
    return {"caminho": caminho,
            "status_http": r["status"],
            "content_type": r.get("content_type"),
            "tamanho_declarado": r.get("tamanho_declarado"),
            "veredito": veredito_caminho(r["status"])}


import urllib.parse  # noqa: E402  (depois das funções puras, de propósito)


def analisar(alvo, transporte=_transporte_real, agora=None):
    agora = agora or datetime.now(JST)
    _contador["n"] = 0
    host = urllib.parse.urlparse(alvo).hostname
    rel = {"site": alvo, "host": host,
           "data": agora.strftime("%Y-%m-%d %H:%M JST"),
           "requisicoes": 0, "conferencias": {}}

    # 1) TLS (aperto de mão normal — não é requisição HTTP)
    try:
        rel["conferencias"]["tls"] = conferir_tls(host)
    except ssl.SSLCertVerificationError as e:
        # a validação do certificado falhou de verdade = problema do site
        rel["conferencias"]["tls"] = {"valido": False,
                                      "erro": "certificado não validou",
                                      "veredito": "problema"}
    except Exception as e:
        # erro de rede do NOSSO lado não prova nada sobre o certificado
        rel["conferencias"]["tls"] = {"valido": None, "erro": type(e).__name__,
                                      "veredito": "não conferido"}

    # 2) http -> https
    try:
        r_http = transporte(f"http://{host}/", seguir_redirect=False)
        rel["conferencias"]["redirect_http"] = {
            "status_http": r_http["status"], "local": r_http.get("local"),
            "veredito": veredito_redirect_http(r_http["status"], r_http.get("local"))}
    except Exception as e:
        rel["conferencias"]["redirect_http"] = {
            "status_http": None, "erro": type(e).__name__,
            "veredito": "não conferido"}

    # 3) página inicial: cabeçalhos + cookies (corpo não é lido)
    try:
        r = transporte(alvo, seguir_redirect=True)
    except Exception as e:
        rel["conferencias"]["pagina_inicial"] = {
            "status_http": None, "erro": type(e).__name__,
            "observacao": "conexão falhou desta rede — nada conferido da página"}
        rel["conferencias"]["cabecalhos"] = [
            {**cab, "veredito": "não conferido"}
            for cab in vereditos_cabecalhos({})]
        rel["conferencias"]["cookies"] = []
        rel["conferencias"]["impressoes_digitais"] = {
            "server": None, "x_powered_by": None}
        caminhos = []
        for c in CAMINHOS_SENSIVEIS:
            caminhos.append(conferir_caminho(
                urllib.parse.urljoin(alvo, c), transporte))
        rel["conferencias"]["caminhos_sensiveis"] = caminhos
        rel["requisicoes"] = _contador["n"]
        return rel
    rel["conferencias"]["pagina_inicial"] = {"status_http": r["status"]}
    cabecalhos = vereditos_cabecalhos(r["headers"])
    cookies = []
    for sc in r["cookies"]:
        a = analisar_cookie(sc)
        a["veredito"] = veredito_cookie(a["flags"])
        cookies.append(a)
    if r["status"] != 200:
        # a resposta NÃO é a página (erro/proteção anti-robô): os cabeçalhos
        # observados são da camada de erro — não valem como os do site.
        rel["conferencias"]["pagina_inicial"]["observacao"] = (
            f"status {r['status']}: cabeçalhos e cookies NÃO conferidos "
            "como os do site (resposta da camada de erro/proteção)")
        for cab in cabecalhos:
            cab["veredito"] = "não conferido"
        for a in cookies:
            a["veredito"] = "não conferido"
    rel["conferencias"]["cabecalhos"] = cabecalhos
    rel["conferencias"]["cookies"] = cookies

    # 4) impressões digitais visíveis nos cabeçalhos
    caixa = {k.lower(): v for k, v in r["headers"].items()}
    rel["conferencias"]["impressoes_digitais"] = {
        "server": caixa.get("server"), "x_powered_by": caixa.get("x-powered-by")}

    # 5) caminhos sensíveis — só o estado, com pausa de educação entre pedidos
    caminhos = []
    for c in CAMINHOS_SENSIVEIS:
        caminhos.append(conferir_caminho(urllib.parse.urljoin(alvo, c), transporte))
        if transporte is _transporte_real:
            time.sleep(0.7)
    rel["conferencias"]["caminhos_sensiveis"] = caminhos

    rel["requisicoes"] = _contador["n"]
    return rel


# ------------------------------------------------------------------ SAÍDAS
def renderizar_md(rel):
    c = rel["conferencias"]
    tls = c["tls"]
    linhas = [f"# Segurança de fachada — {rel['site']}",
              f"\nCorrida: {rel['data']} · requisições: {rel['requisicoes']} "
              f"(teto {MAX_REQUISICOES}) · só leitura pública, uma passada.\n",
              "| Conferência | Veredito | Valor observado |",
              "|---|---|---|"]
    if tls.get("valido") and tls.get("expira_em"):
        linhas.append(f"| HTTPS/TLS | {tls['veredito']} | emissor "
                      f"{tls.get('emissor')}, expira {tls.get('expira_em')} "
                      f"({tls.get('dias_restantes')} dias), {tls.get('protocolo_negociado')} |")
    elif tls.get("valido"):
        linhas.append(f"| HTTPS/TLS | {tls['veredito']} | cadeia verificada; "
                      f"{tls.get('observacao', 'detalhes não lidos')} |")
    else:
        linhas.append(f"| HTTPS/TLS | {tls['veredito']} | erro: {tls.get('erro')} |")
    red = c["redirect_http"]
    linhas.append(f"| Redirecionamento http→https | {red['veredito']} | "
                  f"status {red['status_http']} → {red.get('local')} |")
    pag = c["pagina_inicial"]
    linhas.append(f"| Página inicial | status {pag['status_http']} | "
                  f"{pag.get('observacao', 'página respondeu 200')} |")
    for cab in c["cabecalhos"]:
        linhas.append(f"| Cabeçalho {cab['nome']} | {cab['veredito']} | "
                      f"{cab['valor'] if cab['presente'] else 'AUSENTE'} |")
    if c["cookies"]:
        for ck in c["cookies"]:
            f = ck["flags"]
            linhas.append(f"| Cookie {ck['nome']} | {ck['veredito']} | "
                          f"Secure={f['Secure']}, HttpOnly={f['HttpOnly']}, "
                          f"SameSite={f['SameSite']} |")
    elif c["pagina_inicial"].get("status_http") != 200:
        linhas.append("| Cookies | não conferido | a resposta não foi a página "
                      "(ver observação da página inicial) |")
    else:
        linhas.append("| Cookies | OK | página inicial não definiu cookies |")
    imp = c["impressoes_digitais"]
    linhas.append(f"| Impressões digitais | informativo | server={imp.get('server')}, "
                  f"x-powered-by={imp.get('x_powered_by')} |")
    for cam in c["caminhos_sensiveis"]:
        linhas.append(f"| Caminho {cam['caminho']} | {cam['veredito']} | "
                      f"status {cam['status_http']}, tipo {cam['content_type']}, "
                      f"tamanho declarado {cam['tamanho_declarado']} (corpo descartado sem ler) |")
    linhas += ["\n## O que NÃO foi conferido",
               "Tudo além da fachada pública: login, formulários, parâmetros, "
               "portas, páginas internas, código-fonte, banco de dados. "
               "Veredito 'indício' em caminho sensível NÃO é confirmação de "
               "exposição — é sinal pra conferência manual de quem é dono do site.\n"]
    return "\n".join(linhas)


def main():
    hoje = datetime.now(JST)
    for alvo in ALVOS:
        rel = analisar(alvo, agora=hoje)
        nome = (f"relatorio-{rel['host']}-{hoje.strftime('%Y-%m-%d')}.json")
        (PASTA / nome).write_text(
            json.dumps(rel, ensure_ascii=False, indent=2), encoding="utf-8")
        (PASTA / "SEGURANCA.md").write_text(renderizar_md(rel), encoding="utf-8")
        print(f"{alvo}: {rel['requisicoes']} requisições -> {nome}, SEGURANCA.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
