#!/usr/bin/env python3
"""Suite do radar OSM: fonte fora do ar nao derruba a corrida,
preserva a fila anterior e so alarma na 2a falha seguida total.
Sem rede: consultar e injetado."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from banhos import radar_osm


def _falha(iso):
    raise RuntimeError("HTTP Error 502: Bad Gateway")


def main():
    with tempfile.TemporaryDirectory() as td:
        raiz = Path(td)
        (raiz / "banhos").mkdir()
        fila = raiz / "banhos" / "fila-radar-osm-nagano.json"
        fila.write_text('{"lugares": ["anterior"]}', encoding="utf-8")
        radar_osm.RAIZ = raiz
        radar_osm.ESTADO = raiz / "banhos" / "radar-osm-estado.json"

        # 1a falha total: exit 0, fila intacta, estado indisponivel
        rc = radar_osm.rodar(["nagano"], consultar_fn=_falha,
                             dormir=lambda s: None)
        assert rc == 0, rc
        assert "anterior" in fila.read_text(encoding="utf-8")
        est = json.loads(radar_osm.ESTADO.read_text(encoding="utf-8"))
        assert est["prefs"]["nagano"]["status"] == "indisponivel"
        assert est["prefs"]["nagano"]["falhas_seguidas"] == 1

        # 2a falha seguida total: alarme exit 1
        rc = radar_osm.rodar(["nagano"], consultar_fn=_falha,
                             dormir=lambda s: None)
        assert rc == 1, rc

        # fonte volta: ok, zera falhas, fila nova gravada
        rc = radar_osm.rodar(
            ["nagano"],
            consultar_fn=lambda iso: {"elements": []},
            dormir=lambda s: None)
        assert rc == 0, rc
        est = json.loads(radar_osm.ESTADO.read_text(encoding="utf-8"))
        assert est["prefs"]["nagano"]["status"] == "ok"
        assert est["prefs"]["nagano"]["falhas_seguidas"] == 0
    print("teste_radar_osm: OK")


if __name__ == "__main__":
    main()
