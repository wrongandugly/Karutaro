#!/usr/bin/env python3
"""ROBÔ DE VISÃO v1 — o olho que lê FOTO de página oficial.

Linha de produção:
  1. COLHEDOR: para estações já lidas a fundo cuja ficha traz o
     critério pet em NÃO DIZ (a fila do diretório), baixa a
     página oficial registrada na ficha (`source`) e colhe as
     fotos dela.
  2. DEDUPE por impressão digital: hash de conteúdo (sha256) +
     hash perceptual (dHash 64 bits sobre os pixels, via Pillow;
     sem Pillow, cai pra sha256 + dimensões do cabeçalho —
     reserva declarada). Foto igual ou quase igual (distância
     de Hamming <= LIMITE_HAMMING) é descartada ANTES de gastar
     olho, e o descarte é contado.
  3. CLASSIFICADOR: cada foto única vai ao olho da rotação
     gratuita da frota (visao.olho — mesmos provedores e
     segredos dos leitores) com a LISTA FECHADA de rótulos.
     Resposta fora do formato = ilegível, contada, nunca
     interpretada.
  4. PROCEDÊNCIA: cada evidência grava estação, rótulo, URL da
     foto, URL da página, data, olho usado, clareza e a
     descrição curta do olho. Sem url_foto ou sem data = erro,
     não grava.

REGRA DE LINGUAGEM (inquebrável neste robô — a lição
"menção ≠ prova" aplicada a imagem): a saída diz "a foto
MOSTRA X", nunca "a estação TEM X". Foto pode ser antiga, de
lugar vizinho ou ilustrativa. Este robô NÃO altera ficha, NÃO
alimenta o montador, NÃO muda veredito nenhum: produz
`visao/evidencias.json` (a fila de evidências) e
`visao/relatorio.json` (as contagens). Evidência virar veredito
é o passo de ativação futuro, com QA do Jarbas — fora desta v1.

FILA (declaração): estações dos arquivos `diretorio/wave-*.json`
(ordem alfabética do arquivo, ordem da estação dentro dele)
com `pet.verdict == "nao_diz"` e `source` presente. A varredura
é INCREMENTAL: estação já processada (registrada em
evidencias.json) é pulada, e a corrida pega as próximas
MAX_ESTACOES da fila — a agenda semanal anda pela fila sem
re-gastar olho no que já foi visto.

ORÇAMENTO (configuração declarada — mudar é editar aqui):
  - TETO_OLHO_POR_ESTACAO chamadas de olho por estação;
  - TETO_OLHO_GLOBAL por corrida; estourou = para e registra
    o motivo no relatório;
  - MAX_FOTOS_COLHIDAS fotos baixadas por estação (o dedupe
    corta antes do olho);
  - TEMPO_MAX_ESTACAO_SEG de relógio por estação e
    TEMPO_MAX_CORRIDA_SEG por corrida (servidor que pinga
    foto não trava a fila; a corrida para COM relatório e o
    resto da fila fica pra próxima — provado necessário na
    1ª fornada, 2026-12-02, com estações de 40+ minutos);
  - pausa de educação entre buscas (PAUSA_SEG).

Determinístico fora a chamada de olho; fetch comum (urllib /
mapa_sites da frota). Rodar: python3 -m visao.visao (da raiz
do repo). Roda no workflow visao.yml.
"""

import hashlib
import json
import re
import struct
import time
import urllib.parse
import urllib.request
import zlib
from datetime import datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))

# ---------- configuração declarada ----------

ROTULOS = ["dog_run", "estacionamento", "banheiro",
           "area_piquenique", "loja", "restaurante",
           "nenhum_desses"]
ROTULO_ALVO = "dog_run"          # o critério da fila (pet)
CLAREZAS = ("clara", "ambigua")

MAX_ESTACOES = 30                # estações novas por corrida
TETO_OLHO_POR_ESTACAO = 6        # chamadas de olho por estação
TETO_OLHO_GLOBAL = 180           # chamadas de olho por corrida
MAX_FOTOS_COLHIDAS = 16          # downloads por estação
TEMPO_MAX_ESTACAO_SEG = 240      # relógio por estação (servidor
                                 # que pinga foto não trava a fila)
TEMPO_MAX_CORRIDA_SEG = 1500     # relógio da corrida: para com
                                 # relatório gravável, nunca no
                                 # meio sem gravar nada
LIMITE_HAMMING = 5               # dHash: <= isto = quase igual
PAUSA_SEG = 1.0                  # educação entre buscas
CAP_FOTO_BYTES = 2_500_000
PRAZO_DOWNLOAD_SEG = 45          # prazo de parede por download:
                                 # o timeout de socket não pega
                                 # servidor que PINGA bytes (fica
                                 # sempre abaixo dos 30s por
                                 # leitura e segura a foto por
                                 # minutos — provado na 1ª fornada)

# Nome de arquivo com cara de enfeite nunca vira foto candidata
# (a "dieta da visão" da frota, hunter.py 2026-11-29).
ENFEITE = ("logo", "hnv", "hnav", "gnav", "nav_", "_nav", "-nav",
           "btn", "button", "placeholder", "spacer", "icon",
           "loading", "loding", "banner", "header", "footer",
           "facebook", "instagram", "twitter", "share", "sns_",
           "_sns", "qr", "barcode", "map_pin", "pin_")

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
      "AppleWebKit/537.36 Chrome/124.0 Safari/537.36")

PROMPT = (
    "Você é o olho classificador de um robô de checagem de "
    "fatos. A foto abaixo veio da página oficial de uma estação "
    "rodoviária japonesa (michi-no-eki). Classifique O QUE A "
    "FOTO MOSTRA, usando SOMENTE estes rótulos:\n"
    "- dog_run: área cercada para cães correrem (ドッグラン)\n"
    "- estacionamento: estacionamento de veículos\n"
    "- banheiro: banheiro/toilete (placas ou instalações)\n"
    "- area_piquenique: área de piquenique, mesas ao ar livre, "
    "gramado de lazer\n"
    "- loja: loja, venda de produtos,直売所\n"
    "- restaurante: restaurante, café, área de alimentação\n"
    "- nenhum_desses: a foto não mostra nenhum dos acima\n"
    "Regras: liste cada rótulo que a foto mostra de verdade; "
    "clareza \"clara\" só quando a instalação é inconfundível "
    "na foto, senão \"ambigua\"; se nenhum rótulo se aplica, "
    "devolva só nenhum_desses. NÃO afirme nada sobre a estação "
    "— descreva só a foto.\n"
    "Responda SOMENTE com JSON neste formato exato:\n"
    "{\"rotulos\": [{\"rotulo\": \"<rotulo>\", \"onde\": "
    "\"<onde na foto>\", \"clareza\": \"clara|ambigua\"}], "
    "\"descricao\": \"<descrição curta da foto, até 140 "
    "caracteres>\"}")


# ---------- fila de estações ----------

def carregar_fila(raiz):
    """A fila declarada: wave-*.json em ordem alfabética,
    estações na ordem do arquivo, pet.verdict == 'nao_diz'
    e source presente. Devolve [{id, nome, municipio, wave,
    url_pagina}]."""
    raiz = Path(raiz)
    fila = []
    for arq in sorted((raiz / "diretorio").glob("wave-*.json")):
        wave = arq.stem.replace("wave-", "")
        try:
            d = json.loads(arq.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for st in d.get("stations", []):
            pet = st.get("pet")
            if not isinstance(pet, dict):
                continue
            if pet.get("verdict") != "nao_diz":
                continue
            if not st.get("source") or not st.get("name"):
                continue
            fila.append({
                "id": f"{wave}:{st['name']}",
                "nome": st["name"],
                "municipio": st.get("muni"),
                "wave": wave,
                "url_pagina": st["source"]})
    return fila


# ---------- impressão digital ----------

def hash_conteudo(b):
    return hashlib.sha256(b).hexdigest()


def dimensoes(b):
    """(largura, altura) do cabeçalho — PNG, JPEG, GIF ou WebP
    — sem decodificar pixels. None se não reconhecer."""
    try:
        if b[:8] == b"\x89PNG\r\n\x1a\n":
            w, h = struct.unpack(">II", b[16:24])
            return w, h
        if b[:2] == b"\xff\xd8":  # JPEG: varre os marcadores SOF
            i = 2
            while i + 9 < len(b):
                if b[i] != 0xFF:
                    i += 1
                    continue
                marca = b[i + 1]
                if marca in (0xC0, 0xC1, 0xC2):
                    h, w = struct.unpack(">HH", b[i + 5:i + 9])
                    return w, h
                if marca in (0xD8, 0xD9) or 0xD0 <= marca <= 0xD7:
                    i += 2
                    continue
                tam = struct.unpack(">H", b[i + 2:i + 4])[0]
                i += 2 + tam
            return None
        if b[:6] in (b"GIF87a", b"GIF89a"):
            w, h = struct.unpack("<HH", b[6:10])
            return w, h
        if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
            if b[12:16] == b"VP8 ":
                w = struct.unpack("<H", b[26:28])[0] & 0x3FFF
                h = struct.unpack("<H", b[28:30])[0] & 0x3FFF
                return w, h
            if b[12:16] == b"VP8L":
                bits = struct.unpack("<I", b[21:25])[0]
                return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
            if b[12:16] == b"VP8X":
                w = int.from_bytes(b[24:27], "little") + 1
                h = int.from_bytes(b[27:30], "little") + 1
                return w, h
    except (struct.error, IndexError):
        return None
    return None


def hash_perceptual(b):
    """dHash 64 bits sobre os pixels (Pillow). None sem Pillow
    ou sem decodificação — o chamador usa a reserva declarada
    (sha256 + dimensões)."""
    try:
        from PIL import Image
        import io
        img = Image.open(io.BytesIO(b)).convert("L").resize(
            (9, 8), Image.LANCZOS)
        px = list(img.getdata())
        bits = 0
        for linha in range(8):
            for col in range(8):
                bits = (bits << 1) | (
                    1 if px[linha * 9 + col] > px[linha * 9 + col + 1]
                    else 0)
        return bits
    except Exception:
        return None


def hamming(a, b):
    return bin(a ^ b).count("1")


def dedupe(fotos):
    """fotos: [{bytes, url_foto, ...}]. Devolve (unicas,
    descartadas) — duplicata exata (sha256) ou quase igual
    (dHash com Hamming <= LIMITE) sai ANTES do olho, contada
    com o motivo."""
    unicas, descartadas = [], []
    vistos_sha = set()
    vistos_hash = []
    for f in fotos:
        sha = hash_conteudo(f["bytes"])
        if sha in vistos_sha:
            descartadas.append({**f, "motivo_descarte":
                                "duplicata_exata"})
            continue
        ph = hash_perceptual(f["bytes"])
        quase = False
        if ph is not None:
            for outro in vistos_hash:
                if hamming(ph, outro) <= LIMITE_HAMMING:
                    quase = True
                    break
        if quase:
            descartadas.append({**f, "motivo_descarte":
                                "quase_duplicata"})
            continue
        vistos_sha.add(sha)
        if ph is not None:
            vistos_hash.append(ph)
        unicas.append({**f, "sha256": sha, "dhash": ph})
    return unicas, descartadas


# ---------- colhedor de fotos ----------

def extrair_fotos(html, base_url):
    """URLs de foto candidatas da página: <img src> + og:image,
    sem enfeite, sem svg/gif/ico/data:, únicas, na ordem da
    página."""
    urls = []
    vista = set()

    def entra(u):
        u = urllib.parse.urljoin(base_url, u)
        if u in vista:
            return
        vista.add(u)
        nome = u.rsplit("/", 1)[-1].lower().split("?")[0]
        if any(j in nome for j in ENFEITE):
            return
        urls.append(u)

    m = re.search(r"property=[\"']og:image[\"'][^>]*"
                  r"content=[\"']([^\"']+)", html or "", re.I)
    if m:
        entra(m.group(1))
    for tag in re.finditer(r"<img[^>]+>", html or "", re.I):
        sm = re.search(r"src=[\"']([^\"']+)[\"']", tag.group(0),
                       re.I)
        if not sm:
            continue
        src = sm.group(1)
        if src.startswith("data:") or src.lower().split("?")[0] \
                .endswith((".svg", ".gif", ".ico")):
            continue
        entra(src)
    return urls


def _ler_com_prazo(resp, cap, prazo_seg, relogio):
    """Lê o corpo em blocos com prazo de PAREDE. Devolve
    (bytes, None) ou (None, motivo). É o que impede o servidor
    que pinga bytes de segurar o download além do prazo."""
    t0 = relogio()
    partes, total = [], 0
    while total <= cap:
        if relogio() - t0 > prazo_seg:
            return None, "tempo_esgotado_download"
        bloco = resp.read(min(65536, cap + 1 - total))
        if not bloco:
            break
        partes.append(bloco)
        total += len(bloco)
    dados = b"".join(partes)
    if len(dados) > cap:
        return None, "acima_do_teto_bytes"
    return dados, None


def baixar_foto(url, cap=CAP_FOTO_BYTES, prazo_seg=PRAZO_DOWNLOAD_SEG,
                relogio=time.monotonic):
    """(bytes, mime) ou (None, motivo) — só image/*, com teto
    de bytes e prazo de parede por download."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        mime = r.headers.get_content_type()
        if not mime.startswith("image/"):
            return None, f"nao_imagem: {mime}"
        dados, motivo = _ler_com_prazo(r, cap, prazo_seg, relogio)
    if dados is None:
        return None, motivo
    return dados, mime


# ---------- parser da resposta do olho ----------

def parse_resposta_olho(texto):
    """Valida a resposta do olho contra o formato declarado.
    Devolve {rotulos: [{rotulo, onde, clareza}], descricao}.
    Qualquer desvio = ValueError (ilegível — contado, nunca
    interpretado)."""
    if not texto or not isinstance(texto, str):
        raise ValueError("resposta vazia")
    t = texto.strip()
    if t.startswith("```"):
        t = re.sub(r"^```[a-z]*\s*|\s*```$", "", t).strip()
    try:
        d = json.loads(t)
    except ValueError:
        raise ValueError("nao_e_json")
    if not isinstance(d, dict) or not isinstance(
            d.get("rotulos"), list) or not d["rotulos"]:
        raise ValueError("sem_rotulos")
    vistos = set()
    rotulos = []
    for r in d["rotulos"]:
        if not isinstance(r, dict):
            raise ValueError("rotulo_malformado")
        nome = r.get("rotulo")
        if nome not in ROTULOS:
            raise ValueError(f"rotulo_fora_da_lista: {nome}")
        if nome in vistos:
            raise ValueError(f"rotulo_repetido: {nome}")
        vistos.add(nome)
        if nome == "nenhum_desses":
            clareza = "clara"
            onde = ""
        else:
            clareza = r.get("clareza")
            if clareza not in CLAREZAS:
                raise ValueError(f"clareza_invalida: {clareza}")
            onde = r.get("onde")
            if not isinstance(onde, str):
                raise ValueError("sem_onde")
        rotulos.append({"rotulo": nome, "onde": onde,
                        "clareza": clareza})
    if "nenhum_desses" in vistos and len(rotulos) > 1:
        raise ValueError("nenhum_desses_acompanhado")
    desc = d.get("descricao")
    if not isinstance(desc, str):
        raise ValueError("sem_descricao")
    return {"rotulos": rotulos, "descricao": desc[:200]}


# ---------- procedência ----------

def montar_evidencia(estacao, rotulo, onde, clareza, descricao,
                     url_foto, olho_usado, data):
    """Monta o registro de evidência com procedência COMPLETA.
    Sem url_foto ou sem data = erro — nunca grava pela metade.
    A linguagem é a da regra: a foto MOSTRA, não sentencia."""
    if not url_foto:
        raise ValueError("evidencia sem url_foto")
    if not data:
        raise ValueError("evidencia sem data")
    return {
        "estacao_id": estacao["id"],
        "estacao": estacao["nome"],
        "municipio": estacao.get("municipio"),
        "wave": estacao.get("wave"),
        "criterio_relacionado": "pet (dog run)",
        "rotulo": rotulo,
        "afirmacao": f"a foto mostra {rotulo}",
        "onde_na_foto": onde,
        "clareza": clareza,
        "descricao_olho": descricao,
        "url_foto": url_foto,
        "url_pagina": estacao["url_pagina"],
        "data": data,
        "olho_usado": olho_usado,
    }


# ---------- orçamento ----------

class Orcamento:
    """Tetos declarados: por estação e global. estourou =
    para e registra o motivo; nunca estoura em silêncio."""

    def __init__(self, por_estacao=TETO_OLHO_POR_ESTACAO,
                 global_=TETO_OLHO_GLOBAL):
        self.por_estacao = por_estacao
        self.global_ = global_
        self.gasto_global = 0
        self.gasto_estacao = 0
        self.motivo_parada = None

    def nova_estacao(self):
        self.gasto_estacao = 0

    def pode(self):
        if self.gasto_global >= self.global_:
            self.motivo_parada = "teto_global_de_olho"
            return False
        if self.gasto_estacao >= self.por_estacao:
            self.motivo_parada = "teto_de_olho_por_estacao"
            return False
        return True

    def gasta(self):
        self.gasto_global += 1
        self.gasto_estacao += 1


# ---------- varredura ----------

def varrer(raiz, buscar_html=None, baixar=None, olhar=None,
           ja_processadas=(), max_estacoes=MAX_ESTACOES,
           orcamento=None, dormir=time.sleep, pausa=PAUSA_SEG,
           hoje=None, relogio=time.monotonic):
    """Uma corrida da varredura (injetável — testes sem rede).
    Devolve (relatorio_da_corrida, novas_evidencias,
    novas_processadas)."""
    raiz = Path(raiz)
    hoje = hoje or datetime.now(JST).date().isoformat()
    if buscar_html is None:
        def buscar_html(url):  # preguiçoso: a frota só ao rodar
            import mapa_sites
            return mapa_sites.buscar_html(url)
    if baixar is None:
        baixar = baixar_foto
    if olhar is None:
        from visao.olho import olhar as _olhar
        # foto de página pública: declara pro rodízio (Z.AI só
        # entra assim); olho injetado em teste segue 3 args.
        olhar = lambda b, m, pr: _olhar(b, m, pr, dado_publico=True)
    orcamento = orcamento or Orcamento()

    fila = carregar_fila(raiz)
    feitas = set(ja_processadas)
    alvo = [e for e in fila if e["id"] not in feitas]
    recorte = alvo[:max_estacoes]

    rel = {
        "fila_total_nao_diz": len(fila),
        "ja_processadas_antes": len(feitas & {e["id"] for e in fila}),
        "estacoes_tentadas": 0,
        "estacoes_com_fotos": 0,
        "fotos_colhidas": 0,
        "fotos_duplicadas_descartadas": 0,
        "descartes_por_motivo": {},
        "chamadas_olho": 0,
        "ilegiveis": 0,
        "fotos_nenhum_desses": 0,
        "por_rotulo": {r: {"claras": 0, "ambiguas": 0}
                       for r in ROTULOS if r != "nenhum_desses"},
        "erros": {},
        "erros_olho_amostra": [],
        "motivo_parada": None,
    }
    evidencias, processadas = [], []
    t_corrida = relogio()

    for est in recorte:
        if relogio() - t_corrida > TEMPO_MAX_CORRIDA_SEG:
            # Para COM relatório: as estações que faltam ficam
            # pra próxima corrida (a fila é incremental).
            rel["motivo_parada"] = "tempo_maximo_da_corrida"
            break
        if orcamento.gasto_global >= orcamento.global_:
            rel["motivo_parada"] = "teto_global_de_olho"
            break
        orcamento.nova_estacao()
        rel["estacoes_tentadas"] += 1
        t_estacao = relogio()
        desfecho = {"estacao_id": est["id"], "data": hoje}
        try:
            if pausa:
                dormir(pausa)
            html = buscar_html(est["url_pagina"])
        except Exception as e:
            desfecho["resultado"] = f"erro_pagina: {type(e).__name__}"
            rel["erros"][est["id"]] = desfecho["resultado"]
            processadas.append(desfecho)
            continue
        candidatas = extrair_fotos(html, est["url_pagina"])[
            :MAX_FOTOS_COLHIDAS]
        baixadas = []
        for url_foto in candidatas:
            if relogio() - t_estacao > TEMPO_MAX_ESTACAO_SEG:
                desfecho["resultado"] = "tempo_esgotado_na_estacao"
                break
            try:
                if pausa:
                    dormir(pausa)
                dados, mime_ou_motivo = baixar(url_foto)
            except Exception as e:
                dados, mime_ou_motivo = None, type(e).__name__
            if dados is None:
                continue
            baixadas.append({"bytes": dados, "mime": mime_ou_motivo,
                             "url_foto": url_foto})
        rel["fotos_colhidas"] += len(baixadas)
        unicas, descartadas = dedupe(baixadas)
        rel["fotos_duplicadas_descartadas"] += len(descartadas)
        for d in descartadas:
            m = d["motivo_descarte"]
            rel["descartes_por_motivo"][m] = \
                rel["descartes_por_motivo"].get(m, 0) + 1
        if unicas:
            rel["estacoes_com_fotos"] += 1
        desfecho["fotos_unicas"] = len(unicas)
        for foto in unicas:
            if relogio() - t_estacao > TEMPO_MAX_ESTACAO_SEG:
                desfecho["resultado"] = "tempo_esgotado_na_estacao"
                break
            if not orcamento.pode():
                if orcamento.motivo_parada == "teto_global_de_olho":
                    rel["motivo_parada"] = "teto_global_de_olho"
                break
            orcamento.gasta()
            rel["chamadas_olho"] += 1
            try:
                texto, provedor, modelo = olhar(
                    foto["bytes"], foto["mime"], PROMPT)
            except Exception as e:
                # Falha do OLHO (não da resposta): conta como
                # ilegível e guarda a amostra do erro — uma
                # corrida cega tem que ser diagnosticável pelo
                # relatório, não pelo log.
                rel["ilegiveis"] += 1
                amostra = f"falha_olho: {type(e).__name__}: " \
                          f"{str(e)[:140]}"
                if amostra not in rel["erros_olho_amostra"] \
                        and len(rel["erros_olho_amostra"]) < 5:
                    rel["erros_olho_amostra"].append(amostra)
                continue
            try:
                parsed = parse_resposta_olho(texto)
            except Exception as e:
                rel["ilegiveis"] += 1
                amostra = f"resposta_ilegivel: {e}"
                if amostra not in rel["erros_olho_amostra"] \
                        and len(rel["erros_olho_amostra"]) < 5:
                    rel["erros_olho_amostra"].append(amostra)
                continue
            olho_usado = f"{provedor}/{modelo}"
            nomes = [r["rotulo"] for r in parsed["rotulos"]]
            if nomes == ["nenhum_desses"]:
                rel["fotos_nenhum_desses"] += 1
                continue
            for r in parsed["rotulos"]:
                rel["por_rotulo"][r["rotulo"]][
                    "claras" if r["clareza"] == "clara"
                    else "ambiguas"] += 1
                evidencias.append(montar_evidencia(
                    est, r["rotulo"], r["onde"], r["clareza"],
                    parsed["descricao"], foto["url_foto"],
                    olho_usado, hoje))
        processadas.append(desfecho)

    rel["evidencias_novas"] = len(evidencias)
    return rel, evidencias, processadas


# ---------- montagem / main ----------

def carregar_estado(base):
    """Estado acumulado (evidencias.json) — ou o esqueleto."""
    arq = Path(base) / "evidencias.json"
    if arq.exists():
        try:
            return json.loads(arq.read_text(encoding="utf-8"))
        except ValueError:
            pass
    return {"robo": "visao", "versao": 1, "processadas": [],
            "evidencias": []}


def main():
    base = Path(__file__).resolve().parent
    raiz = base.parent
    estado = carregar_estado(base)
    ja = [p["estacao_id"] for p in estado["processadas"]]
    rel, evidencias, processadas = varrer(raiz, ja_processadas=ja)
    agora = datetime.now(JST).isoformat(timespec="seconds")
    estado["atualizado_em"] = agora
    estado["processadas"].extend(processadas)
    estado["evidencias"].extend(evidencias)
    estado["regra"] = (
        "A foto MOSTRA, não sentencia: evidência de foto nunca "
        "é veredito de critério. Virar veredito exige o passo "
        "de ativação com QA do Jarbas — fora desta v1.")
    (base / "evidencias.json").write_text(
        json.dumps(estado, ensure_ascii=False, indent=1),
        encoding="utf-8")
    relatorio = {
        "robo": "visao",
        "gerado_em": agora,
        "recorte": f"fila pet NAO DIZ do diretório (wave-*.json "
                   f"em ordem alfabética, estação na ordem do "
                   f"arquivo); corrida incremental: as primeiras "
                   f"{MAX_ESTACOES} ainda não processadas",
        "config": {
            "rotulos": ROTULOS,
            "max_estacoes": MAX_ESTACOES,
            "teto_olho_por_estacao": TETO_OLHO_POR_ESTACAO,
            "teto_olho_global": TETO_OLHO_GLOBAL,
            "max_fotos_colhidas": MAX_FOTOS_COLHIDAS,
            "tempo_max_estacao_seg": TEMPO_MAX_ESTACAO_SEG,
            "tempo_max_corrida_seg": TEMPO_MAX_CORRIDA_SEG,
            "limite_hamming_dhash": LIMITE_HAMMING},
        "corrida": rel,
        "acumulado": {
            "estacoes_processadas": len(estado["processadas"]),
            "evidencias_registradas": len(estado["evidencias"])},
        "regra": estado["regra"],
        "ativacao": "Nada aqui altera ficha nem alimenta o "
                    "montador. Evidência virar veredito é o "
                    "passo de ativação, com QA do Jarbas.",
    }
    (base / "relatorio.json").write_text(
        json.dumps(relatorio, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(f"VISAO OK: fila NAO DIZ {rel['fila_total_nao_diz']} · "
          f"tentadas {rel['estacoes_tentadas']} · fotos "
          f"colhidas {rel['fotos_colhidas']} · duplicadas "
          f"descartadas {rel['fotos_duplicadas_descartadas']} · "
          f"chamadas de olho {rel['chamadas_olho']} · ilegíveis "
          f"{rel['ilegiveis']} · evidências novas "
          f"{rel['evidencias_novas']} · parada: "
          f"{rel['motivo_parada'] or 'recorte completo'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
