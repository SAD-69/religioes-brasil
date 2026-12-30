"""Extração das bases oficiais, com cache local e tentativas limitadas."""

import gzip
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parents[1]
DADOS = RAIZ / "dados"
SAIDA = RAIZ / "saidas"
CACHE = RAIZ / "cache"
API = "https://servicodados.ibge.gov.br/api/v3/"
FTP = "https://ftp.ibge.gov.br/Censos/"
MICRO = {
    "91.zip": FTP
    + "Censo_Demografico_1991/Microdados/Microdados_Censo_Demografico_1991_Amostra.zip",
    "RS.zip": FTP + "Censo_Demografico_2000/Microdados/RS.zip",
}
FONTES = {
    "malha": API
    + "malhas/estados/43?formato=application/vnd.geo%2Bjson&qualidade=maxima&intrarregiao=municipio&periodo=2022",
    "brasil": API
    + "malhas/paises/BR?formato=application/vnd.geo%2Bjson&qualidade=minima&intrarregiao=UF&periodo=2022",
}
CONSULTAS = {
    "base22": (9537, 2022, 140, "133[all]|2[6794]|58[95253]"),
    "base91": (139, 1991, 93, "58[0,1140,1141]|133[all]|2[0]|1[0]"),
    "base00": (2107, 2000, 140, "133[all]"),
    "base10": (2107, 2010, 140, "133[all]"),
    "det10": (
        2103,
        2010,
        93,
        "1[0]|2[0]|58[0,1140,1141]|133[100403,99741,100407,100409,100411,99745,2803,100430,2824,100423]",
    ),
}
for chave, (tab, ano, var, cat) in CONSULTAS.items():
    for nivel, local in [("uf", "N3[43]"), ("mun", "N6[N3[43]]")]:
        if chave == "base91" and nivel == "mun":
            continue
        FONTES[f"{chave}_{nivel}"] = (
            API
            + f"agregados/{tab}/periodos/{ano}/variaveis/{var}?localidades={local}&classificacao={cat}"
        )
for k in ["ocean", "lakes"]:
    FONTES[k] = (
        "https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_" + k + ".zip"
    )


def baixar(url, p, compactar=False):
    p.parent.mkdir(exist_ok=True, parents=True)
    tmp = p.with_suffix(".part")
    for i in range(3):
        try:
            with requests.get(url, timeout=(20, 120), stream=True) as r:
                r.raise_for_status()
                with (gzip.open if compactar else open)(tmp, "wb") as arq:
                    for bloco in r.iter_content(1024 * 1024):
                        arq.write(bloco)
            if compactar:
                with gzip.open(tmp) as arq:
                    if not json.load(arq):
                        raise ValueError("Resposta vazia")
            tmp.replace(p)
            print(p.name, p.stat().st_size, flush=True)
            return
        except (ValueError, OSError, requests.RequestException):
            if i == 2:
                raise
            time.sleep(3 * (i + 1))


def ler(k):
    with gzip.open(DADOS / (k + ".json.gz")) as f:
        return json.load(f)


def extrair(forcar=False):
    def consulta(k):
        compactar = k not in ("lakes", "ocean")
        destino = (DADOS / (k + ".json.gz")) if compactar else CACHE / (k + ".zip")
        if forcar or not destino.exists():
            baixar(FONTES[k], destino, compactar)

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(consulta, FONTES))


if __name__ == "__main__":
    extrair()
