"""Base, pesos e convenções comuns à análise espacial municipal."""

import geopandas as gp
import numpy as np
import pandas as pd
import shapely

GRUPOS = ["cat", "eva", "umb", "esp", "sem", "ind", "out"]


def ler_base(arquivo):
    g = gp.read_file(arquivo, layer="municipios_rs")
    g = g.set_index("cd_mun", verify_integrity=True).sort_index()
    if len(g) != 497 or not g.index.str.fullmatch(r"43[0-9]{5}", na=False).all():
        raise ValueError("Confira os códigos municipais do RS.")
    if g.crs is None or g.crs.to_epsg() != 4674 or not g.is_valid.all() or g.is_empty.any():
        raise ValueError("Confira a malha SIRGAS 2000.")
    if not g.pop10.gt(0).all():
        raise ValueError("Denominador ausente ou inválido.")

    campos = GRUPOS + ["nod"]
    percentuais = g[["pc_" + campo for campo in campos]].copy()
    percentuais.columns = campos
    esperados = g[campos].div(g.pop10, axis=0) * 100
    if not np.allclose(percentuais, esperados, rtol=0, atol=1e-8):
        raise ValueError("Percentuais divergentes das estimativas para 10+.")
    if ((percentuais < 0) | (percentuais > 100)).any().any():
        raise ValueError("Percentual fora da escala de 0 a 100.")
    if (g[campos].sum(axis=1) - g.pop10).abs().max() > 2:
        raise ValueError("Confira a soma dos grupos de 2022.")
    return g, percentuais


def vizinhancas(g):
    i, j = g.sindex.query(g.geometry, predicate="touches")
    geom = g.geometry.to_numpy()
    # A dimensão 1 na interseção das fronteiras exclui contatos só por vértice.
    segmento = shapely.relate_pattern(geom[i], geom[j], "F***1****")
    for nome, origem, destino in [("Queen", i, j), ("Rook", i[segmento], j[segmento])]:
        adj = np.zeros((len(g), len(g)), dtype=bool)
        adj[origem, destino] = True
        assert np.array_equal(adj, adj.T) and not adj.diagonal().any()
        grau = adj.sum(axis=1)
        if not grau.all():
            raise ValueError(f"Ilhas em {nome}: {g.index[grau == 0].tolist()}")
        alcancados = np.zeros(len(g), dtype=bool)
        alcancados[0] = True
        while True:
            novos = adj[alcancados].any(axis=0) & ~alcancados
            if not novos.any():
                break
            alcancados |= novos
        if not alcancados.all():
            raise ValueError(f"Rede {nome} desconexa. Confira os componentes.")
        print(f"\n{nome}: {grau.sum() // 2} pares, graus de {grau.min()} a {grau.max()}")
        pesos = adj / grau[:, None]
        yield nome, pd.DataFrame(pesos, index=g.index, columns=g.index)


def padronizar(x):
    desvio = x.std(ddof=0)
    return (x - x.mean()) / desvio.where((desvio > 0) & (x.max() > x.min()))


def quadrantes(focal, entorno):
    quadrante = pd.Series("eixo", index=focal.index)
    quadrante[(focal > 0) & (entorno > 0)] = "AA"
    quadrante[(focal > 0) & (entorno < 0)] = "AB"
    quadrante[(focal < 0) & (entorno > 0)] = "BA"
    quadrante[(focal < 0) & (entorno < 0)] = "BB"
    quadrante[focal.isna() | entorno.isna()] = "indisponível"
    return quadrante
