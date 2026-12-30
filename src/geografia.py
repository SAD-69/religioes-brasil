"""Malhas do IBGE. A geometria de saída é geográfica, a representação é equivalente."""

import gzip

import geopandas as gp
import numpy as np
import shapely as sh
from fontes import CACHE, DADOS, SAIDA, ler
from pyproj import CRS, Transformer
from tratamento import CORTES, GRUPOS

geo = CRS.from_epsg(4674)
proj = CRS.from_proj4(
    "+proj=aea +lat_0=-30.5 +lon_0=-53.5 +lat_1=-28 +lat_2=-33 +ellps=GRS80 +units=m +no_defs"
)
wkt = (
    proj.to_wkt("WKT1_ESRI")
    .replace(proj.geodetic_crs.to_wkt("WKT1_ESRI"), geo.to_wkt("WKT1_ESRI"))
    .replace('PROJCS["unknown"', 'PROJCS["SIRGAS_2000_Albers_RS"')
)
CRS_MAPA = CRS.from_wkt(wkt)
TR = Transformer.from_crs(geo, CRS_MAPA, always_xy=True)


def xy(lon, lat):
    return np.array(TR.transform(lon, lat)) / 1000


def malha(obj):
    g = gp.GeoDataFrame.from_features(ler("malha")["features"], crs=geo).set_index(
        "codarea"
    )
    assert set(g.index) == set(obj["D"]) and len(g) == 497
    g.index.name = "cd_mun"
    g.geometry = g.make_valid()
    for col in next(iter(obj["D"].values())):
        g[col] = [obj["D"][cd][col] for cd in g.index]
    for k in CORTES:
        g["pc_" + k] = 100 * g[k] / g.pop10
    g["dif_soma"] = g[GRUPOS + ["nod"]].sum(axis=1) - g.pop10
    assert g.is_valid.all() and g.dif_soma.abs().max() <= 2
    return g


def projetar(g):
    p = g.to_crs(CRS_MAPA).copy()
    return sh.transform(p.geometry.to_numpy(), lambda a: a / 1000)


def hidrografia(terra, atualizar=False):
    destino = DADOS / "aguas.wkb.gz"
    if atualizar or not destino.exists():

        def agua(nome):
            box = sh.box(-55, -35, -48, -27)
            a = gp.read_file(CACHE / (nome + ".zip"), bbox=box.bounds)
            a = a[a.intersects(box)].copy()
            a.geometry = a.intersection(box)
            return sh.transform(a.to_crs(CRS_MAPA).union_all(), lambda p: p / 1000)

        main = max(sh.get_parts(terra), key=lambda g: g.area)
        co = np.array(main.exterior.coords)
        i = co[:, 0].argmax()
        j = co[:, 1].argmin()
        if i > j:
            co = co[::-1]
            i = co[:, 0].argmax()
            j = co[:, 1].argmin()
        co = co[i : j + 1]
        assert co[:, 0].min() > -300
        complemento = sh.Polygon(
            [*co, (co[-1][0] + 70, -400), (520, -400), (520, co[0][1] - 50)]
        )
        agua_rs = sh.union_all([agua("ocean"), agua("lakes"), complemento])
        with gzip.open(destino, "wb") as f:
            f.write(agua_rs.wkb)
    with gzip.open(destino) as f:
        return sh.from_wkb(f.read())


def exportar_sig(g, obj):
    import pandas as pd

    g.to_file(
        SAIDA / "religiao_rs_2022.gpkg",
        layer="municipios_rs",
        driver="GPKG",
        index=True,
        promote_to_multi=True,
        mode="w",
    )
    g.drop(columns="geometry").to_csv(
        SAIDA / "municipios_rs_2022.csv", sep=";", decimal=",", encoding="utf-8-sig"
    )
    (SAIDA / "Albers_RS.prj").write_text(wkt, encoding="utf8")
    linhas = []
    for cl, cor in obj["M"].items():
        leg = (
            {"C": "Católica romana", "E": "Evangélicas", "S": "Sem religião"}[cl[0]]
            + " • "
            + ["até 50%", ">50 a <65%", "65 a <80%", "80% ou mais"][int(cl[1])]
        )
        linhas.append(("classe", cl, leg, cor, (g.classe == cl).sum()))
    for k in CORTES:
        for j, leg in enumerate(obj["L"][k]):
            linhas.append(
                (
                    "pc_" + k,
                    j,
                    leg + "%",
                    obj["P"][k][j],
                    sum(obj["B"][k][i] == j for i in g.index),
                )
            )
    pd.DataFrame(
        linhas, columns=["campo", "classe", "legenda", "cor", "municipios"]
    ).to_csv(SAIDA / "legendas.csv", index=False, sep=";", encoding="utf-8-sig")
