"""Diagnóstico descritivo da ESDA 001. Execute na raiz do projeto."""

import geopandas as gp
import numpy as np
import pandas as pd
import shapely

GRUPOS = ["cat", "eva", "umb", "esp", "sem", "ind", "out"]


def ler_base():
    g = gp.read_file("saidas/religiao_rs_2022.gpkg", layer="municipios_rs")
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
        yield pd.DataFrame(pesos, index=g.index, columns=g.index)


def decompor(focal, entorno):
    produto = focal * entorno
    if produto.isna().any():
        print("Moran bivariado indisponível por falta de variação.")
        return
    quadrante = pd.Series("eixo", index=focal.index)
    quadrante[(focal > 0) & (entorno > 0)] = "AA"
    quadrante[(focal > 0) & (entorno < 0)] = "AB"
    quadrante[(focal < 0) & (entorno > 0)] = "BA"
    quadrante[(focal < 0) & (entorno < 0)] = "BB"
    resumo = produto.groupby(quadrante).agg(["size", "sum"])
    resumo.columns = ["municípios", "contribuição"]
    resumo["contribuição"] /= len(produto)
    assert np.isclose(resumo["contribuição"].sum(), produto.mean())
    print(f"{focal.name} focal, {entorno.name} nos vizinhos: {produto.mean():.4f}")
    print(resumo.round(4).to_string())


def main():
    g, pc = ler_base()
    print("População de 10 anos ou mais por município")
    print(g.pop10.describe().round(2))
    resumo = pc.describe().T
    resumo["zeros"] = pc.eq(0).sum()
    print(resumo.round(4).to_string())

    par = pc[["umb", "esp"]]
    positivos = par[par.gt(0).all(axis=1)]
    print("Zeros simultâneos:", par.eq(0).all(axis=1).sum())
    for dados in (par, positivos):
        postos = dados.rank(method="average")
        print(f"Spearman umb e esp (n={len(dados)}): {postos.corr().loc['umb', 'esp']:.4f}")

    x = pc[GRUPOS]
    desvio = x.std(ddof=0)
    z = (x - x.mean()) / desvio.where(desvio > 0)
    print("\nMoran descritivo, sem testes de significância")
    for w in vizinhancas(g):
        vizinhos = w @ z
        print((z * vizinhos).mean().round(4).to_string())
        for focal, entorno in [("umb", "esp"), ("esp", "umb")]:
            decompor(z[focal], vizinhos[entorno])


if __name__ == "__main__":
    main()
