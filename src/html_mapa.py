"""Gera um único HTML local sem bibliotecas remotas."""

import json
from pathlib import Path

import numpy as np
import shapely as sh
from fontes import SAIDA


def caminho(poly):
    return "".join(
        "M"
        + " ".join(
            f"{x:.2f},{y:.2f}"
            for x, y in (np.asarray(ring.coords) * [1, -1] + [451, 413])
        )
        + "Z"
        for v in sh.get_parts(poly)
        for ring in [v.exterior, *v.interiors]
    )


def gerar(obj, g, geom, terra, mar):
    raiz = Path(__file__).parent
    svg = ['<path d="' + caminho(mar) + '" fill="#dfedf2"/>']
    for cod, pol in zip(g.index, geom):
        svg.append(f'<path id="m{cod}" data-id="{cod}" d="{caminho(pol)}"/>')
    svg.append(
        '<path d="'
        + caminho(terra)
        + '" fill="none" stroke="#28455a" stroke-width="1" pointer-events="none"/>'
    )
    s = (raiz / "mapa.html").read_text(encoding="utf8")
    for k, arquivo in [("@@js", "painel.js"), ("@@css", "mapa.css")]:
        s = s.replace(k, (raiz / arquivo).read_text(encoding="utf8"))
    s = s.replace("@@svg", "".join(svg)).replace(
        "__DADOS__",
        json.dumps(
            obj, ensure_ascii=False, allow_nan=False, separators=(",", ":")
        ).replace("</", "<\\/"),
    )
    (SAIDA / "Mapa_religioes_RS.html").write_text(s, encoding="utf8")
