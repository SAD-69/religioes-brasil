"""Diagnóstico descritivo da ESDA 001. Execute na raiz do projeto."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "src"))
from espacial import GRUPOS, ler_base, padronizar, quadrantes, vizinhancas
from fontes import SAIDA


def decompor(focal, entorno):
    produto = focal * entorno
    if produto.isna().any():
        print("Moran bivariado indisponível por falta de variação.")
        return
    quadrante = quadrantes(focal, entorno)
    resumo = produto.groupby(quadrante).agg(["size", "sum"])
    resumo.columns = ["municípios", "contribuição"]
    resumo["contribuição"] /= len(produto)
    assert np.isclose(resumo["contribuição"].sum(), produto.mean())
    print(f"{focal.name} focal, {entorno.name} nos vizinhos: {produto.mean():.4f}")
    print(resumo.round(4).to_string())


def main():
    g, pc = ler_base(SAIDA / "religiao_rs_2022.gpkg")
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

    z = padronizar(pc[GRUPOS])
    print("\nMoran descritivo, sem testes de significância")
    for _, w in vizinhancas(g):
        vizinhos = w @ z
        print((z * vizinhos).mean().round(4).to_string())
        for focal, entorno in [("umb", "esp"), ("esp", "umb")]:
            decompor(z[focal], vizinhos[entorno])


if __name__ == "__main__":
    main()
