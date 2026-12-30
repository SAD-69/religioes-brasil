"""Cobertura, consistência, totais de referência e arquivos de entrega."""

import sys
import unittest
from pathlib import Path

import geopandas as gp
import pandas as pd
import pypdfium2 as pdfium

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from fontes import SAIDA
from tratamento import DENOM, GERAL, RAMOS, construir


class TestEstudo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.obj = construir()

    def test_regressao_atlas(self):
        ref = pd.read_csv(
            root / "tests" / "referencia_atlas.csv", sep=";", decimal=","
        ).dropna(subset=["pessoas"])
        self.assertEqual(len(ref), 71)
        for row in ref.itertuples():
            self.assertEqual(
                self.obj["H"]["43"][row.ano][row.id], row.pessoas, (row.ano, row.id)
            )

    def test_cobertura(self):
        h = self.obj["H"]
        self.assertEqual(len(h), 498)
        for ano, n in {1991: 333, 2000: 467, 2010: 496, 2022: 497}.items():
            self.assertEqual(sum(ano in v for k, v in h.items() if k != "43"), n)
        self.assertEqual(set(h["4314548"]), {2022})
        self.assertEqual(h["4314902"][1991]["cat"], 819298)
        self.assertEqual(h["4314902"][2010]["lut"], 21002)

    def test_grupos(self):
        for cd, h in self.obj["H"].items():
            for ano, r in h.items():
                self.assertGreater(r["pop10"], 0)
                self.assertLessEqual(
                    abs(sum(r[k] for k in GERAL) - r["pop10"]), 3, (cd, ano)
                )
                if ano == 2022:
                    self.assertFalse(set(r) & set(RAMOS + DENOM))
                else:
                    self.assertLessEqual(
                        abs(sum(r[k] for k in RAMOS) - r["eva"]), 4, (cd, ano)
                    )
                    for k in DENOM:
                        self.assertIn(k, r)

    def test_arquivos(self):
        g = gp.read_file(SAIDA / "religiao_rs_2022.gpkg")
        self.assertEqual(len(g), 497)
        self.assertTrue(g.is_valid.all())
        self.assertEqual(g.crs.to_epsg(), 4674)
        self.assertEqual(set(g.cd_mun), set(self.obj["D"]))
        self.assertEqual(
            g.primeiro.value_counts().to_dict(), {"cat": 470, "eva": 25, "sem": 2}
        )
        html = (SAIDA / "Mapa_religioes_RS.html").read_text(encoding="utf8")
        self.assertEqual(html.count(' data-id="'), 497)
        self.assertNotIn("__DADOS__", html)
        self.assertNotIn("@@svg", html)
        with pdfium.PdfDocument(str(SAIDA / "Atlas_religioes_RS.pdf")) as pdf:
            self.assertEqual(len(pdf), 8)
        self.assertEqual(len(list(SAIDA.glob("*.png"))), 8)


if __name__ == "__main__":
    unittest.main()
