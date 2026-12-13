#!/usr/bin/env python3
"""Classificador de anúncio (Karutaro, fase 4 dos algoritmos que
substituem olhos, 2026-12-13) — SOMBRA, nada promovido.

Tria um anúncio de caça em uma de quatro rotas, aprendendo dos
rótulos que a caça já gravou (results-*.json: fits/near/
unconfirmed/examples, classificação das regras do hunter.py):

  SERVE          fits        anúncio serve pro pedido
  QUASE          near        serve, mas passou do teto
  NAO_CONFIRMA   unconfirmed título não confirma — roteia pro olho
  ARMADILHA      examples    só acessório / outro modelo / tamanho
                             errado — a armadilha nomeada da caça
  ABSTEVE        (faixa de abstenção) probabilidade baixa ou margem
                             curta — roteia pro olho, nunca chuta

Método: TF-IDF de n-gramas de caractere (2–4) do título + tokens
do pedido + faixa de preço, regressão logística multinomial
PRÓPRIA (softmax, gradiente descendente determinístico, L2).
scikit-learn NÃO está instalado na frota e nenhuma dependência
nova entra nesta fase — é tudo biblioteca padrão.

Marcadores de armadilha declarados ANTES de medir (conhecimento
de domínio, não aprendido — o banco tem ZERO ジャンク/訳あり):
ジャンク/訳あり/ワケアリ/わけあり/部品取り/難あり/現状渡し no
título força ARMADILHA, com guarda de negação (ジャンクでは
ありません, 破損無し não é defeito). Quem discordar do rótulo
gravado aparece na matriz de confusão, sem maquiagem.

Limites honestos, escritos antes do número:
- O banco é pequeno e estreito: 4 caças de produto, 2 famílias
  (carrier CX-5 e bota de snow 29), 3 datas. Modelo treinado
  nisso NÃO conhece anúncio de outra família.
- O rótulo é relativo ao pedido e ao teto: o mesmo título já foi
  near numa caça e fits noutra (teto mudou). Título sozinho não
  decide; por isso o pedido e o preço entram como sinais, e
  mesmo assim QUASE×SERVE é fronteira de teto, não de texto.
- Probabilidade aqui é escore do modelo, não calibração medida.

Promoção: só pelo portão em teste_classificador_anuncio.py
--sombra (divisão TEMPORAL treino/teste sem vazamento):
divergência oposta ZERO (SERVE↔ARMADILHA), concordância ≥98%
(abstenção conta contra) e economia ≥25% (fração decidida sem
rotear pro olho). Reprovado fica em sombra com o motivo gravado
em classificador_anuncio_estado.json. triar() é a leitura crua
da sombra; ler() só responde com enabled=true no estado — e
nada nesta fase liga em produção.
"""

import json
import math
import re
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parent
ESTADO_PATH = BASE / "classificador_anuncio_estado.json"
MODELO_PATH = BASE / "classificador_anuncio_modelo.json"

SERVE = "SERVE"
QUASE = "QUASE"
NAO_CONFIRMA = "NAO_CONFIRMA"
ARMADILHA = "ARMADILHA"
ABSTEVE = "ABSTEVE"
CLASSES = (SERVE, QUASE, NAO_CONFIRMA, ARMADILHA)

# rótulo gravado na caça -> rota da fase 4
ROTA_DO_ROTULO = {
    "fits": SERVE,
    "near": QUASE,
    "unconfirmed": NAO_CONFIRMA,
    "examples": ARMADILHA,
}

# Faixa de abstenção, fixada a priori (não ajustada no teste):
# abaixo disto o classificador cala e roteia pro olho.
LIMIAR_PROB = 0.55
LIMIAR_MARGEM = 0.15

# Marcadores de armadilha (prior de domínio, declarado acima).
_MARCADORES = ("ジャンク", "訳あり", "ワケアリ", "わけあり",
               "部品取り", "難あり", "現状渡し")
# Negação logo depois do marcador cancela o marcador.
_NEGACAO = ("ではありません", "ではない", "じゃありません",
            "無し", "なし", "ではありません。")


def _norm(texto):
    t = unicodedata.normalize("NFKC", texto or "")
    return re.sub(r"\s+", "", t.lower())


def marcador_armadilha(titulo):
    """Marcador de armadilha presente e não negado, ou None."""
    t = _norm(titulo)
    for m in _MARCADORES:
        i = t.find(m)
        while i != -1:
            depois = t[i + len(m):i + len(m) + 10]
            if not any(depois.startswith(n) for n in _NEGACAO):
                return m
            i = t.find(m, i + 1)
    return None


def _sinais(titulo, pedido="", preco=None):
    """Sinais crus (antes do TF-IDF): n-gramas de caractere do
    título, tokens do pedido e faixa de preço. Pedido e preço
    entram porque o rótulo da caça é relativo a eles."""
    t = _norm(titulo)
    sinais = []
    for n in (2, 3, 4):
        for i in range(len(t) - n + 1):
            sinais.append(t[i:i + n])
    for tok in re.split(r"[\s　]+", unicodedata.normalize(
            "NFKC", pedido or "").lower()):
        if tok:
            sinais.append("pedido:" + tok)
    if preco is not None:
        try:
            faixa = int(math.log10(max(1, float(preco))))
        except (TypeError, ValueError):
            faixa = -1
        sinais.append("preco_faixa:%d" % faixa)
    return sinais


class Modelo:
    """TF-IDF + regressão logística multinomial, determinístico."""

    def __init__(self):
        self.vocab = {}          # sinal -> índice
        self.idf = []            # por índice
        self.pesos = []          # [classe][índice]
        self.vies = []           # [classe]
        self.classes = list(CLASSES)
        self.treinado_em = None  # descrição da janela de treino

    # ---------- treino ----------
    def treinar(self, exemplos, epocas=300, lr=1.0, l2=0.01):
        """exemplos: [(titulo, pedido, preco, rota)]. IDF e
        vocabulário nascem SÓ destes exemplos — quem mede divisão
        temporal passa só o treino, sem vazamento do teste."""
        docs = []
        df = {}
        for titulo, pedido, preco, rota in exemplos:
            sinais = _sinais(titulo, pedido, preco)
            docs.append((sinais, self.classes.index(rota)))
            for s in set(sinais):
                df[s] = df.get(s, 0) + 1
        self.vocab = {s: i for i, s in enumerate(sorted(df))}
        n = len(docs)
        self.idf = [0.0] * len(self.vocab)
        for s, i in self.vocab.items():
            self.idf[i] = math.log((1 + n) / (1 + df[s])) + 1.0
        vetores = [(self._vetor(sinais), y) for sinais, y in docs]
        # peso de classe: raiz do inverso da frequência (amortece
        # o SERVE majoritário sem deixar classe rara mandar)
        freq = [0] * len(self.classes)
        for _, y in vetores:
            freq[y] += 1
        peso_classe = [math.sqrt(n / (len(self.classes) * max(1, f)))
                       for f in freq]
        k, v = len(self.classes), len(self.vocab)
        self.pesos = [[0.0] * v for _ in range(k)]
        self.vies = [0.0] * k
        for _ in range(epocas):
            grad = [[0.0] * v for _ in range(k)]
            grad_vies = [0.0] * k
            for x, y in vetores:
                p = self._softmax(x)
                w = peso_classe[y]
                for c in range(k):
                    erro = (p[c] - (1.0 if c == y else 0.0)) * w
                    if erro == 0.0:
                        continue
                    grad_vies[c] += erro
                    gc = grad[c]
                    for i, xi in x.items():
                        gc[i] += erro * xi
            passo = lr / max(1, n)
            for c in range(k):
                self.vies[c] -= passo * grad_vies[c]
                pc, gc = self.pesos[c], grad[c]
                for i in range(v):
                    pc[i] -= passo * (gc[i] + l2 * pc[i])
        return self

    def _vetor(self, sinais):
        contagem = {}
        for s in sinais:
            i = self.vocab.get(s)
            if i is not None:
                contagem[i] = contagem.get(i, 0) + 1
        vetor = {i: (1.0 + math.log(c)) * self.idf[i]
                 for i, c in contagem.items()}
        norma = math.sqrt(sum(x * x for x in vetor.values()))
        if norma > 0:
            vetor = {i: x / norma for i, x in vetor.items()}
        return vetor

    def _softmax(self, x):
        escores = []
        for c in range(len(self.classes)):
            s = self.vies[c]
            pc = self.pesos[c]
            for i, xi in x.items():
                s += pc[i] * xi
            escores.append(s)
        m = max(escores)
        exps = [math.exp(s - m) for s in escores]
        total = sum(exps)
        return [e / total for e in exps]

    # ---------- leitura ----------
    def probabilidades(self, titulo, pedido="", preco=None):
        x = self._vetor(_sinais(titulo, pedido, preco))
        p = self._softmax(x)
        return {self.classes[c]: round(p[c], 6)
                for c in range(len(self.classes))}

    def triar(self, titulo, pedido="", preco=None):
        """Leitura crua da sombra. Devolve dict com rota (ou
        ABSTEVE), probabilidades e o motivo quando abstém ou
        quando o marcador de armadilha força a rota."""
        marcador = marcador_armadilha(titulo)
        probs = self.probabilidades(titulo, pedido, preco)
        ordenadas = sorted(probs.items(), key=lambda kv: -kv[1])
        (rota, prob), (_, segunda) = ordenadas[0], ordenadas[1]
        if marcador:
            return {"rota": ARMADILHA, "probabilidades": probs,
                    "motivo": "marcador de armadilha: " + marcador,
                    "forcado": True}
        if prob < LIMIAR_PROB or (prob - segunda) < LIMIAR_MARGEM:
            return {"rota": ABSTEVE, "probabilidades": probs,
                    "motivo": ("faixa de abstenção (prob %.3f, "
                               "margem %.3f) — roteia pro olho"
                               % (prob, prob - segunda)),
                    "forcado": False}
        return {"rota": rota, "probabilidades": probs,
                "motivo": None, "forcado": False}

    # ---------- persistência ----------
    def para_json(self):
        return {
            "formato": "tfidf-ngrama-caractere+logistica-multinomial",
            "classes": self.classes,
            "vocab": self.vocab,
            "idf": [round(x, 6) for x in self.idf],
            "pesos": [[round(x, 6) for x in linha]
                      for linha in self.pesos],
            "vies": [round(x, 6) for x in self.vies],
            "limiar_prob": LIMIAR_PROB,
            "limiar_margem": LIMIAR_MARGEM,
            "treinado_em": self.treinado_em,
            "enabled": False,
            "nota": ("sombra da fase 4 — enabled=false sempre até "
                     "passar no portão temporal; nada em produção "
                     "lê este modelo"),
        }

    @classmethod
    def de_json(cls, dados):
        m = cls()
        m.classes = list(dados["classes"])
        m.vocab = {s: int(i) for s, i in dados["vocab"].items()}
        m.idf = [float(x) for x in dados["idf"]]
        m.pesos = [[float(x) for x in linha] for linha in dados["pesos"]]
        m.vies = [float(x) for x in dados["vies"]]
        m.treinado_em = dados.get("treinado_em")
        return m


def carregar_modelo(path=None):
    path = Path(path) if path else MODELO_PATH
    if not path.exists():
        return None
    return Modelo.de_json(json.loads(path.read_text(encoding="utf-8")))


def ler(titulo, pedido="", preco=None):
    """Leitura PROMOVIDA: só responde se o estado disser
    enabled=true (portão passado). Em sombra, cala — ABSTEVE."""
    if ESTADO_PATH.exists():
        estado = json.loads(ESTADO_PATH.read_text(encoding="utf-8"))
        if estado.get("enabled"):
            modelo = carregar_modelo()
            if modelo is not None:
                return modelo.triar(titulo, pedido, preco)
    return {"rota": ABSTEVE, "probabilidades": {},
            "motivo": "fase 4 em sombra — nada promovido",
            "forcado": False}
