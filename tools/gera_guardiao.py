#!/usr/bin/env python3
"""Akin, Guardiao da Florada: heroi (normal e transformado), retrato, leques, efeitos (normal e 3 evolucoes) e o jardim que cobre a tela.
Uso: python3 tools/gera_guardiao.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from gera_efeitos import *
import gera_herois as H

D = P / 'guardiao'; D.mkdir(exist_ok=True)
FLOR = ['8A1C55', 'F0609A', 'FFB3D1', 'FFFFFF']
POLEN = ['7A3E06', 'F2A516', 'FFE066', 'FFFDE0']
SOL = ['7A2A06', 'FF8A1F', 'FFD23D', 'FFFBE0']             # evolucao 0
CIPO = ['5A0A3A', 'E0217A', 'FF8AC0', 'FFE8F4']            # evolucao 1
IMORTAL = ['8A5A1E', 'F2B8C8', 'FFE9C2', 'FFFFFF']         # evolucao 2: rosa-claro e ouro
FOLHA = ['0E3B2E', '1F7A54', '6FCF8E', 'E6FFE0']
GALHO = ['3A1F1A', '6B3B2A', '9C6242']
PALETA = {-1: (FLOR, POLEN), 0: (FLOR, SOL), 1: (CIPO, POLEN), 2: (IMORTAL, POLEN)}
CORES = dict(d='4E2C20', D='80502F', e='A66C44', h='AEB6D2', H='FFFFFF', r='FF2A3C', a='14101C', A='2A2438', j='4A4162', y='D9921E', Y='FFE07A', p='F0609A', P='FFB3D1', q='8A1C55', b='1C1726', B='3A3250')
H.COR.update(CORES)


def bez(a, b, c, n=16): return [tuple((1 - u) ** 2 * a[m] + 2 * u * (1 - u) * b[m] + u * u * c[m] for m in (0, 1)) for u in np.linspace(0, 1, n)]


def petala_sakura(q, x, y, a, t, cor, vira=1.0):
    """petala com o entalhe na ponta; vira (0..1) achata, como se girasse no ar"""
    v = max(.18, abs(vira)); forma = [(-1, 0), (-.55, -.36), (.1, -.58), (.72, -.46), (1, -.2), (.74, 0), (1, .2), (.72, .46), (.1, .58), (-.55, .36)]
    for e, c in ((1, cor[1]), (.72, cor[2])): poli(q, gira([(u * t * e + (1 - e) * t * .12, w * t * e * v) for u, w in forma], a, x, y), c)
    if t > 4: risco(q, *gira([(-t * .9, 0)], a, x, y)[0], *gira([(t * .3, 0)], a, x, y)[0], .8, [cor[1]] * 4)


def sakura(q, x, y, a, r, cor, meio=POLEN, n=5):
    for i in range(n): z = a + i * TAU / n; petala_sakura(q, x + r * .56 * math.cos(z), y + r * .56 * math.sin(z), z, r * .54, cor)
    if r > 5:
        for i in range(n): z = a + (i + .5) * TAU / n; ponto(q, x + r * .3 * math.cos(z), y + r * .3 * math.sin(z), max(.5, r * .06), meio[2])
    ponto(q, x, y, r * .15, meio[1])


# ------------------------------------------------------------------ heroi
CABECA = [".....H...H...",
          "..h.hHh.HH.H.",
          ".hHhHHHHHHHH.",
          "hHHHHhHHHhHHH",
          ".hHHhHHHhHHH.",
          "hHhHHhHHhHDH.",
          ".hHhHDhHDDhD.",
          "hHhHdDDDDDDD.",
          ".hhHdDarDDar.",
          "hYhHddDDDDDD.",
          ".hH.ddDDDDDe.",
          ".h...ddDdD..."]
TRONCO = ["..aqpPddPpj..",
          ".aaAAqPPpAjj.",
          "aaaAAAYyAAAj.",
          "aapAAAAAAAAj.",
          "aaqpAAAAAAj..",
          ".aaApAAAAA...",
          ".aaAAqyYyj...",
          ".aaAAAAAAjj..",
          "aaaAApAAAAj.."]
TROCA = str.maketrans('qpPjy', 'pPHpY')                 # transformado: o bordado e a borda do manto acendem


def akin(q, b, f, passo, inc, tiro, flora=False):
    a = H.CORRE[passo] if passo is not None else ((1, 1, 0), (-1, -2, 0)); m = (lambda l: [s.translate(TROCA) for s in l]) if flora else (lambda l: l)
    if flora:                                                                  # galho-aureola florido atras da cabeca
        for k in range(17): z = .15 + k * 2.85 / 16; x, y = 15 + inc + 9.6 * math.cos(z), 9 + b - 8.6 * math.sin(z); q.px(x, y, 'y' if k % 4 else 'P'); k % 4 == 0 and (q.px(x, y - 1, 'p'), q.px(x - 1, y, 'p'), q.px(x + 1, y, 'p'))
        q.faixa(10 + inc, 15 + b, 11, f * 1.05 + 2, 'PpY', .1, 2.4, 3)
    q.faixa(11 + inc, 18 + b, 10, f * 1.05 + .6, 'jAA' if not flora else 'PpA', .55, 1.8, 4); q.faixa(11 + inc, 21 + b, 9, f * 1.05, 'Aap' if not flora else 'pqP', .6, 1.8, 3)      # capa preta aberta ao vento
    for k in range(2): q.faixa(10 + inc, 9 + b + k * 3, (9, 7)[k], f * 1.05 + k * .8, 'Hh', .3 + .12 * k, 1.5, 2 - k)         # trancas longas ao vento
    H.perna(q, 13, 27 + b, 3 - b, *a[1], 'ab', 'a'); H.perna(q, 16, 27 + b, 3 - b, *a[0], 'bB', 'j')
    for y in range(4):                                                         # tunica: um lado comprido, o outro curto
        for x in range(10 - y // 2, 20 + (y < 2)): q.px(x + (a[0][0] + a[1][0]) * y * .1, 24 + b + y, 'a' if x < 13 else 'A' if x < 17 - y else 'b')
        q.px(17 - y, 24 + b + y, m(['p'])[0])
    q.mapa(9 + inc // 2, 16 + b, m(TRONCO)); q.mapa(8 + inc, 4 + b, CABECA)
    if flora: q.px(14 + inc, 11 + b, 'r'); q.px(13 + inc, 11 + b, 'r'); [q.px(4 + (k * 9 + f * 3) % 26, 30 - (k * 7 + f * 5) % 27, 'pPY'[k % 3]) for k in range(4)]
    y = 20 + b - tiro; n = 22 + 2 * tiro
    for x in range(17, n): c = 'D' if x >= n - 2 else 'j' if x < n - 3 else m(['p'])[0]; q.px(x, y, c); q.px(x, y + 1, 'd' if c == 'D' else 'A' if c == 'j' else c)       # manga preta com punho bordado


def folha_heroi():
    s = Image.new('RGBA', (192, 192))
    for l in (0, 1):
        for k in range(4): q = H.Q(); akin(q, (0, 0, 1, 1)[k], k * 1.5, None, 0, 0, l); s.paste(q.i, (k * 32, l * 96))
        for k in range(6): q = H.Q(); akin(q, (0, -1, -1, 0, -1, -1)[k], k, k, 2, 0, l); s.paste(q.i, (k * 32, l * 96 + 32))
        q = H.Q(); akin(q, 1, 2, None, -1, 1, l); s.paste(q.i, (0, l * 96 + 64))
    s.save(D / 'hero.png')


def retrato():
    """jovem mago serio: manto preto assimetrico com galho bordado, trancas brancas repicadas e olhos vermelhos"""
    H.TIN.update(CORES, n='140E18', w='FFF6EE', R='9E1022', o='FF8A7A'); t = H.T(); f = t.f
    def mecha(a, b, c, w, conta=True, luz=True):
        """tranca que afina ate a ponta, com gomos na diagonal e uma conta de ouro"""
        p = bez(a, b, c, 25); e, d, m = [], [], []
        for i, (x, y) in enumerate(p):
            x0, y0 = p[max(0, i - 1)]; x1, y1 = p[min(24, i + 1)]; l = math.hypot(x1 - x0, y1 - y0) or 1; r = w * (1 - (i / 24) ** 2.2) + .4; nx, ny = -(y1 - y0) / l * r, (x1 - x0) / l * r; e.append((x + nx, y + ny)); d.append((x - nx, y - ny)); m.append((x, y))
        s_ = 1 if e[8][0] < d[8][0] else 0; claro, escuro = (d, e) if s_ else (e, d)
        f('h', *(e + d[::-1])); luz and f('H', *([(m[i][0] * .7 + escuro[i][0] * .3, m[i][1] * .7 + escuro[i][1] * .3) for i in range(25)] + claro[::-1]))
        for i in range(3, 21, 3): f('B' if not luz else 'h', escuro[i] + (1,), (claro[i + 1][0], claro[i + 1][1], 1), (claro[i + 1][0], claro[i + 1][1] + 2.2, 1), (escuro[i][0], escuro[i][1] + 1.4, 1)) if luz else None
        if conta: f('y', e[16] + (1,), d[16] + (1,), d[19] + (1,), e[19] + (1,)); f('Y', m[16] + (1,), claro[16] + (1,), claro[18] + (1,), m[18] + (1,))
    def pet(x, y, a, r, c1='p', c2='P'):
        g = lambda u, v: (x + r * (u * math.cos(a) - v * math.sin(a)), y + r * (u * math.sin(a) + v * math.cos(a))); f(c1, g(-1, 0) + (1,), g(.1, -.6), g(1, -.24) + (1,), g(.72, 0) + (1,), g(1, .24) + (1,), g(.1, .6)); f(c2, g(-.6, 0) + (1,), g(.1, -.38), g(.6, 0) + (1,))
    def flor_(x, y, r, c1='p', c2='P'):
        for i in range(5): z = -math.pi / 2 + i * TAU / 5; pet(x + r * .55 * math.cos(z), y + r * .55 * math.sin(z), z, r * .5, c1, c2)
        f('y', (x - r * .2, y), (x, y - r * .2), (x + r * .2, y), (x, y + r * .2)); f('Y', (x - r * .1, y), (x, y - r * .1), (x + r * .1, y), (x, y + r * .1))
    # trancas de tras, jogadas pelo vento
    for a, b, c, w in (((186, 70), (250, 84), (264, 168), 12), ((190, 96), (236, 124), (246, 214), 11), ((184, 120), (214, 160), (212, 236), 10), ((84, 80), (34, 104), (16, 178), 11), ((86, 110), (52, 150), (46, 226), 10)): mecha(a, b, c, w, True, a[0] > 100)
    # pescoco e manto
    f('d', (108, 186, 1), (166, 186, 1), (172, 250, 1), (138, 276, 1), (102, 250, 1)); f('D', (142, 204), (166, 194, 1), (172, 250, 1), (142, 270, 1))
    f('A', (6, 313, 1), (18, 268), (56, 240), (100, 226, 1), (134, 286, 1), (178, 228, 1), (222, 246), (250, 274), (258, 313, 1)); f('a', (6, 313, 1), (18, 268), (56, 240), (74, 235, 1), (62, 276), (70, 313, 1)); f('j', (214, 243), (250, 274), (258, 313, 1), (242, 313, 1), (236, 280))
    f('a', (178, 228, 1), (190, 233, 1), (170, 280), (150, 313, 1), (118, 313, 1), (134, 286, 1))
    f('p', (100, 226, 1), (108, 220, 1), (138, 276, 1), (170, 221, 1), (179, 228, 1), (142, 300, 1), (130, 292, 1)); f('P', (138, 276, 1), (170, 221, 1), (175, 225, 1), (141, 288, 1))      # forro rosa do decote
    f('a', (40, 246), (92, 214, 1), (112, 222, 1), (150, 313, 1), (30, 313, 1)); f('A', (62, 246), (94, 220, 1), (108, 226, 1), (136, 313, 1), (74, 313, 1), (58, 280)); f('j', (94, 216, 1), (112, 221, 1), (153, 313, 1), (142, 313, 1), (106, 232, 1))      # aba larga cruzada so de um lado
    for p0, p1, p2, w in (((60, 313), (72, 280), (102, 250), 2.6), ((74, 286), (66, 268), (74, 254), 1.8), ((88, 264), (102, 272), (112, 290), 1.8)):
        c = bez(p0, p1, p2, 12); f('q', *([(x - w, y) for x, y in c] + [(x + w, y + w) for x, y in c[::-1]]))
    flor_(102, 248, 13); flor_(73, 254, 9); flor_(113, 292, 10); pet(86, 292, .6, 6); pet(122, 268, 2, 5)                             # galho bordado
    pet(222, 292, -.7, 8, 'q', 'p'); pet(204, 268, .5, 6, 'q', 'p'); pet(236, 268, 1.2, 5, 'q', 'p')
    f('y', (133, 290), (142, 281), (151, 290), (142, 299)); f('Y', (137, 289), (142, 284), (146, 289), (142, 293))                     # fecho
    # rosto: queixo fino, meia sombra
    f('h', (76, 70), (138, 30), (200, 70), (202, 128), (190, 156, 1), (86, 156, 1), (74, 128)); f('d', (80, 128, 1), (72, 134), (76, 158), (88, 164, 1)); f('D', (194, 128, 1), (203, 134), (199, 158), (187, 164, 1))
    f('d', (82, 100), (94, 74), (182, 74), (194, 100), (191, 148), (174, 182), (144, 208, 1), (132, 208, 1), (102, 182), (85, 148)); f('D', (138, 76), (182, 76), (193, 100), (190, 148), (173, 181), (144, 206, 1), (138, 207, 1), (130, 180), (146, 152), (134, 120)); f('e', (178, 90, 1), (191, 108), (188, 148, 1), (180, 126))
    for s_ in (-1, 1):                                                         # olhos de anime: palpebra reta e pesada, iris grande
        X = lambda v: 138 + s_ * v
        f('w', (X(13), 143, 1), (X(20), 135, 1), (X(47), 129, 1), (X(45), 146), (X(34), 153), (X(20), 150)); f('R', (X(21), 134, 1), (X(38), 131, 1), (X(39), 145), (X(31), 152), (X(23), 147)); f('r', (X(23), 140), (X(37), 139), (X(37), 146), (X(31), 151), (X(24), 146)); f('n', (X(28), 134, 1), (X(33), 133, 1), (X(33), 145), (X(30), 147), (X(28), 145)); f('w', (X(24), 136), (X(27), 135), (X(27), 139), (X(24), 139)); f('o', (X(33), 147), (X(36), 144), (X(35), 148))
        f('n', (X(10), 144, 1), (X(17), 134, 1), (X(34), 128), (X(54), 121, 1), (X(47), 132, 1), (X(34), 134), (X(20), 138, 1)); f('n', (X(24), 153, 1), (X(34), 155), (X(45), 147, 1), (X(34), 153))
        f('h' if s_ < 0 else 'H', (X(8), 129, 1), (X(14), 122, 1), (X(52), 108, 1), (X(48), 115, 1), (X(16), 129, 1))                    # sobrancelha baixa
    f('d', (142, 148, 1), (147, 168, 1), (138, 173, 1), (132, 168, 1)); f('n', (134, 170, 1), (143, 170, 1), (139, 172, 1)); f('n', (125, 187, 1), (140, 185), (154, 188, 1), (140, 188)); f('d', (133, 194, 1), (147, 194, 1), (140, 197))
    pet(180, 164, 1.9, 7)                                                      # marca de petala num lado so
    # cabelo de cima: repicado para cima e franja em pontas
    for a, b, c, w in (((92, 66), (62, 40), (44, 44), 15), ((106, 54), (84, 22), (62, 12), 16), ((124, 48), (114, 14), (104, 0), 16), ((146, 48), (154, 14), (156, 0), 16), ((166, 54), (190, 20), (204, 8), 16), ((182, 66), (216, 38), (232, 40), 15)): mecha(a, b, c, w, False, a[0] > 130)
    f('h', (74, 104, 1), (72, 72), (98, 42), (138, 32), (178, 42), (204, 72), (202, 106, 1), (184, 84), (138, 74), (92, 84)); f('H', (138, 34), (178, 42), (204, 72), (202, 104, 1), (184, 82), (140, 70), (124, 50, 1))
    for a, b, c, w, k in (((84, 70), (66, 120), (78, 188), 9, 1), ((100, 62), (84, 96), (98, 126), 10, 0), ((122, 56), (106, 92), (124, 122), 11, 0), ((146, 56), (136, 88), (150, 116), 11, 0), ((168, 60), (172, 92), (184, 120), 10, 0), ((192, 72), (212, 120), (200, 186), 9, 1)): mecha(a, b, c, w, k, a[0] > 110)
    flor_(78, 98, 15)
    for x, y, a, r in ((22, 74, .4, 11), (250, 58, 2.2, 12), (18, 226, 1.2, 9), (258, 232, 2.8, 9), (238, 14, .9, 8)): pet(x, y, a, r)
    t.fim('guardiao')


# ------------------------------------------------------------------ leque de galho
def leque(v=-1):
    c, ouro = PALETA[v]; q = novo(); n = (5, 7, 5, 7)[v + 1]; ab = (.95, 1.12, .85, 1.2)[v + 1]; R = (22, 24, 23, 25)[v + 1]; base = ouro if v == 0 else c
    for i in range(n):
        a = -ab + 2 * ab * i / (n - 1); w = 1.35 * ab / (n - 1); p = [(6 * math.cos(a - w), 6 * math.sin(a - w)), (R * .86 * math.cos(a - w), R * .86 * math.sin(a - w)), (R * math.cos(a - w * .45), R * math.sin(a - w * .45)), (R * .88 * math.cos(a), R * .88 * math.sin(a)), (R * math.cos(a + w * .45), R * math.sin(a + w * .45)), (R * .86 * math.cos(a + w), R * .86 * math.sin(a + w)), (6 * math.cos(a + w), 6 * math.sin(a + w))]
        poli(q, [(x - 6, y) for x, y in p], base[1 + i % 2]); risco(q, 0, 0, R * .8 * math.cos(a) - 6, R * .8 * math.sin(a), 1, [base[0]] * 4)
    m = (np.hypot(X + 6, Y) > R * .62) & (np.hypot(X + 6, Y) < R * .72) & (q[..., 3] > 0); q[m] = rgb(base[3])
    for (x0, y0), (x1, y1), w in (((-24, -3), (-13, 1), 2.2), ((-13, 1), (2, 0), 2)): l = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / l * w, (x1 - x0) / l * w; poli(q, [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], GALHO[1]); poli(q, [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1, y1), (x0, y0)], GALHO[2])
    risco(q, -18, -1, -22, 7, 1.4, GALHO + GALHO[2:]); sakura(q, -21, 7, .3, 5.4, c); sakura(q, -4, 0, .9, 5.8, c if v != 0 else FLOR)
    if v == 1: [petala_sakura(q, -26 - 3 * i, -5 - 3 * i, 2.5, 3.6, c) for i in range(3)]
    if v == 2: poli(q, [(-30, -5), (-24, -6), (-23, -1), (-28, 0)], POLEN[1]); ponto(q, 15, 0, 2.2, POLEN[2])
    return q


# ------------------------------------------------------------------ golpes
def rajada(c, v):
    """leque abanado: meia-lua larga de vento que enche, abre e se desfaz em petalas"""
    out = []; rnd = np.random.default_rng(21); ps = [(rnd.uniform(-1.15, 1.15), rnd.uniform(.55, 1.05), rnd.uniform(0, TAU)) for _ in range(11)]
    for k in range(6):
        q = novo(); t = k / 5; r = 26 + 17 * min(1, t * 1.6); g = (9, 17, 19, 13, 8, 4)[k]; ab = (.6, 1.1, 1.3, 1.35, 1.35, 1.3)[k]
        for s in (1, -1): corte(q, r, s * -ab * .15, s * ab, g, c, s, max(0, t - .35) * 1.2) if k > 2 else corte(q, r, -ab, ab, g, c, 1, 0)
        for i in range(4): y = (-22, -8, 9, 24)[i]; risco(q, -34 + 24 * t + i % 2 * 7, y * (.7 + .3 * t), 4 + 26 * t, y, 1.4 * (1.1 - t), c)
        for a, d, z in ps: R = (12 + 33 * t) * d; k and petala_sakura(q, R * math.cos(a), R * math.sin(a), z + t * 5, 5.6 * (1.1 - t * .55), c if v != 2 or a > 0 else POLEN, math.cos(z + t * 6))
        out.append(q)
    return out


def polen(o, c, v):
    """flor dourada parada no ar; os aneis se FECHAM e os graos correm para dentro: puxa tudo para o meio"""
    out = []; rnd = np.random.default_rng(5); gs = [(rnd.uniform(0, TAU), rnd.uniform(0, 1)) for _ in range(26)]
    for k in range(8):
        q = novo(); t = k / 8
        for j in range(2):
            u = (t + j / 2) % 1; r = 46 * (1 - u) + 7
            m = (np.abs(RR - r) < 1.1) & (np.sin(TH * 9 + r * .25) > -.35); q[m] = rgb(o[1 + (u > .5)])
        for a, f in gs:
            u = (t + f) % 1; r = 45 * (1 - u) ** .8 + 5; z = a + u * 2.2; x, y = r * math.cos(z), r * math.sin(z); x2, y2 = (r + 6) * math.cos(z - .16), (r + 6) * math.sin(z - .16); risco(q, x2, y2, x, y, 1.6, o); ponto(q, x, y, .6 + u, o[2 + (u > .5)])
        for i in range(8 if v == 0 else 6): n = 8 if v == 0 else 6; z = i * TAU / n + t * TAU / n; petala_sakura(q, 10 * math.cos(z), 10 * math.sin(z), z, 7.5 + .8 * math.sin(t * TAU), o)
        for i in range(6): z = i * TAU / 6 - t * TAU / 6; ponto(q, 4 * math.cos(z), 4 * math.sin(z), 1.4, FOLHA[2] if v == 0 else c[1])
        ponto(q, 0, 0, 2.8, o[3]); out.append(q)
    return out


def chicote(c, v):
    """cordao de petalas: estica da esquerda para a direita, estala e VOLTA enrolando a ponta"""
    out = []
    for k in range(8):
        q = novo(); L = (.35, .75, 1, 1, .85, .62, .36, .15)[k]; amp = (15, 12, 5, 8, 11, 13, 12, 8)[k]; fase = k * 1.15; n = max(5, int(34 * L)); pts = [(-46 + 90 * L * i / n, amp * math.sin(i / n * 5.2 + fase) * (i / n) ** .7 * (1 - .3 * i / n)) for i in range(n + 1)]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]): risco(q, x0 - 1.5, y0, x1 + 1.5, y1, 3.4, [c[0], c[0], c[1], c[1]])
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]): risco(q, x0 - 1, y0 + .6, x1 + 1, y1 + .6, 1.3, [c[2]] * 4)
        for i, (x, y) in enumerate(pts):
            if i % 2 == 0: petala_sakura(q, x, y + (4 if i % 4 else -4), (1.1 if i % 4 else -1.1) + math.pi * .8 * (k > 3), 4.8, c, .9)
            if v == 1 and i % 5 == 2: poli(q, [(x - 1.6, y), (x + 3, y + 7), (x + 1.6, y)], c[0])
        x, y = pts[-1]; sakura(q, min(x, 41), y, k * .8, 7.5 if k < 6 else 5, c)
        if k in (2, 3):
            for i in range(6): z = i * TAU / 6 + k; risco(q, min(x, 38) + 8 * math.cos(z), y + 8 * math.sin(z), min(x, 38) + 15 * math.cos(z), y + 15 * math.sin(z), 1.6, c)
        out.append(q)
    return out


def florada(c, o, seed=4):
    """uma sakura enorme desabrocha de uma vez e as petalas se soltam"""
    out = []; rnd = np.random.default_rng(seed); ps = [(i * TAU / 14 + rnd.uniform(-.2, .2), rnd.uniform(.75, 1.1), rnd.uniform(0, 6)) for i in range(14)]
    for k in range(8):
        q = novo(); t = k / 7
        if k < 2: anel(q, 44 - 26 * k, 3, c[:3]); sakura(q, 0, 0, .3, 9 + 13 * k, c, o)
        elif k < 5: anel(q, 24 + 9 * (k - 1), 5 - k * .7, c[:3], .25 * (k - 2)); sakura(q, 0, 0, .3 + k * .08, (0, 0, 40, 43, 40)[k], c, o)
        if k == 4: q[BAY < .3] = 0
        if k > 2:
            for a, d, z in ps: r = 44 * d * (.45 + .55 * min(1, (t - .3) * 1.6)); petala_sakura(q, r * math.cos(a + t * .5), r * math.sin(a + t * .5) - 6 * t * t, z + t * 4, 7.5 * (1.15 - t), c if int(z * 7) % 4 else o, math.cos(z + t * 7))
        out.append(q)
    return out


def redemoinho(c, o):
    """tornado de petalas visto de lado: aneis achatados que giram"""
    out = []
    for k in range(8):
        q = novo(); t = k / 8
        for i in range(9):
            y = -38 + i * 9; w = 7 + i * 3.6; cx = 3.5 * math.sin(t * TAU + i * .7); e = np.abs(np.hypot((X - cx) / w, (Y - y) / (w * .3)) - 1); an = np.arctan2((Y - y) / .3, X - cx); g = (mod(an - t * TAU * 2 - i * .8) + math.pi) / TAU
            tinta(q, np.where((e < .26) & (BAY < g * 1.5), (1 - e / .3) * (.4 + .7 * g), 0), c)
        for i in range(15): u = (i * .618) % 1; z = t * TAU * (1 + i % 2) + i * 2.4; y = -38 + 76 * ((u + t) % 1); w = 9 + (y + 38) * .42; petala_sakura(q, w * math.cos(z), y + w * .28 * math.sin(z), z, 5.2, o if i % 5 == 0 else c, math.cos(z))
        out.append(q)
    return out


def explosao(c, o):
    """transformacao: coluna de luz, coroa de petalas e onda dourada"""
    out = []; rnd = np.random.default_rng(12); ps = [(i * TAU / 20 + rnd.uniform(-.1, .1), rnd.uniform(.7, 1.05), rnd.uniform(0, 6)) for i in range(20)]
    for k in range(8):
        q = novo(); t = k / 7; w = (3, 10, 15, 12, 8, 4, 0, 0)[k]
        if k < 2:
            for i in range(12): z = i * TAU / 12; r = 46 - 18 * k; risco(q, r * math.cos(z), r * math.sin(z), (r - 16) * math.cos(z), (r - 16) * math.sin(z), 2.4, o)
        else: anel(q, 10 + 36 * min(1, t * 1.15), 7 * (1.1 - t), o, max(0, t * 1.4 - .6)); anel(q, 4 + 32 * min(1, t * 1.1), 4 * (1.1 - t), c[:3], max(0, t * 1.4 - .5))
        if w: tinta(q, np.where(Y > -16, np.clip(1 - np.abs(X) / w, 0, 1) * np.clip(1.4 - (Y + 16) / 70, 0, 1) * (BAY < (50 - Y) / 28) * (np.hypot(X, Y + 6) > 0), 0), [o[1], o[2], o[3], 'FFFFFF'])
        for a, d, z in ps if k > 1 else (): r = 46 * d * (1 - (1 - t) ** 2); petala_sakura(q, r * math.cos(a), r * math.sin(a), a + t * 3, 7.5 * (1.15 - t), o if int(z * 9) % 3 == 0 else c, math.cos(z + t * 6))
        out.append(q)
    return out


def aura_flora(c, o):
    out = []
    for k in range(8):
        q = novo(); t = k / 8
        for s, r in ((1, 25), (-1, 20)):
            for i in range(8): z = i * TAU / 8 + s * t * TAU / 8; x, y = r * math.cos(z), -13 + r * .34 * math.sin(z); petala_sakura(q, x, y, z * s, 4.6, c if s > 0 else o, .55)
        for i in range(9): u = (i * .618 + t) % 1; x = 19 * math.sin(i * 2.4 + u * 2); petala_sakura(q, x, -15 + 50 * u, i + u * 6, 4.4 * math.sin(u * math.pi) + .5, o if i % 3 == 0 else c, math.cos(i + u * 8))
        out.append(q)
    return out


def caindo(c):
    """uma petala perto da camera, balancando enquanto cai"""
    out = []
    for k in range(8): t = k / 7; q = novo(); x, y = 13 * math.sin(t * 5.2), 40 - 80 * t; petala_sakura(q, x, y, 1.1 * math.cos(t * 5.2) - .6, 9 * min(1, 5 * min(t + .08, 1.08 - t)), c, .35 + .65 * abs(math.cos(t * 4.6))); out.append(q)
    return out


def medidor(c, o):
    """flor no chao: acende uma petala a cada quinto da carga"""
    out = []
    for n in range(6):
        q = novo()
        for i in range(5):
            z = math.pi / 2 - i * TAU / 5; x, y = 11 * math.cos(z), -15 + 4.6 * math.sin(z); acesa = i < n
            petala_sakura(q, x, y, math.atan2(math.sin(z) * .45, math.cos(z)), 5.4, c if acesa else [c[0], c[0], '4A1838', c[0]], .6)
        if n == 5: ponto(q, 0, -15, 2, o[2])
        out.append(q)
    return out


def folha(v):
    c, o = PALETA[v]; a = rajada(c, v); voa = []
    for k in range(6):
        q = novo(); risco(q, -19, 2 * math.sin(k), -2, 0, 2.2, c)
        if v == 0: sakura(q, 0, 0, k * TAU / 30, 9, o, FLOR)
        elif v == 2: sakura(q, 0, 0, k * TAU / 30, 9, c)
        else: petala_sakura(q, 0, 0, k * TAU / 6, 8.5, c, .5 + .5 * abs(math.cos(k * math.pi / 3)))
        voa.append(q)
    fimp = estouro(6, 34, o, 8, 9); rnd = np.random.default_rng(2)
    for k, q in enumerate(fimp):
        for i in range(9): z = i * TAU / 9 + .2; r = (8 + 6.4 * k); petala_sakura(q, r * math.cos(z), r * math.sin(z), z + k * .5, 6.5 - k * .7, c if i % 2 else o)
    hit = brilho(16, c, 4)
    for k, q in enumerate(hit): [petala_sakura(q, (5 + 5 * k) * math.cos(z), (5 + 5 * k) * math.sin(z), z + k * .6, 4.8 - k * .7, c if i % 2 else o) for i, z in enumerate(np.arange(5) * TAU / 5 + .3)]
    tiro = brilho(13, c, 3)
    for k, q in enumerate(tiro): [petala_sakura(q, (4 + 6 * k) * math.cos(z), (4 + 6 * k) * math.sin(z), z, 5 - k * .8, c) for z in (-.7, 0, .7)]
    au = flutua(8, c, 7 + v, lambda q, x, y, s, r, cc: s > .3 and petala_sakura(q, x, y, r, 3.8 * s, cc, math.cos(r)), 5); ras = []
    for k in range(5): q = novo(); t = k / 5; [petala_sakura(q, (i - 1.5) * 6 * (1 + t * .5), -14 + (i % 3) * 3 * t, i + t * 3, 3.6 * (1 - t), (c, o, FOLHA)[i % 3]) for i in range(4)]; ras.append(q)
    ic = [novo()]
    if v < 0:
        i1 = polen(SOL, FLOR, 0)[2]; i2 = novo()
        for j in range(3):
            z = j * TAU / 3 + .5; b = bez((0, 0), gira([(20, 16)], z)[0], gira([(37, -4)], z)[0], 12)
            for (x0, y0), (x1, y1) in zip(b, b[1:]): risco(i2, x0, y0, x1 + .5, y1, 4, CIPO)
            for x, y in b[2::3]: petala_sakura(i2, x, y, z + 1, 6, CIPO)
        sakura(i2, 0, 0, .3, 13, CIPO); i3 = novo(); anel(i3, 36, 5, POLEN); sakura(i3, 0, 0, math.pi / 2, 31, IMORTAL); ic = [moldura('3A1406', 'FFD23D', i1), moldura('2A0520', 'FF8AC0', i2), moldura('3A2030', 'FFE9C2', i3)]
    return [a, espelha(a), polen(o, c, v), chicote(c, v), voa, florada(c, o), redemoinho(c, o), fimp, hit, tiro, au, aura_flora(c, o), ras, ic, explosao(c, o), caindo(c), medidor(c, o)]


# ------------------------------------------------------------------ o jardim: cobre a tela toda
def jardim():
    """8 quadros de 480x270 em ciclo: ceu rosa translucido, galhos nos cantos, chao forrado e tres camadas de petalas caindo"""
    W, A = 480, 270; col = lambda h, a: tuple(rgb(h)[:3]) + (a,); rnd = np.random.default_rng(77); b4 = np.tile(B, (A // 4 + 1, W // 4))[:A, :W]
    y, x = np.mgrid[0:A, 0:W]; borda = np.clip(np.hypot((x - W / 2) / (W / 2), (y - A / 2) / (A / 2)), 0, 1.4)      # mais forte nas bordas, claro no meio
    fundo = np.zeros((A, W, 4), np.uint8); nivel = np.clip((borda * 4.2 + b4).astype(int), 0, 5)
    for i, (h, a) in enumerate((('FF5FA8', 98), ('FF5CA4', 106), ('FB5AA0', 114), ('F765A6', 118), ('E85298', 122), ('D44489', 138))): fundo[nivel == i] = col(h, a)
    perto = np.hypot(x - W / 2, y - A / 2) + b4 * 10                       # clareira: o heroi e quem encosta nele ficam nitidos
    for r_, a in ((40, 82), (31, 68), (22, 56)): fundo[perto < r_, 3] = a
    base = Image.fromarray(fundo); d = ImageDraw.Draw(base)
    def forma(d, x, y, a, t, h, al, vira): d.polygon([(x + u * math.cos(a) - w * vira * math.sin(a), y + u * math.sin(a) + w * vira * math.cos(a)) for u, w in ((-t, 0), (-.4 * t, -.45 * t), (.4 * t, -.55 * t), (t, -.22 * t), (.7 * t, 0), (t, .22 * t), (.4 * t, .55 * t), (-.4 * t, .45 * t))], fill=col(h, al))
    def flor_(x, y, r, g, al=205):
        for i in range(5): z = g + i * TAU / 5; forma(d, x + r * .6 * math.cos(z), y + r * .6 * math.sin(z), z, r * .55, ('FFB3D1', 'FFD3E4')[i % 2], al, 1)
        d.rectangle((x - 1, y - 1, x, y), fill=col('FFE07A', 255))
    def ramo(x, y, a, L, w):
        if L < 9: flor_(x, y, 6 + rnd.uniform(0, 3), rnd.uniform(0, 6)); return
        x2, y2 = x + L * math.cos(a), y + L * math.sin(a); d.line((x, y, x2, y2), fill=col('5A2440', 235), width=max(1, round(w)))
        if w > 2: d.line((x, y - w * .3, x2, y2 - w * .3), fill=col('8A3E5E', 235), width=1)
        for s in (-1, 1): ramo(x2, y2, a + s * rnd.uniform(.22, .6), L * rnd.uniform(.62, .8), w * .66)
        if L < 26: flor_(x2, y2, 5 + rnd.uniform(0, 3), rnd.uniform(0, 6))
    ramo(-6, 5, .26, 43, 9); ramo(W + 6, 3, math.pi - .28, 45, 9); ramo(-6, 96, -.5, 20, 4); ramo(W + 6, 104, math.pi + .45, 20, 4)
    for i in range(420): u = rnd.uniform(0, 1) ** 2.4; forma(d, rnd.uniform(0, W), A - 2 - 40 * u, rnd.uniform(0, 6), rnd.uniform(2, 4.4), ('F0609A', 'FFB3D1', 'FFD3E4', 'C93A7C')[rnd.integers(4)], 215, .6)         # tapete
    camadas = [(rnd.uniform(0, W), rnd.uniform(0, A), rnd.uniform(0, TAU), n, t, al) for n, t, al, q in ((1, 2.4, 150, 60), (1, 3.8, 205, 40), (2, 6, 235, 14)) for _ in range(q)]
    s = Image.new('RGBA', (W * 2, A * 4)); quadros = []
    for k in range(8):
        im = base.copy(); d2 = ImageDraw.Draw(im); T = A + 30
        for x0, y0, f, n, t, al in camadas:                                   # cada petala anda um numero inteiro de telas/8: o ciclo fecha sem pulo
            u = k / 8; passo = T / 8 * n; irmas = [((y0 + passo * (u + j)) % T - 15, j) for j in range(8 // n)] if t < 3 else [((y0 + T / 2 * (u + j)) % T - 15, j) for j in range(2)]
            for yy, j in irmas[:2]:
                fase = f + TAU * u; forma(d2, (x0 + yy * .35 + 9 * math.sin(fase)) % (W + 20) - 10, yy, f + .9 * math.sin(fase), t, 'FFD3E4' if al < 200 else ('FFB3D1', 'FF8FBC', 'FFF0F6')[int(f * 3) % 3], al, .35 + .65 * abs(math.cos(fase / 2 + f)))
        s.paste(im, (k % 2 * W, k // 2 * A)); quadros.append(im)
    s.quantize(255, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(D / 'jardim.png', optimize=True)


# ------------------------------------------------------------------ dash
def vulto():
    """o que fica no lugar dele: o proprio corpo feito de petalas"""
    im = Image.open(D / 'hero.png').convert('RGBA'); out = []
    for k in range(8):
        f = np.array(im.crop((k % 4 * 32, 0, k % 4 * 32 + 32, 32))); luz = f[..., :3].astype(float) @ [.3, .59, .11]; q = novo(); c = np.zeros((32, 32, 4), np.uint8)
        for i, h in enumerate(FLOR): c[luz > (0, 60, 120, 200)[i]] = rgb(h)
        c[f[..., 3] == 0] = 0; q[32:64, 32:64] = c
        for i in range(7): u = (i / 7 + k / 8) % 1; petala_sakura(q, 17 * math.cos(i * 2.4 + u * 3), -15 + 36 * u, i + u * 6, 4.6 * math.sin(u * math.pi) + .5, FLOR, math.cos(i + u * 7))
        out.append(q)
    return out


def arranque():
    out = []
    for k in range(6):
        q = novo(); t = k / 5
        for i, y in enumerate((-12, -5, 2, 9)): risco(q, -10 - 30 * t - i % 2 * 5, y, 16 - 34 * t, y, 3 * (1 - t) + .6, FLOR)
        for i in range(10): z = math.pi + (i - 4.5) * .2; r = (8 + 36 * t) * (.7 + .3 * (i % 3) / 2); petala_sakura(q, r * math.cos(z), r * math.sin(z), z + t * 4 + i, 6.5 * (1.1 - t), POLEN if i % 4 == 0 else FLOR, math.cos(i + t * 5))
        out.append(q)
    return out


def pista():
    out = []
    for k in range(6): q = novo(); t = k / 5; [petala_sakura(q, 13 * math.cos(i * 2.4) * (.6 + .5 * t), -8 + 9 * math.sin(i * 2.4) - 5 * t, i + 3 * t, 5.6 * (1.05 - t), POLEN if i == 2 else FLOR, math.cos(i + 4 * t)) for i in range(6)]; out.append(q)
    return out


def icone_dash():
    q = novo(); q[RR < 47] = rgb(FLOR[2]); q[RR < 43] = rgb('3A0A28')
    for y, L in ((14, 26), (0, 36), (-14, 26)): risco(q, -36, y, -36 + L, y, 3.4, FLOR)
    sakura(q, 12, 0, .3, 22, FLOR); return q


def folha_dash():
    linhas = [vulto(), estouro(6, 30, FLOR, 9, 8), arranque(), pista(), [icone_dash()]]; s = np.zeros((N * len(linhas), N * 8, 4), np.uint8)
    for y, l in enumerate(linhas):
        for x, q in enumerate(l): s[y * N:y * N + N, x * N:x * N + N] = q
    Image.fromarray(s).save(D / 'hab.png', optimize=True)


if __name__ == '__main__':
    folha_heroi(); retrato(); jardim(); folha_dash()
    for v in range(-1, 3):
        g = Image.fromarray(leque(v)); g.crop(g.getbbox()).save(D / ('gun.png' if v < 0 else f'gun-{v}.png')); linhas = folha(v); s = np.zeros((N * len(linhas), N * 8, 4), np.uint8)
        for y, l in enumerate(linhas):
            for x, q in enumerate(l): s[y * N:y * N + N, x * N:x * N + N] = q
        Image.fromarray(s).save(D / ('fx.png' if v < 0 else f'fx-{v}.png'), optimize=True)
