#!/usr/bin/env python3
"""QUERO 664: procura de veiculo inteiro nao aceita peca."""
import hunter as h

assert h.veiculo_inteiro_want({"what": "Honda n-one", "details": ""})
assert not h.veiculo_inteiro_want(
    {"what": "CX-5 rack para snow", "details": ""})
casos = [
    ("ホンダ N-ONE カタログ HONDA エヌワン", 400, "example"),
    ("トミカ Honda N-ONE ミニカー", 500, "example"),
    ("N-BOX N-ONE N-VAN センターキャップ 4個", 600, "example"),
    ("ホンダ N-ONE G 2013年式 車検令和8年 走行距離9.8万km",
     150000, "fit"),
    ("ホンダ N-ONE 2014年 9万キロ 車検2年付き", 150000, "fit"),
    ("N-ONE 中古車 本体価格 諸費用別", 180000, "fit"),
    ("ホンダ N-ONE", 150000, "example"),
]
for titulo, preco, esperado in casos:
    tier, _, _ = h.classify_vehicle(
        {"price": preco}, h.norm(titulo), 200000)
    assert tier == esperado, (titulo, tier, esperado)
print("teste_veiculo_inteiro: OK")
