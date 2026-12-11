#!/usr/bin/env python3
"""JVGT — ficha de identidade (metadados) de cada foto.

Cada foto da prova vira item de inventário: identidade (id + hash),
origem, conteúdo e vida útil. A ficha completa mora no cofre
privado, junto da foto. O repo público só recebe o resumo seguro
(contagens por categoria/status) — verdade da cena, gabarito e
localização nunca saem do cofre.

Quem preenche o quê:
- carteiro, ao arquivar: id, hash, data, categoria do envio;
- juiz, ao aplicar: aplicações e modelos que viram a foto;
- fundador: só a verdade da cena na página de envio (sem gesto novo)
  e a aprovação do gabarito (gabarito_aprovado_em, nasce pendente).
"""
import hashlib, re
from datetime import datetime, timezone, timedelta

JST = timezone(timedelta(hours=9))
DIMENSOES = ["ocr", "contagem", "identificacao", "compreensao",
             "confiabilidade"]
# Campos que NUNCA podem ir pro índice público.
SENSIVEIS = {"verdade", "nao_da", "gabarito", "aceita", "hash_sha256",
             "localizacao", "gps", "endereco"}


def agora():
    return datetime.now(JST).isoformat(timespec="seconds")


def hash_foto(dados):
    return hashlib.sha256(dados).hexdigest()


def foto_id(leva, arquivo):
    """Id estável e legível: leva + nome do arquivo sem extensão."""
    base = re.sub(r"\.[^.]+$", "", arquivo or "")
    base = re.sub(r"[^a-zA-Z0-9_-]+", "-", base).strip("-").lower()
    return f"{leva}/{base}" if leva else base


def criar_ficha(dados, *, arquivo, categoria=None, leva=None, versao=None,
                registrado_em=None, tema=None, perguntas=None):
    """Ficha nova a partir dos bytes da foto. Perguntas: lista de
    dicts da prova (id/tipo/dimensao) — gabarito NÃO entra aqui."""
    perguntas = perguntas or []
    dimensoes = sorted({p["dimensao"] for p in perguntas
                        if p.get("dimensao") in DIMENSOES})
    armadilhas = [p["id"] for p in perguntas if p.get("tipo") == "armadilha"]
    return {
        "foto_id": foto_id(leva, arquivo),
        "arquivo": arquivo,
        "hash_sha256": hash_foto(dados),
        "bytes": len(dados),
        "leva": leva,
        "versao": versao,
        "registrado_em": registrado_em or agora(),
        "tipo_lugar": categoria,
        "tema": tema,
        "categoria": categoria,
        "verdade_registrada_por": "fundador",
        "gabarito_aprovado_em": None,  # pendente até ele aprovar
        "dimensoes": dimensoes,
        "armadilha": {"tem": bool(armadilhas), "perguntas": armadilhas},
        "rosto_borrado": "desconhecido",
        "placa_conferida": "pendente",
        "perguntas": [{"id": p["id"], "tipo": p.get("tipo"),
                       "dimensao": p.get("dimensao"), "status": "ativa"}
                      for p in perguntas],
        "aplicacoes": 0,
        "modelos_que_viram": [],
        "aposentar_em": None,
        "criterio_aposentadoria":
            "aposentar quando a leva girar ou a foto ficar queimada "
            "(muito vista / vazada); decisão registrada aqui",
    }


def duplicada(ficha, fichas):
    """True se outra ficha já tem o mesmo hash (mesma foto)."""
    return any(f["hash_sha256"] == ficha["hash_sha256"]
               and f["foto_id"] != ficha["foto_id"] for f in fichas)


def registrar_aplicacao(ficha, modelo, condicao, data=None):
    """Juiz chamou e o modelo VIU a foto (ausência não conta)."""
    ficha["aplicacoes"] = int(ficha.get("aplicacoes") or 0) + 1
    ficha.setdefault("modelos_que_viram", []).append(
        {"modelo": modelo, "condicao": condicao, "em": data or agora()})
    return ficha


def marcar_status(ficha, pergunta_id, status):
    assert status in ("ativa", "aposentada", "queimada")
    for p in ficha.get("perguntas", []):
        if p["id"] == pergunta_id:
            p["status"] = status
    return ficha


def queimar_ficha(ficha, motivo=None, em=None):
    """Leva queimada (vazou/muito vista): toda pergunta vira
    'queimada' e a foto ganha data de aposentadoria. Nao apaga
    historico (aplicacoes/modelos ficam)."""
    for p in ficha.get("perguntas", []):
        p["status"] = "queimada"
    ficha["aposentar_em"] = em or agora()
    if motivo:
        ficha["motivo_queima"] = motivo
    return ficha


def resumo_publico(fichas, leva_atual=None):
    """Índice público seguro: só contagens e metadado não sensível."""
    por_categoria, por_tema, por_status = {}, {}, {}
    perguntas = 0
    for f in fichas:
        cat = f.get("categoria") or "sem-categoria"
        por_categoria[cat] = por_categoria.get(cat, 0) + 1
        if f.get("tema"):
            por_tema[f["tema"]] = por_tema.get(f["tema"], 0) + 1
        for p in f.get("perguntas", []):
            perguntas += 1
            por_status[p["status"]] = por_status.get(p["status"], 0) + 1
    resumo = {
        "atualizado_em": agora(),
        "leva_atual": leva_atual,
        "fotos": len(fichas),
        "perguntas": perguntas,
        "por_categoria": por_categoria,
        "por_tema": por_tema,
        "perguntas_por_status": por_status,
        "aplicacoes_total": sum(int(f.get("aplicacoes") or 0)
                                for f in fichas),
    }
    assert not (SENSIVEIS & set(resumo)), "campo sensível no resumo"
    return resumo
