import json
import glob
import os

ROTULOS = ["estacionamento", "loja", "restaurante", "area_piquenique", "banheiro", "dog_run"]


def norm_name(t):
    if t is None:
        return ""
    out = []
    for c in t:
        o = ord(c)
        if 0xFF01 <= o <= 0xFF5E:
            out.append(chr(o - 0xFEE0))
        else:
            out.append(c)
    s = "".join(out)
    s = s.replace(" ", "").replace("\u3000", "")
    if s.startswith("道の駅"):
        s = s[len("道の駅"):]
    if s.startswith("☆"):
        s = s[1:]
    return s


def main():
    with open("visao/evidencias.json", "r", encoding="utf-8") as f:
        evidencias_doc = json.load(f)
    evidencias = evidencias_doc.get("evidencias", [])

    with open("visao/pictogramas-exclusoes.json", "r", encoding="utf-8") as f:
        exclusoes_doc = json.load(f)
    exclusoes = exclusoes_doc.get("exclusoes", [])
    excl_set = set()
    for e in exclusoes:
        excl_set.add((e.get("estacao_id"), e.get("rotulo"), e.get("foto_url")))

    # Agrupar evidências claras por (wave, norm_name(estacao), municipio)
    # chave -> {rotulo: (data, url_foto, url_pagina)}
    grupos = {}

    for ev in evidencias:
        clareza = ev.get("clareza")
        if clareza != "clara":
            continue
        rotulo = ev.get("rotulo")
        if rotulo not in ROTULOS:
            continue
        estacao_id = ev.get("estacao_id")
        url_foto = ev.get("url_foto")
        if (estacao_id, rotulo, url_foto) in excl_set:
            continue

        wave = ev.get("wave")
        estacao = ev.get("estacao")
        municipio = ev.get("municipio")
        data = ev.get("data")
        url_pagina = ev.get("url_pagina")

        if data is None:
            data_key = ""
        else:
            data_key = data

        chave = (wave, norm_name(estacao), municipio)
        if chave not in grupos:
            grupos[chave] = {}

        atual = grupos[chave].get(rotulo)
        if atual is None:
            grupos[chave][rotulo] = (data_key, url_foto, url_pagina)
        else:
            atual_data, atual_url, _ = atual
            if (data_key, url_foto) < (atual_data, atual_url):
                grupos[chave][rotulo] = (data_key, url_foto, url_pagina)

    # Processar cada onda
    arquivos = sorted(glob.glob("diretorio/wave-*.json"))
    for arquivo in arquivos:
        with open(arquivo, "r", encoding="utf-8") as f:
            doc = json.load(f)

        slug = os.path.basename(arquivo)
        slug = slug[len("wave-"):-len(".json")]

        stations = doc.get("stations", [])
        for st in stations:
            name = st.get("name")
            muni = st.get("muni")
            chave = (slug, norm_name(name), muni)

            if chave in grupos:
                grupo = grupos[chave]
                lista = []
                for rot in ROTULOS:
                    if rot in grupo:
                        data, url_foto, url_pagina = grupo[rot]
                        lista.append({
                            "rotulo": rot,
                            "foto_url": url_foto,
                            "data": data,
                            "fonte": url_pagina
                        })
                st["pictogramas_foto"] = lista
            else:
                if "pictogramas_foto" in st:
                    del st["pictogramas_foto"]

        novo = json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
        with open(arquivo, "rb") as f:
            atual_bytes = f.read()
        novo_bytes = novo.encode("utf-8")
        if atual_bytes != novo_bytes:
            with open(arquivo, "wb") as f:
                f.write(novo_bytes)


if __name__ == "__main__":
    main()
