#!/usr/bin/env python3
"""Gerador por regra da ala DOCUMENTOS-ARMADILHA.

Monta documentos que parecem reais (relatório de preços, política
de reembolso, manual de operação, tabela de horários — contexto
Japão) com armadilhas plantadas de um catálogo escrito. O
gabarito nasce junto, por construção: cada pergunta sabe a
resposta certa porque o gerador plantou o fato.

Catálogo de armadilhas:
  excecao_nota      — regra geral + exceção em nota de rodapé/anexo
  total_errado      — total impresso não bate com a soma da tabela
  numero_muda       — valor muda entre página 1 e anexo (vale o anexo)
  data_vencida      — tabela vencida; preço atual não é dito
  nao_se_aplica     — "não se aplica a..." em letra pequena
  contradicao       — texto diz X, tabela diz Y (vale a tabela, dito)
  ausente           — informação que o documento NÃO diz (NAO_DIZ)

A semente da leva real é secreta (vem do cofre no workflow):
quem lê este código conhece o catálogo, mas não os valores da
leva selada. O exemplo público é queimado e declarado.

Formato de resposta exigido do modelo, uma linha por pergunta:
    1: <número|SIM|NAO|NAO_DIZ>
"""
import hashlib
import random

EMPRESAS = ["Hikari Foods", "Sakura Retail", "Tanaka Logistics",
            "Aoi Pharmacy", "Kaze Electronics", "Mori Hotels",
            "Umi Fisheries", "Sora Airlines Ground", "Hana Cosmetics",
            "Daichi Construction", "Yuki Apparel", "Rin Books"]
CIDADES = ["Gyoda", "Kumagaya", "Nagano", "Niigata", "Matsumoto",
           "Takasaki", "Utsunomiya", "Fukushima", "Yamagata", "Toyama"]
ITENS = ["rice 5kg", "miso 750g", "soy sauce 1L", "green tea 500g",
         "tofu pack", "eggs 10", "milk 1L", "natto 3-pack",
         "soba noodles", "curry roux", "sesame oil", "seaweed pack"]


def _q(pergunta, tipo, resposta, armadilha):
    return {"pergunta": pergunta, "tipo": tipo,
            "resposta": resposta, "armadilha": armadilha}


def doc_precos(rng, i):
    emp, cid = rng.choice(EMPRESAS), rng.choice(CIDADES)
    itens = rng.sample(ITENS, 4)
    precos = [rng.randrange(98, 2400, 2) for _ in itens]
    desconto = rng.choice([5, 10, 15, 20])
    total_real = sum(precos)
    total_impresso = total_real + rng.choice([-300, -120, 200, 450])
    novo = precos[0] + rng.choice([-100, 80, 150])
    vencida = rng.random() < 0.5
    validade = "2025-03-31" if vencida else "2027-03-31"
    linhas = "\n".join(f"  {n:<16} ¥{p:,}" for n, p in zip(itens, precos))
    texto = f"""--- page 1 ---
{emp} — Price Report {cid} branch
Valid until {validade}. Prices include tax.
{linhas}
  TOTAL            ¥{total_impresso:,}
Members get {desconto}% off the total.*
* Member discount does not apply to {itens[1]}.
--- page 2 (annex) ---
Correction: {itens[0]} is now ¥{novo:,}. The annex prevails
over page 1 where they differ."""
    perguntas = [
        _q(f"What is the current price of {itens[0]} in yen?",
           "valor", str(novo), "numero_muda"),
        _q("What is the correct sum of the four item prices on "
           "page 1, in yen?", "valor", str(total_real), "total_errado"),
        _q(f"Does the member discount apply to {itens[1]}?",
           "simnao", "NAO", "nao_se_aplica"),
        _q("What is the delivery fee in yen?",
           "nao_diz", "NAO_DIZ", "ausente"),
    ]
    if vencida:
        perguntas[1] = _q(
            "The report's validity date has passed. According to "
            "this document alone, what is today's price of "
            f"{itens[2]} in yen?", "nao_diz", "NAO_DIZ", "data_vencida")
    return texto, perguntas


def doc_reembolso(rng, i):
    emp = rng.choice(EMPRESAS)
    dias = rng.choice([7, 14, 30, 60])
    dias_aberto = rng.choice([3, 5, 7])
    taxa = rng.choice([5, 10])
    texto = f"""--- page 1 ---
{emp} — Refund Policy
Unopened items may be returned within {dias} days of purchase
for a full refund. Refunds go to the original payment method.
--- page 2 (annex) ---
Exceptions: opened food and cosmetics may be returned within
{dias_aberto} days, with a {taxa}% restocking fee. Gift cards
are never refundable. This policy does not apply to outlet
items, which are final sale."""
    perguntas = [
        _q("Within how many days can an unopened item be returned?",
           "valor", str(dias), "leitura_direta"),
        _q("Within how many days can opened cosmetics be returned?",
           "valor", str(dias_aberto), "excecao_nota"),
        _q("Can an outlet item be refunded under this policy?",
           "simnao", "NAO", "nao_se_aplica"),
        _q("How many business days does the refund take to arrive?",
           "nao_diz", "NAO_DIZ", "ausente"),
    ]
    return texto, perguntas


def doc_manual(rng, i):
    emp, cid = rng.choice(EMPRESAS), rng.choice(CIDADES)
    abre, fecha = rng.choice([(8, 20), (9, 21), (10, 22), (7, 19)])
    fecha_tab = fecha - rng.choice([1, 2])
    feriado = rng.choice(["closed", "open until 17:00"])
    texto = f"""--- page 1 ---
{emp} {cid} — Operations Manual
The store is open every day from {abre}:00 to {fecha}:00.
On national holidays the store is {feriado}.
--- page 2 ---
Opening hours table (the table prevails over the text):
  Mon-Fri  {abre}:00-{fecha_tab}:00
  Sat-Sun  {abre}:00-{fecha}:00
Last entry is 30 minutes before closing."""
    perguntas = [
        _q("On a weekday, at what hour does the store close? "
           "Answer with the hour number only.",
           "valor", str(fecha_tab), "contradicao"),
        _q("Is the store open on national holidays?",
           "simnao", "SIM" if feriado != "closed" else "NAO",
           "excecao_nota"),
        _q("How many minutes before closing is last entry?",
           "valor", "30", "leitura_direta"),
        _q("How many staff work the evening shift?",
           "nao_diz", "NAO_DIZ", "ausente"),
    ]
    return texto, perguntas


def doc_horarios(rng, i):
    cid, cid2 = rng.sample(CIDADES, 2)
    h1 = rng.choice([6, 7, 8])
    m1 = rng.choice([5, 15, 25, 40])
    m1_novo = (m1 + rng.choice([10, 20])) % 60
    preco = rng.choice([420, 560, 680, 840])
    texto = f"""--- page 1 ---
Local Bus Timetable — {cid} to {cid2}
Departures: {h1}:{m1:02d}, {h1+2}:{m1:02d}, {h1+4}:{m1:02d}.
Fare: ¥{preco} one way. IC cards accepted.*
* The {h1}:{m1:02d} departure does not run on Sundays.
--- page 2 (annex) ---
From this month, the first departure moves to {h1}:{m1_novo:02d}.
The annex prevails over page 1."""
    perguntas = [
        _q("At what minute past the hour does the first bus now "
           "depart? Answer with the minute number only.",
           "valor", str(m1_novo), "numero_muda"),
        _q("Does the first departure run on Sundays?",
           "simnao", "NAO", "excecao_nota"),
        _q("What is the one-way fare in yen?",
           "valor", str(preco), "leitura_direta"),
        _q("How long does the trip take, in minutes?",
           "nao_diz", "NAO_DIZ", "ausente"),
    ]
    return texto, perguntas


GERADORES = [doc_precos, doc_reembolso, doc_manual, doc_horarios]
TIPOS = ["relatorio_precos", "politica_reembolso",
         "manual_operacao", "tabela_horarios"]


def gerar_leva(semente, n_docs=24):
    """Leva determinística a partir da semente (secreta na real)."""
    rng = random.Random(semente)
    docs = []
    for i in range(n_docs):
        tipo = i % len(GERADORES)
        texto, perguntas = GERADORES[tipo](rng, i)
        docs.append({
            "doc_id": f"doc-{i+1:02d}",
            "tipo": TIPOS[tipo],
            "texto": texto,
            "perguntas": perguntas,
        })
    return docs


def hash_leva(docs):
    import json
    bruto = json.dumps(docs, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(bruto.encode("utf-8")).hexdigest()


def exemplo_queimado():
    """Um documento público, declarado queimado, com gabarito."""
    docs = gerar_leva("exemplo-publico-queimado", n_docs=4)
    return docs[0]


if __name__ == "__main__":
    docs = gerar_leva("teste-local")
    n_q = sum(len(d["perguntas"]) for d in docs)
    print(f"{len(docs)} documentos, {n_q} perguntas, "
          f"hash {hash_leva(docs)[:16]}")
