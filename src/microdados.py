"""Tabulação do RS sem gravar registros individuais nas saídas."""

import gzip
import json
import struct
import zipfile
import zlib
from collections import defaultdict

from fontes import CACHE, DADOS, MICRO, baixar


def dbf91(final="CD91AMOUP43.DBF"):
    import inflate64

    path = CACHE / "91.zip"
    with zipfile.ZipFile(path) as arq:
        item = next(x for x in arq.infolist() if x.filename.endswith(final))
    with path.open("rb") as arq:
        arq.seek(item.header_offset)
        cab = arq.read(30)
        arq.seek(sum(struct.unpack_from("<HH", cab, 26)), 1)
        assert item.compress_type == 9
        dec = inflate64.Inflater()
        left = item.compress_size
        crc = 0
        while left:
            chunk = arq.read(min(left, 1024 * 1024))
            if not chunk:
                raise EOFError("ZIP incompleto")
            left -= len(chunk)
            b = dec.inflate(chunk)
            crc = zlib.crc32(b, crc)
            yield b
        if crc != item.CRC:
            raise ValueError("CRC inválido no DBF de 1991")


def pessoas91():
    blocos = dbf91()
    data = next(blocos)
    n, h, w = struct.unpack_from("<IHH", data, 4)
    campos = {}
    pos = 1
    for i in range(32, h - 1, 32):
        nome = data[i : i + 11].rstrip(b"\0").decode()
        campos[nome] = slice(pos, pos + data[i + 16])
        pos += data[i + 16]
    idade, rel, peso, mun = (
        campos[k] for k in ["IDADEANO", "RELIGIAO", "PESO", "MUNICNUM"]
    )
    data = data[h:]
    cont = 0
    while True:
        end = len(data) // w * w
        for i in range(0, end, w):
            linha = data[i : i + w]
            cont += 1
            if linha[0] == 32 and int(linha[idade].strip() or 0) >= 10:
                yield (
                    "43" + linha[mun].decode().strip().zfill(4),
                    int(linha[rel]),
                    float(linha[peso]),
                )
        bloco = next(blocos, None)
        if bloco is None:
            break
        data = data[end:] + bloco
    assert n == cont


def pessoas00():
    with zipfile.ZipFile(CACHE / "RS.zip").open("RS/PES43.txt") as arq:
        for linha in arq:
            if int(linha[78:81]) >= 10:
                yield (
                    linha[11:18].decode(),
                    int(linha[88:91]),
                    int(linha[334:345]) / 1e8,
                )


def tabular(forcar=False):
    for ano, arquivo, func in [
        ("91", "91.zip", pessoas91),
        ("00", "RS.zip", pessoas00),
    ]:
        dest = DADOS / f"micro{ano}.json.gz"
        if not forcar and dest.exists():
            continue
        if forcar or not (CACHE / arquivo).exists():
            baixar(MICRO[arquivo], CACHE / arquivo)
        grupos = defaultdict(lambda: defaultdict(float))
        for cd, cod, w in func():
            grupos["43"][cod] += w
            grupos[cd][cod] += w
        print(ano, len(grupos) - 1, sum(grupos["43"].values()))
        with gzip.open(dest, "wt", encoding="utf8") as out:
            json.dump(grupos, out)


if __name__ == "__main__":
    tabular()
