"""Atlas vetorial A3 e figuras PNG. Coordenadas de página em pontos, origem superior."""

from pathlib import Path

import geopandas as gp
import numpy as np
import pypdfium2 as pdfium
import reportlab
import shapely as sh
from fontes import SAIDA, ler
from geografia import xy
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from tratamento import GERAL, RAMOS

W, H = landscape(A3)
AZUL = "#152e40"
CINZA = "#475f6b"
VERDE = "#006e69"
PALE = "#edf5f4"
LINHA = "#cad8dd"
for fonte, arquivo in [("L", "Vera.ttf"), ("B", "VeraBd.ttf")]:
    pdfmetrics.registerFont(
        TTFont(fonte, str(Path(reportlab.__file__).parent / "fonts" / arquivo))
    )


def num(v, d=2):
    return f"{v:,.{d}f}".replace(",", "_").replace(".", ",").replace("_", ".")


class Atlas:
    def __init__(self, obj, g, geom, terra, mar):
        self.o = obj
        self.g = g
        self.geom = geom
        self.terra = terra
        self.mar = mar
        self.n = obj["N"]
        self.cor = obj["C"] | dict(missao="#176375", pent="#f1a553", evout="#c4d2d8")
        self.c = Canvas(
            str(SAIDA / "Atlas_religioes_RS.pdf"), pagesize=(W, H), pageCompression=1
        )
        self.c.setTitle("Religiões no Rio Grande do Sul • 1991–2022")
        self.c.setAuthor("Elaboração independente com dados do IBGE")

    def t(self, x, y, s, z=10, f="L", color=AZUL, align="left", rot=0, halo=False):
        c = self.c
        s = str(s)
        c.saveState()
        c.translate(x, H - y)
        c.rotate(rot)
        dx = -pdfmetrics.stringWidth(s, f, z) * dict(left=0, right=1, center=0.5)[align]
        c.setFillColor(HexColor(color))
        c.setFont(f, z)
        if halo:
            c.setLineJoin(1)
            c.setStrokeColor(HexColor("#ffffff"))
            c.setLineWidth(2.3)
            c.drawString(dx, 0, s, mode=1)
        c.drawString(dx, 0, s)
        c.restoreState()

    def para(self, x, y, s, w, z=10):
        for l in simpleSplit(s, "L", z, w):
            self.t(x, y, l, z, "L", CINZA)
            y += z * 1.55
        return y

    def box(self, x, y, w, h, fill=None, border=None):
        if fill:
            self.c.setFillColor(HexColor(fill))
        if border:
            self.c.setLineWidth(0.5)
            self.c.setStrokeColor(HexColor(border))
        self.c.rect(x, H - y - h, w, h, fill=bool(fill), stroke=bool(border))

    def header(self, i, title, subtitle):
        self.c.bookmarkPage(str(i))
        self.c.addOutlineEntry(title, str(i))
        self.box(0, 0, W, 5, VERDE)
        self.t(
            36, 29, "RIO GRANDE DO SUL    /    GEOGRAFIA DA RELIGIÃO", 10, "B", VERDE
        )
        self.t(
            W - 36,
            29,
            f"CENSOS   1991–2022     /     {i:02d}  DE  08",
            10,
            "B",
            VERDE,
            "right",
        )
        self.t(35, 64, title, 28, "Times-Bold")
        self.t(36, 87, subtitle, 11, "L", CINZA)

    def footer(self, mapa=False):
        self.box(36, 790, W - 72, 0.8, VERDE)
        self.t(
            36,
            808,
            "IBGE • Censo 2022, resultados preliminares da amostra, SIDRA 9537. API de Malhas v3, municípios da UF 43, 2022. Águas externas de contexto • Natural Earth."
            if mapa
            else "IBGE • Censos Demográficos. SIDRA 139, 2103, 2107 e 9537. Microdados de 1991 e 2000. Nota metodológica 06/2026.",
            9,
            "B",
            CINZA,
        )
        self.t(
            36,
            824,
            "SIRGAS 2000 • Albers equivalente, paralelos 28° e 33° S, origem 30,5° S e 53,5° O. Escala na impressão A3 a 100%."
            if mapa
            else "Valores estimados para pessoas de 10 anos ou mais. Pequenas diferenças de soma podem decorrer de arredondamento.",
            9,
            "L",
            CINZA,
        )
        self.t(W - 36, 824, "ELABORAÇÃO INDEPENDENTE", 8, "B", VERDE, "right")
        self.c.showPage()

    def pol(self, geom, fn, cor, linha=None, lw=0.3):
        c = self.c
        p = c.beginPath()
        for poly in sh.get_parts(geom):
            for ring in [poly.exterior, *poly.interiors]:
                a = fn(np.asarray(ring.coords))
                a[:, 1] = H - a[:, 1]
                a = a.round(2)
                p.moveTo(*a[0])
                for u, v in a[1:]:
                    p.lineTo(u, v)
                p.close()
        if cor:
            c.setFillColor(HexColor(cor))
        if linha:
            c.setStrokeColor(HexColor(linha))
            c.setLineWidth(lw)
        c.drawPath(p, stroke=bool(linha), fill=bool(cor), fillMode=0)

    def mapa(self, x, y, tema=None):
        o = self.o
        c = self.c
        grande = tema is None
        escala = 3500000 if grande else 4600000
        sc = 72 / 25.4 * 1e6 / escala
        w, h = 880 * sc, 808 * sc

        def fn(a):
            return (a - [-451, 413]) * [sc, -sc] + [x, y]

        self.box(x, y, w, h, "#f6f5ef")
        c.saveState()
        p = c.beginPath()
        p.rect(x, H - y - h, w, h)
        c.clipPath(p, stroke=0)
        self.pol(self.mar, fn, "#dfedf2")
        for cod, poly in zip(self.g.index, self.geom):
            cor = (
                o["M"][o["D"][cod]["classe"]]
                if grande
                else o["P"][tema][o["B"][tema][cod]]
            )
            self.pol(poly, fn, cor, "#536675")
        self.pol(self.terra, fn, None, AZUL, 0.65)
        c.saveState()
        c.setLineWidth(0.45)
        c.setStrokeColor(HexColor(CINZA))
        c.setDash(2, 3)
        c.setStrokeAlpha(0.5)
        for lon in [-57, -55, -53, -51]:
            pts = fn(np.array([xy(lon, v) for v in np.arange(-35, -25, 0.2)]))
            for (u, v), (a, b) in zip(pts, pts[1:]):
                c.line(u, H - v, a, H - b)
        for lat in [-33, -31, -29, -27]:
            pts = fn(np.array([xy(v, lat) for v in np.arange(-60, -46, 0.2)]))
            for (u, v), (a, b) in zip(pts, pts[1:]):
                c.line(u, H - v, a, H - b)
        c.restoreState()
        for u, v, label, ang in [
            (-303, 240, "ARGENTINA", 28),
            (-230, -208, "URUGUAI", -20),
            (255, 319, "SANTA CATARINA", 0),
            (300, -200, "OCEANO ATLÂNTICO", 50),
        ]:
            self.t(*fn(np.array([u, v])), label, 9, "B", "#70838a", "center", ang)
        cidades = [
            "Uruguaiana",
            "Santa Maria",
            "Porto Alegre",
            "Caxias do Sul",
            "Passo Fundo",
            "Pelotas",
            "Bagé",
            "Santa Rosa",
        ]
        if grande:
            cidades += [
                "Chuí",
                "Pedro Osório",
                "Montauri",
                "Arroio do Padre",
                "Alegrete",
                "Ijuí",
                "São Borja",
                "Erechim",
                "Rio Grande",
                "Osório",
                "Santa Cruz do Sul",
                "Vacaria",
            ]
        for nome, poly in zip(self.g.nome, self.geom):
            if nome not in cidades:
                continue
            u, v = fn(
                np.array(
                    max(sh.get_parts(poly), key=lambda p: p.area)
                    .representative_point()
                    .coords[0]
                )
            )
            dx, dy = {
                "Chuí": (-26, -4),
                "Pedro Osório": (-32, 12),
                "Arroio do Padre": (-40, -12),
                "Montauri": (12, -11),
                "Osório": (16, -7),
            }.get(nome, (0, 13))
            c.setStrokeColor(HexColor("#ffffff"))
            c.setFillColor(HexColor(AZUL))
            c.setLineWidth(0.9)
            if dx:
                c.line(u, H - v, u + dx, H - v - dy + 4)
            c.circle(u, H - v, 2, fill=1)
            self.t(
                u + dx,
                v + dy,
                nome,
                8.5 if grande else 7.5,
                "B" if nome == "Porto Alegre" else "L",
                AZUL,
                "center",
                0,
                True,
            )
        if grande:
            br = gp.GeoDataFrame.from_features(
                ler("brasil")["features"], crs=4674
            ).to_crs(5880)
            a, b, d, e = br.total_bounds
            for pol, cod in zip(br.geometry, br.codarea):
                self.pol(
                    pol,
                    lambda p: (
                        (p - [a, e]) * [90 / (d - a), -90 / (d - a)] + [x + 14, y + 17]
                    ),
                    VERDE if cod == "43" else "#cdd9da",
                    "#ffffff",
                )
            self.t(x + 77, y + 99, "BRASIL", 8, "B", CINZA)
        self.t(x + w - 25, y + 25, "N", 10, "B", AZUL, "center")
        nx, ny = x + w - 25, y + 30
        self.pol(
            sh.Polygon([(nx, ny), (nx - 5, ny + 17), (nx, ny + 13), (nx + 5, ny + 17)]),
            lambda a: a.copy(),
            AZUL,
        )
        u = x + 21
        v = y + h - 32
        for i in range(4):
            self.box(
                u + 50 * i * sc, v, 50 * sc, 4, AZUL if i % 2 == 0 else "#ffffff", AZUL
            )
        for i in [0, 1, 2, 4]:
            self.t(
                u + 50 * i * sc,
                v - 4,
                str(i * 50) + (" km" if i == 4 else ""),
                8,
                "L",
                AZUL,
                "center",
            )
        self.t(u, v + 18, "1 : " + num(escala, 0), 8, "B")
        c.restoreState()
        self.box(x, y, w, h, None, CINZA)
        for lon in [-57, -55, -53, -51]:
            self.t(fn(xy(lon, -26.7))[0], y - 4, f"{-lon}° O", 8, "L", CINZA, "center")
        for lat in [-33, -31, -29, -27]:
            self.t(
                x - 5, fn(xy(-58.15, lat))[1], f"{-lat}° S", 8, "L", CINZA, "center", 90
            )

    def inicio(self):
        self.header(
            1,
            "Religião predominante por município",
            "Censo 2022   •   A cor indica o grupo mais declarado e o tom indica a parcela da população municipal de 10 anos ou mais.",
        )
        self.mapa(39, 115)
        x = 780
        self.t(x, 135, "O grupo mais declarado", 19, "Times-Bold")
        self.t(x, 161, "Municípios por participação do grupo líder", 10, "L", CINZA)
        for dx, s in [
            (0, "Participação"),
            (146, "Católica romana"),
            (272, "Evangélicas"),
        ]:
            self.t(x + dx, 193, s, 10, "B")
        for j, s in enumerate(["Até 50%", "> 50 a < 65%", "65 a < 80%", "80% ou mais"]):
            y = 222 + 27 * j
            self.box(x, y - 18, 360, 0.5, LINHA)
            self.t(x, y, s)
            for dx, k in [(148, "C"), (274, "E")]:
                cl = k + str(j)
                self.box(x + dx, y - 10, 27, 11, self.o["M"][cl])
                self.t(
                    x + dx + 68, y, (self.g.classe == cl).sum(), 11, "B", AZUL, "right"
                )
        self.box(x, 322, 360, 30, PALE)
        self.t(x + 5, 341, "Total", 11, "B")
        for dx, k in [(216, "cat"), (342, "eva")]:
            self.t(x + dx, 341, (self.g.primeiro == k).sum(), 11, "B", AZUL, "right")
        self.box(x, 372, 15, 13, self.o["M"]["S0"])
        self.t(x + 23, 383, "Sem religião em primeiro lugar", 11, "B")
        self.para(
            x,
            406,
            " e ".join(self.g[self.g.primeiro == "sem"].nome)
            + ". Em "
            + str((self.g.pc_lider <= 50).sum())
            + " municípios, nenhum grupo superou 50%. As posições são estimativas amostrais.",
            360,
        )
        self.t(x, 490, "Composição da população do RS", 18, "Times-Bold")
        u = self.o["U"]
        self.t(
            x, 513, num(u["pop10"], 0) + " pessoas de 10 anos ou mais", 10, "B", CINZA
        )
        for j, k in enumerate(sorted(self.o["K"], key=u.get, reverse=True)):
            y = 548 + j * 28
            v = u[k] / u["pop10"] * 100
            self.t(x, y, self.n[k], 9.5)
            self.box(x + 163, y - 9, 134, 8, "#eff3f3")
            self.box(x + 163, y - 9, 134 * v / 65, 8, self.cor[k])
            self.t(x + 362, y, num(v) + "%", 10, "B", AZUL, "right")
        self.footer(True)

    def temas(self, i, title, pair):
        self.header(
            i,
            title,
            "Censo 2022   •   Percentual da população municipal de 10 anos ou mais. Os números abaixo das faixas indicam a quantidade de municípios.",
        )
        for x, k in zip([39, 611], pair):
            self.t(x, 129, self.n[k], 18, "Times-Bold")
            u = self.o["U"]
            self.t(
                x + 539,
                129,
                "RS    " + num(u[k] / u["pop10"] * 100) + "%",
                11,
                "B",
                self.cor[k],
                "right",
            )
            self.mapa(x, 152, k)
            for j, leg in enumerate(self.o["L"][k]):
                xx = x + j * 90.4
                self.box(xx, 665, 89, 13, self.o["P"][k][j])
                self.t(xx + 44, 694, leg + "%", 9, "B", AZUL, "center")
                self.t(
                    xx + 44,
                    710,
                    sum(self.o["B"][k][v] == j for v in self.g.index),
                    9,
                    "L",
                    CINZA,
                    "center",
                )
            self.t(x, 737, "MAIORES PERCENTUAIS ESTIMADOS", 9, "B", VERDE)
            self.para(
                x,
                755,
                "   •   ".join(
                    self.g.loc[id, "nome"] + "  " + num(v) + "%"
                    for id, v in self.g["pc_" + k].nlargest(3).items()
                ),
                540,
            )
        self.footer(True)

    def linha(self, y, xx, vals, bold=False):
        for i, (x, s) in enumerate(zip(xx, vals)):
            self.t(x, y, s, 10.6, "B" if bold else "L", AZUL, "right" if i else "left")

    def historico(self, sub=False):
        hist = self.o["H"]["43"]
        anos = list(hist)[:3] if sub else list(hist)
        keys = RAMOS if sub else GERAL
        self.header(
            3 if sub else 2,
            "Vertentes cristãs e denominações"
            if sub
            else "Quatro censos, uma mesma faixa etária",
            "Rio Grande do Sul   •   "
            + (
                "Barras em % do total evangélico. A tabela usa todas as pessoas de 10 anos ou mais."
                if sub
                else "Participação de cada grupo no total estadual de pessoas de 10 anos ou mais."
            ),
        )
        x = 104
        w = 1040
        if sub:
            for j, k in enumerate(keys):
                self.box(104 + j * 339, 116, 12, 12, self.cor[k])
                self.t(124 + j * 339, 126, self.n[k], 11, "B")
        for i, ano in enumerate(anos):
            xx = x
            y = (148 if sub else 129) + 48 * i
            r = hist[ano]
            self.t(x - 16, y + 22, ano, 13, "B", AZUL, "right")
            for k in keys:
                v = r[k] / r["eva" if sub else "pop10"]
                ww = w * v
                self.box(xx, y, ww, 34, self.cor[k])
                if ww > 39:
                    self.t(
                        xx + ww / 2,
                        y + 21,
                        num(v * 100, 1) + "%",
                        10,
                        "B",
                        AZUL if k in ["eva", "pent", "evout"] else "#ffffff",
                        "center",
                    )
                xx += ww
        if sub:
            xx = [55, 454, 545, 720, 811, 986, 1077, 1146]
            self.linha(
                320,
                xx,
                [
                    "Grupo ou denominação",
                    "1991 • pessoas",
                    "% RS",
                    "2000 • pessoas",
                    "% RS",
                    "2010 • pessoas",
                    "% RS",
                    "2022",
                ],
                True,
            )
            for j, k in enumerate(
                [
                    "missao",
                    "lut",
                    "bat",
                    "adv",
                    "pent",
                    "ass",
                    "quad",
                    "univ",
                    "evout",
                    "ort",
                    "br",
                    "tj",
                    "sud",
                ]
            ):
                y = 350 + j * 26 + (9 if j >= 9 else 0)
                vs = [self.n[k]]
                if k in RAMOS:
                    self.box(36, y - 18, 1117, 25, PALE)
                    self.box(36, y - 18, 6, 25, self.cor[k])
                else:
                    self.box(36, y - 18, 1117, 0.5, LINHA)
                for ano in anos:
                    r = hist[ano]
                    vs += [num(r[k], 0), num(100 * r[k] / r["pop10"], 3)]
                self.linha(
                    y,
                    [xx[0] + (18 if j < 9 and k not in RAMOS else 0), *xx[1:]],
                    vs + ["n.d."],
                    k in RAMOS,
                )
            self.para(
                36,
                715,
                "As denominações recuadas estão incluídas nos subtotais. A Universal é uma denominação selecionada, sem representar todo o segmento neopentecostal. A categoria Católica Ortodoxa segue o recorte censitário.",
                1110,
                11,
            )
            self.para(
                36,
                758,
                "n.d. indica ausência de abertura na tabela pública de 2022. O IBGE considera as subdivisões evangélicas dos microdados de acesso controlado incompatíveis com 2010.",
                1110,
                10,
            )
        else:
            xx = [60, 410, 550, 690, 830, 986, 1140]
            self.t(36, 365, "Distribuição estadual (%)", 19, "Times-Bold")
            self.linha(
                401, xx, ["Grupo", *anos, "2010–22 (p.p.)", "1991–22 (p.p.)"], True
            )
            for j, k in enumerate(keys):
                y = 437 + j * 32
                self.box(36, y - 21, 1117, 0.5, LINHA)
                self.box(38, y - 10, 12, 11, self.cor[k])
                v = [100 * hist[a][k] / hist[a]["pop10"] for a in anos]
                self.linha(
                    y,
                    xx,
                    [
                        self.n[k],
                        *map(num, v),
                        *[
                            ("+" if v[-1] > v[i] else "") + num(v[-1] - v[i])
                            for i in [2, 0]
                        ],
                    ],
                )
            self.box(36, 648, 1117, 34, PALE)
            self.linha(
                670,
                xx,
                [
                    "Total de pessoas",
                    *[num(hist[a]["pop10"], 0) for a in anos],
                    "—",
                    "—",
                ],
                True,
            )
            self.para(
                36,
                718,
                "Os percentuais consideram a população de 10 anos ou mais nos quatro censos. A categoria Demais religiosidades inclui tradições indígenas e outras vertentes cristãs. A composição desse grupo varia entre censos.",
                1095,
                11,
            )
        self.footer()

    def metodo(self):
        self.header(
            8,
            "Municípios e critérios de comparação",
            "Municípios em que a categoria católica romana não ficou em primeiro lugar em 2022. Vantagem em pontos percentuais sobre o segundo grupo.",
        )
        xx = [41, 307, 399, 495, 580]
        self.linha(
            130,
            xx,
            ["Município", "Católica (%)", "Evang. (%)", "Sem rel. (%)", "Vantagem"],
            True,
        )
        for j, (_, r) in enumerate(
            self.g[self.g.primeiro != "cat"]
            .sort_values(["primeiro", "pc_lider"], ascending=[True, False])
            .iterrows()
        ):
            y = 158 + j * 21
            if j % 2 == 0:
                self.box(36, y - 14, 550, 20, PALE)
            self.box(36, y - 14, 3, 20, self.cor[r.primeiro])
            self.linha(
                y,
                xx,
                [r.nome, num(r.pc_cat), num(r.pc_eva), num(r.pc_sem), num(r.vant_pp)],
            )
        self.para(
            36,
            733,
            "A faixa indica o grupo líder. A vantagem considera as sete respostas substantivas. Diferenças pequenas exigem cautela devido à variação amostral.",
            540,
        )
        y = 130
        for t, s in [
            (
                "População de referência",
                "As séries usam a faixa de 10 anos ou mais. O total estadual vem da UF 43. Para 1991, a tabela 139 teve os grupos de 0 a 4 e 5 a 9 anos subtraídos. Em 2000 e 2010, a tabela 2107 já considera 10 anos ou mais. Em 2022, usou-se a tabela 9537.",
            ),
            (
                "Série municipal",
                "Em 1991, os dados municipais foram calculados com o peso de expansão dos microdados do RS. Cada Censo mantém a divisão territorial da época. A cobertura é de 333 municípios em 1991, 467 em 2000, 496 em 2010 e 497 em 2022. O mapa usa exclusivamente 2022.",
            ),
            (
                "Vertentes e denominações",
                "Os detalhes de 1991 e 2000 usam os pesos PESO e P001 das amostras. Em 2010, os dados vêm da tabela 2103, excluindo as crianças menores de 10 anos. Em 1991, o grupo evangélico soma tradicionais, pentecostais e cristãos reformados sem especificação.",
            ),
            (
                "Classificação de 2000",
                "A decomposição harmonizada usa os códigos 310 a 489 para pentecostais. Ela preserva o total evangélico e acrescenta 18.114 pessoas ao ramo pentecostal em relação à tabela 2107. As categorias de missão e tradicionais são aproximações históricas.",
            ),
            (
                "Precisão dos resultados",
                "O primeiro lugar é descritivo. As estimativas podem apresentar pequenas diferenças de arredondamento. Zero na amostra não comprova ausência. Os símbolos pontuais do mapa indicam posições internas aos municípios.",
            ),
            (
                "Malha e projeção",
                "Malha municipal de 2022 da API de Malhas, qualidade máxima. Uma autointerseção em Rio Grande foi corrigida. A projeção equivalente preserva áreas. Os arquivos geográficos permanecem em SIRGAS 2000.",
            ),
        ]:
            self.t(616, y, t, 12, "B", VERDE)
            y = self.para(616, y + 19, s, 525, 10) + 21
        self.footer()


def atlas(obj, g, geom, terra, mar):
    a = Atlas(obj, g, geom, terra, mar)
    a.inicio()
    a.historico()
    a.historico(True)
    for i, t, pair in [
        (4, "Católicos romanos e evangélicos", ["cat", "eva"]),
        (5, "Umbanda, Candomblé e espiritismo", ["umb", "esp"]),
        (6, "Pessoas sem religião e outras religiosidades", ["sem", "out"]),
        (7, "Tradições indígenas e respostas sem classificação", ["ind", "nod"]),
    ]:
        a.temas(i, t, pair)
    a.metodo()
    a.c.save()
    with pdfium.PdfDocument(str(SAIDA / "Atlas_religioes_RS.pdf")) as pdf:
        for i, n in enumerate(
            [
                "predominancia",
                "evolucao",
                "vertentes",
                "catolicos_evangelicos",
                "umbanda_espirita",
                "sem_outras",
                "indigenas_sem_declaracao",
                "metodo",
            ]
        ):
            pagina = pdf[i]
            pagina.render(scale=2).to_pil().save(SAIDA / f"{i + 1:02}_{n}.png")
            pagina.close()
