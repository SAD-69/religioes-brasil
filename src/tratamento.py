"""Harmonização para 10+ anos. Nunca preenche um município com dados de outro recorte."""

import json
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path

import pandas as pd
from fontes import SAIDA, ler

ESTILO = json.loads(Path(__file__).with_name("estilo.json").read_text(encoding="utf8"))
GERAL = ["cat", "eva", "sem", "umb", "esp", "rest", "nod"]
RAMOS = ["missao", "pent", "evout"]
DENOM = ["lut", "bat", "adv", "ass", "quad", "univ", "ort", "br", "tj", "sud"]
GRUPOS = ["cat", "eva", "esp", "umb", "ind", "out", "sem"]
CORTES = {
    "cat": [40, 50, 65, 80, 90],
    "eva": [10, 20, 30, 40, 50],
    "esp": [0, 0.5, 1, 2, 5],
    "umb": [0, 0.5, 1, 2, 5],
    "sem": [1, 2, 5, 10, 20],
    "out": [0, 0.5, 1, 2, 5],
    "ind": [0, 0.1, 0.25, 0.5, 1],
    "nod": [0, 0.05, 0.1, 0.2, 0.4],
}


def sidra(arq):
    dados = defaultdict(dict)
    for item in ler(arq)[0]["resultados"]:
        cls = {
            int(v["id"]): int(next(iter(v["categoria"])))
            for v in item["classificacoes"]
        }
        k = cls[133]
        for s in item["series"]:
            cod = s["localidade"]["id"]
            v = next(iter(s["serie"].values()))
            if v == "...":
                continue
            n = 0 if v == "-" else int(v)
            if cls.get(58) in (1140, 1141):
                n = -n
            d = dados[cod]
            d[k] = d.get(k, 0) + n
            d["nome"] = s["localidade"]["nome"].removesuffix(" - RS")
    return dict(dados)


def micro(t):
    def soma(lo, hi=None):
        return round(sum(v for k, v in t.items() if lo <= int(k) <= (hi or lo)))

    return soma


def ano91(t, uf=None):
    s = micro(t)
    if uf:
        m = uf
        pop = m[0]
        cat = m[2800]
        sem = m[2836]
        esp = m[2826]
        umb = m[2827]
        nod = m[2837]
        div = [m[2804], m[2812], m[2821]]
    else:
        pop = round(sum(t.values()))
        cat = s(11)
        sem = s(0)
        esp = s(61)
        umb = s(62, 63)
        nod = s(85) + s(89) + s(99)
        div = [s(21, 30), s(31, 45), s(49) + s(86)]
    d = dict(pop10=pop, cat=cat, eva=sum(div), sem=sem, esp=esp, umb=umb, nod=nod)
    d.update(zip(RAMOS, div))
    d.update(zip(DENOM, map(s, [21, 24, 26, 31, 34, 35, 13, 12, 52, 51])))
    return d


def ano00_10(m, det, ano):
    if ano == 2000:
        s = micro(det)
        div = [s(210, 289), s(310, 489), s(300) + s(490, 499)]
        eva = sum(m[i] for i in [95264, 95265, 95266])
        den = [s(i, i + 9) for i in [210, 240, 260, 310, 340, 350]] + [
            s(130),
            s(120),
            s(520, 529),
            s(510, 519),
        ]
    else:
        div = [m[i] for i in [95264, 95265, 121096]]
        eva = m[95277]
        den = [
            det[i]
            for i in [
                100403,
                99741,
                100407,
                100409,
                100411,
                99745,
                2803,
                100430,
                2824,
                100423,
            ]
        ]
    d = dict(
        pop10=m[0],
        cat=m[95263],
        eva=eva,
        sem=m[2836],
        esp=m[2826],
        umb=m[2827],
        nod=m[2837] + m.get(12890, 0),
    )
    d.update(zip(RAMOS, div))
    d.update(zip(DENOM, den))
    return d


def ano22(m):
    d = dict(
        zip(
            ["pop10", *GRUPOS, "ns", "sd"],
            [
                m[i]
                for i in [
                    95278,
                    95263,
                    95277,
                    2826,
                    2827,
                    95274,
                    95275,
                    2836,
                    12890,
                    2837,
                ]
            ],
        )
    )
    d["nod"] = d["ns"] + d["sd"]
    d["nome"] = m["nome"]
    k, l = sorted(GRUPOS, key=d.get, reverse=True)[:2]
    d["primeiro"] = k
    d["vant_pp"] = 100 * (d[k] - d[l]) / d["pop10"]
    v = 100 * d[k] / d["pop10"]
    d["pc_lider"] = v
    d["classe"] = {"cat": "C", "eva": "E", "sem": "S"}[k] + str(
        0 if v <= 50 else 1 if v < 65 else 2 if v < 80 else 3
    )
    return d


def construir():
    bases = {
        k: sidra(k + "_uf") | sidra(k + "_mun")
        for k in ["base22", "base00", "base10", "det10"]
    }
    micro91 = ler("micro91")
    micro00 = ler("micro00")
    uf91 = sidra("base91_uf")["43"]
    hist = {}
    atual = {}
    classes = {k: {} for k in CORTES}
    for cd, m in bases["base22"].items():
        d = atual[cd] = ano22(m)
        for k, cortes in CORTES.items():
            classes[k][cd] = (
                bisect_right(cortes, 100 * d[k] / d["pop10"]) if d[k] else 0
            )
        h = hist[cd] = {}
        if cd[:6] in micro91:
            h[1991] = ano91(micro91[cd[:6]], uf91 if cd == "43" else None)
        if cd in bases["base00"]:
            h[2000] = ano00_10(bases["base00"][cd], micro00[cd], 2000)
        if cd in bases["base10"]:
            h[2010] = ano00_10(bases["base10"][cd], bases["det10"][cd], 2010)
        h[2022] = {k: d[k] for k in ["pop10", *GERAL] if k != "rest"}
        for ano, r in h.items():
            r["rest"] = (
                d["ind"] + d["out"]
                if ano == 2022
                else max(0, r["pop10"] - sum(r[k] for k in GERAL if k != "rest"))
            )
            assert min(r.values()) >= 0, (cd, ano, r)
            assert abs(sum(r[k] for k in GERAL) - r["pop10"]) <= 3
            if ano < 2022:
                assert abs(sum(r[k] for k in RAMOS) - r["eva"]) <= 4, (cd, ano, r)
    uf = atual.pop("43")
    assert len(atual) == 497
    return dict(D=atual, U=uf, H=hist, B=classes, **ESTILO)


def exportar(obj):
    SAIDA.mkdir(exist_ok=True)
    linhas = []
    for cd, h in obj["H"].items():
        n = obj["U"]["nome"] if cd == "43" else obj["D"][cd]["nome"]
        for ano, r in h.items():
            for k, v in r.items():
                linhas.append(
                    (
                        cd,
                        n,
                        ano,
                        k,
                        ESTILO["N"][k],
                        v,
                        100 * v / r["pop10"],
                        100 * v / r["eva"] if k in RAMOS and r["eva"] else None,
                    )
                )
    df = pd.DataFrame(
        linhas,
        columns=[
            "cd_ibge",
            "nome",
            "ano",
            "id",
            "grupo",
            "pessoas",
            "pc_pop10",
            "pc_entre_evangelicos",
        ],
    )
    df.to_csv(
        SAIDA / "serie_historica.csv",
        index=False,
        sep=";",
        decimal=",",
        encoding="utf-8-sig",
        float_format="%.7f",
    )


if __name__ == "__main__":
    exportar(construir())
