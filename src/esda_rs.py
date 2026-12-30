"""ESDA 001 do RS. Execute depois de gerar.py na raiz do projeto."""

import hashlib
import json
import platform
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from espacial import GRUPOS, ler_base, padronizar, quadrantes, vizinhancas
from fontes import DADOS, SAIDA

B = 49_999
B_CONTROLE = 499_999
SEMENTE = 2022
ALFA = 0.05
BASE = SAIDA / "religiao_rs_2022.gpkg"


def bilateral(observado, simulacoes):
    # Inclui empates mesmo quando a ordem das somas altera os últimos bits.
    empate = np.isclose(simulacoes, observado, atol=1e-14, rtol=1e-13)
    inferior = ((simulacoes < observado) | empate).sum(axis=0)
    superior = ((simulacoes > observado) | empate).sum(axis=0)
    p = 2 * (1 + np.minimum(inferior, superior)) / (len(simulacoes) + 1)
    return np.where(np.isfinite(observado), np.minimum(p, 1), np.nan)


def ajustar_bh(p):
    ordem = p.dropna().sort_values()
    bruto = ordem.to_numpy() * len(p) / np.arange(1, len(ordem) + 1)
    ajuste = np.minimum.accumulate(bruto[::-1])[::-1].clip(max=1)
    return pd.Series(ajuste, index=ordem.index).reindex(p.index)


def permutar_global(x, y, w, univariado, rng, b):
    # Cada aresta contribui nos dois sentidos, com pesos possivelmente distintos.
    i, j = np.nonzero(np.triu(w))
    peso = w[i, j] + w[j, i]
    coef = x @ w
    resultado = np.empty(b)
    for inicio in range(0, b, 512):
        bloco = resultado[inicio:inicio + 512]
        sorteios = rng.permuted(np.broadcast_to(y, (len(bloco), len(y))), axis=1)
        if univariado:
            bloco[:] = (sorteios[:, i] * sorteios[:, j] * peso).sum(axis=1)
        else:
            bloco[:] = (sorteios * coef).sum(axis=1)
    return resultado / len(x)


def amostrar_vizinhos(rng, n, focal, grau, b):
    # Rejeitar linhas com repetição é barato para graus de 1 a 14 entre 496 opções.
    amostra = rng.integers(n - 1, size=(b, grau))
    if grau > 1:
        pendentes = np.arange(b)
        while len(pendentes):
            ordenada = np.sort(amostra[pendentes], axis=1)
            repetida = (np.diff(ordenada, axis=1) == 0).any(axis=1)
            pendentes = pendentes[repetida]
            amostra[pendentes] = rng.integers(n - 1, size=(len(pendentes), grau))
    return amostra + (amostra >= focal)


def inferencia_local(z, redes, b, serie=2):
    valores = z.to_numpy()
    resultados = {nome: np.empty_like(valores) for nome in redes}
    graus = {nome: (w > 0).sum(axis=1).to_numpy() for nome, w in redes.items()}
    defasagens = {nome: (w @ z).to_numpy() for nome, w in redes.items()}
    for i, codigo in enumerate(z.index):
        rng = np.random.Generator(np.random.PCG64([SEMENTE, serie, int(codigo)]))
        maximo = max(grau[i] for grau in graus.values())
        indices = amostrar_vizinhos(rng, len(z), i, maximo, b)
        # Prefixos da mesma amostra permitem comparar redes e grupos.
        medias = {}
        for nome, grau in graus.items():
            k = grau[i]
            if k not in medias:
                medias[k] = valores[indices[:, :k]].mean(axis=1)
            observado = valores[i] * defasagens[nome][i]
            resultados[nome][i] = bilateral(observado, valores[i] * medias[k])
    return resultados


def analisar(g, pc, b=B, controle=B_CONTROLE):
    g = g.sort_index()
    x = pc.loc[g.index, GRUPOS]
    z = padronizar(x)
    redes = dict(vizinhancas(g))
    locais = []
    globais = []
    pares = [(k, k) for k in GRUPOS] + [("umb", "esp"), ("esp", "umb")]
    for nome, w in redes.items():
        lag = w @ z
        for ordem, (focal, entorno) in enumerate(pares):
            rng = np.random.Generator(np.random.PCG64([SEMENTE, 1, ordem]))
            observado = (z[focal] * lag[entorno]).mean()
            simulacoes = permutar_global(
                z[focal].to_numpy(), z[entorno].to_numpy(), w.to_numpy(),
                focal == entorno, rng, b
            )
            globais.append(dict(
                matriz=nome, hipotese="H1" if focal == entorno else "H3b",
                focal=focal, entorno=entorno, moran=observado,
                esperado=-1 / (len(g) - 1) if focal == entorno else 0,
                p=float(bilateral(observado, simulacoes)),
            ))
    globais = pd.DataFrame(globais)
    globais["p_ajustado"] = globais.groupby(["matriz", "hipotese"]).p.transform(ajustar_bh)

    probabilidades = inferencia_local(z, redes, b)
    # Controle pós-exploratório da família inteira que apresentou outliers.
    adicional = inferencia_local(z[["umb"]], redes, controle, serie=3)
    for nome, w in redes.items():
        lag = w @ z
        media = w @ x
        for j, grupo in enumerate(GRUPOS):
            t = g[["nome", "pop10"]].copy()
            t["matriz"] = nome
            t["grupo"] = grupo
            t["grau"] = (w > 0).sum(axis=1)
            t["percentual"] = x[grupo]
            t["media_vizinhos"] = media[grupo]
            t["i_local"] = z[grupo] * lag[grupo]
            t["p"] = probabilidades[nome][:, j]
            t["p_ajustado"] = ajustar_bh(t.p)
            t["quadrante"] = quadrantes(z[grupo], lag[grupo])
            t["classe"] = t.quadrante.mask(
                (t.p_ajustado > ALFA) & (t.quadrante != "eixo"), "sem evidência"
            )
            if grupo == "umb":
                t["p_controle"] = adicional[nome][:, 0]
                t["p_ajustado_controle"] = ajustar_bh(t.p_controle)
            locais.append(t.reset_index())
    return pd.concat(locais, ignore_index=True), globais


def associacao(pc):
    par = pc[["umb", "esp"]]
    positivos = par[par.gt(0).all(axis=1)]
    linhas = []
    for recorte, dados in [("todos", par), ("ambas positivas", positivos)]:
        linhas.append(dict(
            recorte=recorte, n=len(dados),
            zeros_simultaneos=dados.eq(0).all(axis=1).sum(),
            apenas_umb_zero=((dados.umb == 0) & (dados.esp > 0)).sum(),
            apenas_esp_zero=((dados.esp == 0) & (dados.umb > 0)).sum(),
            spearman=dados.rank(method="average").corr().loc["umb", "esp"],
        ))
    return pd.DataFrame(linhas)


def sensibilidade(locais):
    chave = ["grupo", "cd_mun"]
    q, r = [locais[locais.matriz == m].set_index(chave) for m in ("Queen", "Rook")]
    diferencas = pd.DataFrame({
        "mudou_sinal": np.sign(q.i_local) != np.sign(r.i_local),
        "mudou_quadrante": q.quadrante != r.quadrante,
        "mudou_decisao": (q.p_ajustado <= ALFA) != (r.p_ajustado <= ALFA),
        "mudou_classe": q.classe != r.classe,
    })
    return diferencas.groupby(level="grupo").sum().reset_index()


def metadados():
    insumos = [BASE, DADOS / "base22_mun.json.gz", DADOS / "malha.json.gz", DADOS / "aguas.wkb.gz"]
    return {
        "comandos": ["python gerar.py --sem-pdf", "python src/esda_rs.py"],
        "python": platform.python_version(),
        "versoes": {k: version(k) for k in (
            "numpy", "pandas", "geopandas", "shapely", "pyogrio", "pyproj", "reportlab"
        )},
        "sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in insumos},
        "permutacoes": B, "alfa_bh": ALFA, "semente": SEMENTE,
        "gerador": "PCG64, ordem crescente de cd_mun, mesmos sorteios em Queen e Rook",
        "global": "SeedSequence([semente, 1, índice a partir de 0])",
        "ordem_global": GRUPOS + ["umb x W esp", "esp x W umb"],
        "local": "SeedSequence([semente, 2, cd_mun]), mesmos sorteios nos sete grupos",
        "controle_umb": {
            "permutacoes": B_CONTROLE,
            "local": "SeedSequence([semente, 3, cd_mun]), ajuste BH nos 497 municípios por rede",
        },
        "protocolo": "specs/001-esda-rs.md",
    }


def main():
    from atlas_esda import gerar_atlas

    g, pc = ler_base(BASE)
    locais, globais = analisar(g, pc)
    tabelas = {
        "globais": globais, "locais": locais, "associacao": associacao(pc),
        "sensibilidade": sensibilidade(locais),
        "outliers": locais[locais.classe.isin(["AB", "BA"])],
    }
    destino = SAIDA / "esda"
    with TemporaryDirectory(dir=SAIDA) as pasta:
        tmp = Path(pasta)
        for nome, tabela in tabelas.items():
            tabela.to_csv(tmp / f"{nome}.csv", index=False, sep=";", decimal=",", encoding="utf-8-sig")
        (tmp / "execucao.json").write_text(
            json.dumps(metadados(), indent=2, ensure_ascii=False), encoding="utf8"
        )
        gerar_atlas(g, locais, globais, tmp / "Atlas_LISA_RS_2022.pdf")
        destino.mkdir(exist_ok=True)
        for arquivo in tmp.iterdir():
            arquivo.replace(destino / arquivo.name)
    print("Resultados em", destino)


if __name__ == "__main__":
    main()
