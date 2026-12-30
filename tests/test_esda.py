"""Controles do protocolo de permutação e do alinhamento espacial."""

import sys
import unittest
from pathlib import Path

import geopandas as gp
import numpy as np
import pandas as pd
from shapely import box

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from espacial import GRUPOS, padronizar, quadrantes
from esda_rs import ajustar_bh, amostrar_vizinhos, analisar, bilateral


class TestEsda(unittest.TestCase):
    def test_caudas_e_ajuste(self):
        simulacoes = np.array([1, 1, 2, 3, 4, 5, 6, 7, 8])
        self.assertEqual(bilateral(1, simulacoes), 0.6)
        self.assertEqual(bilateral(5, simulacoes), 1)
        self.assertEqual(bilateral(9, simulacoes), 0.2)
        p = pd.Series([0.2, 0.01, 0.03, 0.03])
        np.testing.assert_allclose(ajustar_bh(p), [0.2, 0.04, 0.04, 0.04])

    def test_condicional(self):
        a = amostrar_vizinhos(np.random.default_rng(17), 8, 4, 3, 200)
        self.assertFalse((a == 4).any())
        self.assertEqual(set(a.ravel()), set(range(8)) - {4})
        self.assertTrue((np.diff(np.sort(a), axis=1) > 0).all())

    def test_quadrantes(self):
        x = pd.Series([1, 1, -1, -1, 0, np.nan])
        y = pd.Series([1, -1, 1, -1, 1, 1])
        self.assertEqual(
            quadrantes(x, y).tolist(), ["AA", "AB", "BA", "BB", "eixo", "indisponível"]
        )
        constante = pd.DataFrame({"x": [0.8714] * 497})
        self.assertTrue(padronizar(constante).x.isna().all())

    def test_reproducao_por_codigo(self):
        g = gp.GeoDataFrame(
            {"nome": list("ABCD"), "pop10": [100] * 4},
            index=pd.Index(["1", "2", "3", "4"], name="cd_mun"),
            geometry=[box(i, 0, i + 1, 1) for i in range(4)],
        )
        pc = pd.DataFrame({k: [1, 1, 3, 3] for k in GRUPOS}, index=g.index)
        pc["eva"] = [1, 3, 1, 3]
        pc["out"] = 0
        locais, globais = analisar(g, pc, b=99, controle=199)
        l2, g2 = analisar(g.iloc[::-1], pc.sample(frac=1, random_state=1), b=99, controle=199)
        pd.testing.assert_frame_equal(locais, l2)
        pd.testing.assert_frame_equal(globais, g2)
        for grupo, esperado in [("cat", 0.5), ("eva", -1)]:
            self.assertTrue((globais[globais.focal == grupo].moran == esperado).all())
            self.assertEqual(locais[locais.grupo == grupo].i_local.mean(), esperado)
        constante = locais[locais.grupo == "out"]
        self.assertTrue(constante.p.isna().all())
        self.assertTrue(constante.classe.eq("indisponível").all())


if __name__ == "__main__":
    unittest.main()
