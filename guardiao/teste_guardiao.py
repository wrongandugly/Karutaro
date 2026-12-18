#!/usr/bin/env python3
"""Suíte do guardião — roda com: python3 -m guardiao.teste_guardiao
(ou direto: python3 guardiao/teste_guardiao.py)"""
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

try:
    from guardiao.guardiao import (classificar, cruzar, idade_do_banco,
                                   montar_relatorio, varrer_workflows)
except ModuleNotFoundError:  # rodado direto, sem -m
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from guardiao import (classificar, cruzar, idade_do_banco,
                          montar_relatorio, varrer_workflows)

HOJE = date(2026, 12, 11)


class TesteClassificar(unittest.TestCase):
    def test_faixas(self):
        self.assertEqual(classificar(None, HOJE)[0], "desconhecida")
        self.assertEqual(classificar("2026-12-01", HOJE)[0], "vencido")
        self.assertEqual(classificar("2026-12-15", HOJE)[0], "critico_7d")
        self.assertEqual(classificar("2027-01-05", HOJE)[0], "aviso_30d")
        self.assertEqual(classificar("2027-02-19", HOJE)[0], "ok")

    def test_dias(self):
        self.assertEqual(classificar("2027-02-19", HOJE)[1], 70)


class TesteVarreduraECruzamento(unittest.TestCase):
    def _raiz(self, tmp):
        raiz = Path(tmp)
        (raiz / ".github" / "workflows").mkdir(parents=True)
        (raiz / ".github" / "workflows" / "a.yml").write_text(
            "env:\n  X: ${{ secrets.FOO_KEY }}\n"
            "  Y: ${{ secrets.BAR_TOKEN }}\n", encoding="utf-8")
        return raiz

    def test_varre_nomes(self):
        with tempfile.TemporaryDirectory() as tmp:
            uso = varrer_workflows(self._raiz(tmp))
            self.assertEqual(sorted(uso), ["BAR_TOKEN", "FOO_KEY"])
            self.assertEqual(uso["FOO_KEY"], ["a.yml"])

    def test_deriva_vira_alerta(self):
        uso = {"NOVO_KEY": ["a.yml"]}
        linhas, alertas = cruzar(uso, {}, HOJE)
        self.assertEqual(linhas[0]["faixa"], "sem_inventario")
        self.assertEqual(len(alertas), 1)

    def test_sem_uso_e_manual(self):
        inv = {"VELHO": {"expira": None},
               "MANUAL": {"expira": "2027-02-19", "manual": True}}
        linhas, alertas = cruzar({}, inv, HOJE)
        faixas = {l["nome"]: l["faixa"] for l in linhas}
        self.assertEqual(faixas["VELHO"], "sem_uso")
        self.assertEqual(faixas["MANUAL"], "ok")
        self.assertEqual(len(alertas), 1)

    def test_desconhecida_nao_alerta(self):
        inv = {"FOO_KEY": {"expira": None}}
        linhas, alertas = cruzar({"FOO_KEY": ["a.yml"]}, inv, HOJE)
        self.assertEqual(linhas[0]["faixa"], "desconhecida")
        self.assertEqual(alertas, [])

    def test_vencendo_alerta(self):
        inv = {"FOO_KEY": {"expira": "2026-12-20"}}
        _, alertas = cruzar({"FOO_KEY": ["a.yml"]}, inv, HOJE)
        self.assertEqual(len(alertas), 1)
        self.assertIn("9 dias", alertas[0])


class TesteIdadeDoBanco(unittest.TestCase):
    def test_sem_arquivo_declara_limitacao(self):
        with tempfile.TemporaryDirectory() as tmp:
            banco = idade_do_banco(Path(tmp))
            self.assertFalse(banco["disponivel"])
            self.assertIn("ausente", banco["limitacao"])

    def test_le_validade_publica(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / "dados").mkdir()
            (raiz / "dados" / "validade.json").write_text(json.dumps({
                "gerado_em": "2026-12-11", "total_fatos": 10,
                "contagens": {"fresco": 8, "vencendo": 1, "vencido": 1,
                              "sem_data_verificacao": 0},
                "pct_dentro_da_validade": 90.0,
                "janelas_dias": {"preco_datado": 30},
                "fato_mais_antigo": {"categoria": "preco_datado",
                                     "data_verificacao": "2026-11-01",
                                     "idade_dias": 40},
                "fila_revisita": [1], "por_categoria": {}}), encoding="utf-8")
            banco = idade_do_banco(raiz)
            self.assertTrue(banco["disponivel"])
            self.assertEqual(banco["vencido"], 1)
            self.assertEqual(banco["fila_revisita"], 1)

    def test_relatorio_sem_valores(self):
        linhas, alertas = cruzar(
            {"FOO_KEY": ["a.yml"]}, {"FOO_KEY": {"expira": None}}, HOJE)
        texto = montar_relatorio(linhas, alertas,
                                 {"disponivel": False,
                                  "limitacao": "x"}, HOJE)
        self.assertIn("FOO_KEY", texto)
        self.assertIn("desconhecida", texto)


if __name__ == "__main__":
    unittest.main(verbosity=2)
