#!/usr/bin/env python3
"""teste_jornal.py — primeira suite automatizada da familia jornal.

    python3 jornal/teste_jornal.py
    python3 -m unittest discover -s jornal -p 'teste_*.py'  (da raiz)

Tudo SINTETICO: nenhuma chamada de rede de verdade, nenhuma
linha viva do Supabase e tocada. As fronteiras (busca_feed /
camadas do monta_edicao; sb / monta_uma da varredura) sao
trocadas por fakes em memoria e os diretorios por pastas
temporarias.

Cada teste carrega o nome do achado da auditoria que o teria
pego: B9 (piso de conteudo), B19 (quarentena + saida != 0),
B21 (orcamento + paginacao), B35 (contador de linhas).
"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import monta_edicao
import varredura

DS = "1990-05-17"
FEED_VIVO = {
    "events": [{
        "text": "Fato sintetico do dia",
        "year": 1990,
        "pages": [{
            "titles": {"normalized": "Fato sintetico"},
            "content_urls": {"desktop": {"page": "https://exemplo.invalid/fato"}},
            "wikibase_item": "Q0",
        }],
    }],
    "births": [],
    "selected": [],
}


# ----------------------------------------------------------------
# B9 — piso de conteudo do monta_edicao
# ----------------------------------------------------------------
class TestB9Piso(unittest.TestCase):
    def _roda_main(self, tmp, busca_feed, musica=None, cinema=None):
        base = Path(tmp)
        with mock.patch.object(monta_edicao, "BASE", base), \
                mock.patch.object(monta_edicao, "busca_feed",
                                  side_effect=busca_feed), \
                mock.patch.object(monta_edicao, "camada_musica",
                                  side_effect=musica if isinstance(musica, Exception) else None,
                                  return_value=musica if not isinstance(musica, Exception) else None), \
                mock.patch.object(monta_edicao, "camada_cinema",
                                  side_effect=cinema if isinstance(cinema, Exception) else None,
                                  return_value=cinema if not isinstance(cinema, Exception) else None), \
                mock.patch.object(sys, "argv", ["monta_edicao.py", DS]):
            with contextlib.redirect_stdout(io.StringIO()):
                rc = monta_edicao.main()
        return rc, base / "edicoes" / f"{DS}.html"

    def test_todas_as_fontes_mortas_nao_grava_e_sai_diferente_de_zero(self):
        """B9: feeds pt+en mortos E musica/filme mortos -> nenhuma
        edicao no disco e rc != 0 (a data fica pendente/retentavel,
        nunca PRONTA)."""
        with tempfile.TemporaryDirectory() as tmp:
            rc, arquivo = self._roda_main(
                tmp,
                busca_feed=RuntimeError("fonte fora do ar"),
                musica=RuntimeError("billboard fora"),
                cinema=RuntimeError("bilheteria fora"))
            self.assertNotEqual(rc, 0)
            self.assertFalse(arquivo.exists(),
                             "edicao oca NAO pode ser gravada")

    def test_feeds_vazios_sem_erro_tambem_nao_passam_no_piso(self):
        """B9: feed que responde 200 mas so com secoes vazias
        conta como SEM conteudo."""
        with tempfile.TemporaryDirectory() as tmp:
            rc, arquivo = self._roda_main(
                tmp, busca_feed=lambda lang, m, d: {"events": [],
                                                   "births": []})
            self.assertNotEqual(rc, 0)
            self.assertFalse(arquivo.exists())

    def test_um_feed_vivo_monta_como_hoje(self):
        """B9 (caminho feliz): pt vivo, en morto, musica/filme
        None -> edicao gravada, rc 0, conteudo do feed dentro."""
        def feed(lang, m, d):
            if lang == "pt":
                return FEED_VIVO
            raise RuntimeError("en fora do ar")
        with tempfile.TemporaryDirectory() as tmp:
            rc, arquivo = self._roda_main(tmp, busca_feed=feed)
            self.assertEqual(rc, 0)
            self.assertTrue(arquivo.exists())
            self.assertIn("Fato sintetico do dia",
                          arquivo.read_text(encoding="utf-8"))

    def test_piso_unidade(self):
        self.assertFalse(monta_edicao.piso_conteudo_ok({}))
        self.assertFalse(monta_edicao.piso_conteudo_ok(
            {"pt": {"events": []}, "en": {}}))
        self.assertTrue(monta_edicao.piso_conteudo_ok(
            {"pt": {}, "en": FEED_VIVO}))
        self.assertTrue(monta_edicao.piso_conteudo_ok(
            {"pt": FEED_VIVO, "en": {}}))


# ----------------------------------------------------------------
# Ambiente sintetico da varredura
# ----------------------------------------------------------------
class VarreduraBase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        base = Path(self._tmp.name)
        self.edicoes = base / "edicoes"
        self.edicoes.mkdir()
        self.pedidos = base / "pedidos"
        self.pedidos.mkdir()
        self.catalogo = base / "catalogo.json"
        self.estado_path = base / "estado-varredura.json"
        patchers = [
            mock.patch.object(varredura, "EDICOES", self.edicoes),
            mock.patch.object(varredura, "PEDIDOS_DIR", self.pedidos),
            mock.patch.object(varredura, "CATALOGO", self.catalogo),
            mock.patch.object(varredura, "ESTADO", self.estado_path),
            mock.patch.object(varredura, "CHAVE_SB", "segredo-sintetico"),
        ]
        for p in patchers:
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(self._tmp.cleanup)

    def roda_main(self, sb_fake, monta_fake):
        with mock.patch.object(varredura, "sb", side_effect=sb_fake), \
                mock.patch.object(varredura, "monta_uma",
                                  side_effect=monta_fake) as m:
            saida = io.StringIO()
            with contextlib.redirect_stdout(saida):
                rc = varredura.main()
        return rc, saida.getvalue(), m


def sb_de_linhas(linhas_get, patch_resp=None, patch_erro=None):
    """Fake do sb(): GET devolve as linhas dadas (ja paginadas
    pelo chamador via limit/offset — aqui devolve tudo de uma
    vez quando PAGINA_SB cobre); PATCH devolve patch_resp."""
    def fake(method, path, payload=None, prefer=None):
        if method == "GET":
            # honra limit/offset da query pra paginacao valer
            q = dict(p.split("=", 1) for p in
                     path.split("?", 1)[1].split("&") if "=" in p)
            ini = int(q.get("offset", 0))
            fim = ini + int(q.get("limit", len(linhas_get)))
            return [dict(r) for r in linhas_get[ini:fim]]
        if method == "PATCH":
            if patch_erro is not None:
                raise patch_erro
            return patch_resp
        raise AssertionError(method)
    return fake


# ----------------------------------------------------------------
# B19 — quarentena + codigos de saida
# ----------------------------------------------------------------
class TestB19(VarreduraBase):
    def test_cinco_falhas_quarentena_e_depois_pula(self):
        """B19a: a mesma data falhando 5 varreduras seguidas cai
        em quarentena no estado persistido; na 6a, monta_uma NAO
        e mais chamada."""
        sb = sb_de_linhas([{"data_nasc": DS}])
        monta = mock.Mock(return_value=False)
        for i in range(varredura.MAX_TENTATIVAS):
            rc, _, _ = self.roda_main(sb, monta)
            self.assertEqual(rc, 0, "falha individual nao derruba")
        self.assertEqual(monta.call_count, varredura.MAX_TENTATIVAS)
        estado = json.loads(self.estado_path.read_text("utf-8"))
        self.assertIn(DS, estado["quarentena"])
        self.assertNotIn(DS, estado["tentativas"])
        # 6a varredura: pulada, sem nova tentativa de montagem
        rc, logtxt, _ = self.roda_main(sb, monta)
        self.assertEqual(monta.call_count, varredura.MAX_TENTATIVAS)
        self.assertIn("QUARENTENA", logtxt)

    def test_sucesso_limpa_contador(self):
        """B19a: falha 1x e depois monta -> contador zera (nao
        acumula falhas velhas pra sempre)."""
        sb = sb_de_linhas([{"data_nasc": DS}])
        self.roda_main(sb, mock.Mock(return_value=False))
        estado = json.loads(self.estado_path.read_text("utf-8"))
        self.assertEqual(estado["tentativas"].get(DS), 1)

        def monta_ok(ds):
            (self.edicoes / f"{ds}.html").write_text("<html/>", encoding="utf-8")
            return True
        self.roda_main(sb_de_linhas([{"data_nasc": DS}],
                                    patch_resp=[{"data_nasc": DS}]),
                       monta_ok)
        estado = json.loads(self.estado_path.read_text("utf-8"))
        self.assertNotIn(DS, estado["tentativas"])
        self.assertNotIn(DS, estado["quarentena"])

    def test_fila_ilegivel_sai_diferente_de_zero(self):
        """B19b: GET da fila explodindo -> rc != 0 (nada de verde
        falso), mesmo sem nenhum outro trabalho."""
        def sb_erro(method, path, payload=None, prefer=None):
            raise urllib.error.URLError("banco fora do ar")
        rc, logtxt, _ = self.roda_main(sb_erro, mock.Mock())
        self.assertNotEqual(rc, 0)
        self.assertEqual(rc, varredura.SAIDA_FILA_ILEGIVEL)
        self.assertIn("PARCIAL", logtxt)

    def test_segredo_ausente_sai_diferente_de_zero(self):
        """B19b: sem segredo a fila e ilegivel -> rc != 0, com a
        fila de arquivos/catalogo ainda processados."""
        with mock.patch.object(varredura, "CHAVE_SB", ""):
            saida = io.StringIO()
            with contextlib.redirect_stdout(saida):
                rc = varredura.main()
        self.assertEqual(rc, varredura.SAIDA_FILA_ILEGIVEL)
        self.assertIn("PARCIAL", saida.getvalue())

    def test_patch_falhando_tem_saida_distinta(self):
        """B19b: PATCH de pronto falhando -> saida 3 (distinta
        de ok e de fila ilegivel), logada como PARCIAL."""
        (self.edicoes / f"{DS}.html").write_text("<html/>", encoding="utf-8")
        sb = sb_de_linhas([{"data_nasc": DS}],
                          patch_erro=RuntimeError("patch recusado"))
        rc, logtxt, _ = self.roda_main(sb, mock.Mock())
        self.assertEqual(rc, varredura.SAIDA_PATCH_FALHOU)
        self.assertIn("PARCIAL", logtxt)


# ----------------------------------------------------------------
# B21 — orcamento + paginacao
# ----------------------------------------------------------------
class TestB21(VarreduraBase):
    def test_conta_do_orcamento_fecha(self):
        """B21: MAX_DATAS x teto por data + reserva <= timeout
        do job, e MAX_DATAS e exatamente o resultado da conta."""
        self.assertEqual(
            varredura.MAX_DATAS,
            (varredura.ORCAMENTO_JOB_SEG - varredura.RESERVA_SEG)
            // varredura.TEMPO_POR_DATA_SEG)
        self.assertLessEqual(
            varredura.MAX_DATAS * varredura.TEMPO_POR_DATA_SEG
            + varredura.RESERVA_SEG,
            varredura.ORCAMENTO_JOB_SEG)
        self.assertEqual(varredura.ORCAMENTO_JOB_SEG, 20 * 60,
                         "tem de casar com timeout-minutes: 20")

    def test_paginacao_atravessa_duas_paginas(self):
        """B21: fila sintetica de 3 linhas com pagina de 2 ->
        le_fila_sb faz 2 GETs (offset 0 e 2) e devolve as 3."""
        linhas = [{"data_nasc": f"1990-01-0{i}"} for i in (1, 2, 3)]
        chamadas = []

        def sb_pag(method, path, payload=None, prefer=None):
            chamadas.append(path)
            return sb_de_linhas(linhas)(method, path, payload, prefer)

        with mock.patch.object(varredura, "PAGINA_SB", 2), \
                mock.patch.object(varredura, "sb", side_effect=sb_pag):
            lidas = varredura.le_fila_sb()
        self.assertEqual([r["data_nasc"] for r in lidas],
                         ["1990-01-01", "1990-01-02", "1990-01-03"])
        self.assertEqual(len(chamadas), 2)
        self.assertIn("offset=0", chamadas[0])
        self.assertIn("offset=2", chamadas[1])


# ----------------------------------------------------------------
# B35 — contador de linhas marcadas
# ----------------------------------------------------------------
class TestB35(VarreduraBase):
    def test_marcadas_conta_linhas_nao_datas(self):
        """B35a: duas LINHAS pendentes da mesma data; o PATCH
        marca as duas -> o log diz 2 pedidos marcados, nao 1."""
        (self.edicoes / f"{DS}.html").write_text("<html/>", encoding="utf-8")
        sb = sb_de_linhas(
            [{"data_nasc": DS}, {"data_nasc": DS}],
            patch_resp=[{"data_nasc": DS}, {"data_nasc": DS}])
        rc, logtxt, _ = self.roda_main(sb, mock.Mock())
        self.assertEqual(rc, 0)
        self.assertIn("banco: 2 pedido(s) marcados como pronto",
                      logtxt)


if __name__ == "__main__":
    unittest.main(verbosity=2)
