"""Ponto de entrada da reprodução local e da atualização das fontes."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
import shapely
from fontes import SAIDA, extrair
from geografia import exportar_sig, hidrografia, malha, projetar
from html_mapa import gerar
from microdados import tabular
from tratamento import construir, exportar


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--atualizar",
        action="store_true",
        help="Refaz consultas ao IBGE, baixa amostras e recalcula os agregados",
    )
    p.add_argument(
        "--sem-pdf",
        action="store_true",
        help="Pula a geração do atlas e das figuras avulsas",
    )
    a = p.parse_args()
    if a.atualizar:
        extrair(True)
        tabular(True)
    obj = construir()
    exportar(obj)
    g = malha(obj)
    exportar_sig(g, obj)
    geom = projetar(g)
    terra = shapely.union_all(geom)
    mar = hidrografia(terra, a.atualizar)
    gerar(obj, g, geom, terra, mar)
    if not a.sem_pdf:
        from atlas import atlas

        atlas(obj, g, geom, terra, mar)
    print("Estudo gerado em", SAIDA)


if __name__ == "__main__":
    main()
