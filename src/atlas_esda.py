"""Mapas LISA e diagramas de associação entre grupos no Censo 2022."""

import numpy as np
import shapely as sh
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from atlas import AZUL, CINZA, H, LINHA, PALE, VERDE, W, Atlas, num
from espacial import GRUPOS, quadrantes
from geografia import hidrografia, projetar
from tratamento import ESTILO


CLASSES = {
    "AA": ("#b32937", "Alto–alto", "Agrupamento"),
    "BB": ("#2163a2", "Baixo–baixo", "Agrupamento"),
    "AB": ("#ffae57", "Alto–baixo", "Outlier"),
    "BA": ("#67cfca", "Baixo–alto", "Outlier"),
    "eixo": ("#c7adcf", "Sobre o eixo", ""),
    "sem evidência": ("#e5e8e7", "Sem evidência após ajuste", ""),
    "indisponível": ("#757981", "Indisponível", ""),
}


class AtlasEsda(Atlas):
    def __init__(self, g, locais, globais, destino):
        self.g = g
        self.geom = projetar(g)
        self.terra = sh.union_all(self.geom)
        self.mar = hidrografia(self.terra)
        self.locais = locais.set_index(["matriz", "grupo", "cd_mun"], verify_integrity=True)
        self.globais = globais.set_index(["matriz", "focal", "entorno"], verify_integrity=True)
        self.c = Canvas(str(destino), pagesize=(W, H), pageCompression=1)
        self.c.setTitle("Distribuição espacial das religiões no Rio Grande do Sul • 2022")
        self.c.setAuthor("Elaboração independente com dados do IBGE")

    def cabecalho(self, pagina, titulo, subtitulo):
        self.c.bookmarkPage(str(pagina))
        self.c.addOutlineEntry(titulo, str(pagina))
        self.box(0, 0, W, 5, VERDE)
        self.t(36, 29, "RIO GRANDE DO SUL    /    GEOGRAFIA DA RELIGIÃO", 10, "B", VERDE)
        self.t(W - 36, 29, f"CENSO 2022     /     {pagina:02d}  DE  08", 10, "B", VERDE, "right")
        self.t(35, 64, titulo, 28, "Times-Bold")
        self.t(36, 87, subtitulo, 11, "L", CINZA)

    def lisa(self, pagina, grupo):
        queen = self.locais.loc["Queen", grupo, :].loc[self.g.index]
        rook = self.locais.loc["Rook", grupo, :].loc[self.g.index]
        self.cabecalho(
            pagina,
            ESTILO["N"][grupo],
            "Moran local (LISA)   •   Participação do grupo na população de 10 anos ou mais em 497 municípios. Vizinhança Queen de primeira ordem.",
        )
        self.o = {
            "M": {classe: cor for classe, (cor, _, _) in CLASSES.items()},
            "D": queen[["classe"]].to_dict("index"),
        }
        self.mapa(39, 115)
        x = 778
        self.t(x, 129, "Município e entorno", 19, "Times-Bold")
        self.para(
            x, 151,
            "A primeira letra compara o município à média municipal "
            f"({num(queen.percentual.mean(), 3)}%). A segunda compara a média dos vizinhos à mesma referência.",
            370,
        )
        self.t(x, 204, "CLASSE", 9, "B", VERDE)
        self.t(x + 308, 204, "Queen", 9, "B", VERDE, "right")
        self.t(x + 368, 204, "Rook", 9, "B", VERDE, "right")
        for j, (classe, (cor, rotulo, tipo)) in enumerate(CLASSES.items()):
            y = 226 + j * 21
            self.box(x, y - 10, 19, 11, cor)
            if tipo:
                self.t(x + 28, y, classe, 10, "B")
                self.t(x + 56, y, rotulo, 10)
                self.t(x + 154, y, tipo, 9, "L", CINZA)
            else:
                self.t(x + 28, y, rotulo, 10)
            for dx, dados in [(308, queen), (368, rook)]:
                self.t(x + dx, y, dados.classe.eq(classe).sum(), 10, "B", AZUL, "right")

        self.box(x, 366, 376, 58, PALE)
        self.t(x + 9, 383, "I de Moran global", 10, "B")
        self.t(x + 9, 404, "p ajustado", 10)
        for dx, matriz in [(308, "Queen"), (368, "Rook")]:
            teste = self.globais.loc[matriz, grupo, grupo]
            self.t(x + dx, 383, num(teste.moran, 4), 10, "B", AZUL, "right")
            self.t(x + dx, 404, num(teste.p_ajustado, 5), 10, "L", AZUL, "right")

        self.t(x, 450, "Casos por classe", 17, "Times-Bold")
        self.t(x, 468, "Maior magnitude do Moran local em cada classe destacada.", 9, "L", CINZA)
        for j, classe in enumerate(["AA", "BB", "AB", "BA"]):
            y = 492 + j * 43
            self.box(x, y - 10, 5, 30, CLASSES[classe][0])
            self.t(x + 12, y, classe, 10, "B")
            casos = queen[queen.classe == classe]
            if casos.empty:
                self.t(x + 43, y, "Sem casos após ajuste", 10, "L", CINZA)
                continue
            codigo = casos.i_local.abs().idxmax()
            r = casos.loc[codigo]
            self.t(x + 43, y, f"{r.nome}  •  {codigo}", 10, "B")
            self.t(
                x + 43, y + 15,
                f"{num(r.percentual)}%   /   vizinhos {num(r.media_vizinhos)}%   /   10+ anos {num(r.pop10, 0)}",
                9, "L", CINZA,
            )

        self.box(x, 653, 376, 0.6, LINHA)
        mudancas = (queen.classe != rook.classe).sum()
        self.t(x, 673, f"Mudanças de classe com Rook  •  {mudancas}", 10, "B", VERDE)
        nota = "Queen inclui contatos por vértice. Rook exige uma fronteira linear. Ambas consideram apenas vizinhos no RS."
        if grupo == "umb":
            instaveis = queen[queen.classe.isin(["AB", "BA"]) & (queen.p_ajustado_controle > 0.05)]
            if not instaveis.empty:
                nomes = ", ".join(instaveis.nome)
                nota = f"Outlier sensível aos sorteios • {nomes}. Com 499.999 permutações, o p ajustado supera 5% em Queen."
        self.para(x, 692, nota, 372)
        self.para(
            x, 731,
            "Testes bilaterais com 49.999 permutações. Ajuste de Benjamini–Hochberg a 5% entre 497 testes locais por grupo e entre 7 testes globais, por matriz.",
            372,
        )
        self.footer(True)

    def dispersao(self, x, a, b, horizontal, vertical, media_grupo):
        largura, altura = 303, 251
        esquerda, base = x + 40, 430
        xmax, ymax = np.ceil(a.max()), np.ceil(b.max())
        self.t(esquerda, 157, vertical + " (%)", 10, "B", CINZA)
        for i in range(5):
            u = esquerda + largura * i / 4
            v = base - altura * i / 4
            self.box(esquerda, v, largura, 0.5, LINHA)
            self.box(u, base - altura, 0.5, altura, LINHA)
            self.t(u, base + 15, num(xmax * i / 4), 9, "L", CINZA, "center")
            self.t(esquerda - 5, v + 3, num(ymax * i / 4), 9, "L", CINZA, "right")
        self.t(esquerda + largura / 2, base + 36, horizontal + " (%)", 10, "B", CINZA, "center")
        self.c.saveState()
        u = esquerda + largura * a.mean() / xmax
        v = H - base + altura * media_grupo / ymax
        self.c.setStrokeColor(HexColor("#ac591b"))
        self.c.setLineWidth(0.8)
        self.c.setDash(3, 2)
        self.c.line(u, H - base, u, H - base + altura)
        self.c.line(esquerda, v, esquerda + largura, v)
        self.c.setFillColor(HexColor(VERDE))
        self.c.setFillAlpha(0.45)
        for u, v in zip(a, b):
            self.c.circle(esquerda + largura * u / xmax, H - base + altura * v / ymax, 2.3, stroke=0, fill=1)
        self.c.restoreState()

    def associacao(self):
        self.cabecalho(
            8, "Umbanda e Candomblé em relação ao espiritismo",
            "Cada ponto representa um município. As linhas tracejadas indicam a média municipal de cada grupo entre pessoas de 10 anos ou mais. A vizinhança segue o critério Queen.",
        )
        nomes = ESTILO["N"]
        par = self.g[["pc_umb", "pc_esp"]]
        self.t(36, 130, "No mesmo município", 17, "Times-Bold")
        self.dispersao(36, par.pc_umb, par.pc_esp, nomes["umb"], nomes["esp"], par.pc_esp.mean())
        positivos = par[par.gt(0).all(axis=1)]
        for y, dados, titulo in [(502, par, "Todos"), (549, positivos, "Ambos positivos")]:
            self.t(36, y, f"{titulo}   •   {len(dados)} municípios", 10, "B")
            self.t(36, y + 18, "Spearman   " + num(dados.rank().corr().iloc[0, 1], 4), 11, "B", VERDE)
        self.para(
            36, 603,
            f"Em {par.eq(0).all(axis=1).sum()} municípios, ambas as estimativas são zero. "
            "Uma estimativa zero pode refletir a amostragem. O recorte positivo seleciona municípios com presença estimada dos dois grupos.",
            341,
        )
        for x, focal, entorno in [(414, "umb", "esp"), (792, "esp", "umb")]:
            a, b = par["pc_" + focal], par["pc_" + entorno]
            viz = self.locais.loc["Queen", entorno, :].loc[par.index].media_vizinhos
            self.t(x, 130, nomes[focal] + " no município", 17, "Times-Bold")
            self.dispersao(x, a, viz, nomes[focal], nomes[entorno] + " nos vizinhos", b.mean())
            teste = self.globais.loc["Queen", focal, entorno]
            self.t(x, 502, f"Moran bivariado   {num(teste.moran, 4)}", 11, "B", VERDE)
            self.t(x + 343, 502, f"p ajustado   {num(teste.p_ajustado, 5)}", 10, "B", AZUL, "right")
            za = (a - a.mean()) / a.std(ddof=0)
            zb = (viz - b.mean()) / b.std(ddof=0)
            produto = za * zb
            assert np.isclose(produto.mean(), teste.moran)
            self.linha(535, [x, x + 190, x + 343], ["Quadrante", "Municípios", "Contribuição"], True)
            quadrante = quadrantes(za, zb)
            for j, classe in enumerate(["AA", "BB", "AB", "BA"]):
                mascara = quadrante == classe
                self.linha(
                    561 + j * 24, [x, x + 190, x + 343],
                    [CLASSES[classe][1], mascara.sum(), num(produto[mascara].sum() / len(par), 4)],
                )
        self.box(36, 673, W - 72, 0.8, VERDE)
        self.t(36, 701, "Como interpretar a associação", 17, "Times-Bold")
        self.para(
            36, 725,
            "As contribuições dos quadrantes somam o Moran bivariado antes do arredondamento. Os quadrantes são descritivos. O teste global mantém o grupo focal e permuta o outro mapa 49.999 vezes, com ajuste de Benjamini–Hochberg nas duas direções. A permutação desfaz a estrutura espacial do segundo mapa. A associação pode refletir a concentração urbana ou a autocorrelação de cada grupo. A escala municipal impede identificar dupla pertença individual ou influência causal.",
            W - 80, 11,
        )
        self.box(36, 790, W - 72, 0.8, VERDE)
        self.t(36, 808, "IBGE • Censo 2022, resultados preliminares da amostra, SIDRA 9537.", 9, "B", CINZA)
        self.t(W - 36, 808, "ELABORAÇÃO INDEPENDENTE", 8, "B", VERDE, "right")
        self.c.showPage()


def gerar_atlas(g, locais, globais, destino):
    atlas = AtlasEsda(g, locais, globais, destino)
    for pagina, grupo in enumerate(GRUPOS, 1):
        atlas.lisa(pagina, grupo)
    atlas.associacao()
    atlas.c.save()
