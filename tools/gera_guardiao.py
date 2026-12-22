#!/usr/bin/env python3
"""Akin, Guardiao da Florada: heroi (normal e transformado), retrato, leques, efeitos (normal e 3 evolucoes) e o jardim que cobre a tela.
Uso: python3 tools/gera_guardiao.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from gera_efeitos import *
from PIL import ImageChops
import gera_herois as H

D = P / 'guardiao'; D.mkdir(exist_ok=True)
FLOR = ['6A1E9A', 'F2509F', 'FFA6DA', 'FFFFFF']             # rosa de nebulosa: borda violeta, miolo branco
POLEN = ['9A3F0C', 'FFB01F', 'FFE870', 'FFFFFF']
SOL = ['7A2A06', 'FF8A1F', 'FFD23D', 'FFFBE0']             # evolucao 0
CIPO = ['3B1AA0', 'E0219A', 'FF7AD0', 'FFF0FF']            # evolucao 1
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


def akin(q, b, f, passo, inc, tiro, flora=False, deus=None):
    a = H.CORRE[passo] if passo is not None else ((1, 1, 0), (-1, -2, 0)); m = (lambda l: [s.translate(TROCA) for s in l]) if flora else (lambda l: l)
    if flora and deus is None:                                                 # galho-aureola florido atras da cabeca
        for k in range(17): z = .15 + k * 2.85 / 16; x, y = 15 + inc + 9.6 * math.cos(z), 9 + b - 8.6 * math.sin(z); q.px(x, y, 'y' if k % 4 else 'P'); k % 4 == 0 and (q.px(x, y - 1, 'p'), q.px(x - 1, y, 'p'), q.px(x + 1, y, 'p'))
        q.faixa(10 + inc, 15 + b, 11, f * 1.05 + 2, 'PpY', .1, 2.4, 3)
    q.faixa(11 + inc, 18 + b, 10, f * 1.05 + .6, 'jAA' if not flora else 'PpA', .55, 1.8, 4); q.faixa(11 + inc, 21 + b, 9, f * 1.05, 'Aap' if not flora else 'pqP', .6, 1.8, 3)      # capa preta aberta ao vento
    for k in range(2): q.faixa(10 + inc, 9 + b + k * 3, (9, 7)[k], f * 1.05 + k * .8, 'Hh', .3 + .12 * k, 1.5, 2 - k)         # trancas longas ao vento
    if deus == 2:                                                              # flutua: o manto termina em ponta de luz
        for y in range(7): [q.px(x + 1.5 * math.sin(f + y * .5) * y / 6, 27 + b + y, 'a' if x < 14 else 'A' if x < 17 else 'p') for x in range(11 + y // 2, 19 - y // 2)]
    else: H.perna(q, 13, 27 + b, 3 - b, *a[1], 'ab', 'a'); H.perna(q, 16, 27 + b, 3 - b, *a[0], 'bB', 'j')
    for y in range(4):                                                         # tunica: um lado comprido, o outro curto
        for x in range(10 - y // 2, 20 + (y < 2)): q.px(x + (a[0][0] + a[1][0]) * y * .1, 24 + b + y, 'a' if x < 13 else 'A' if x < 17 - y else 'b')
        q.px(17 - y, 24 + b + y, m(['p'])[0])
    q.mapa(9 + inc // 2, 16 + b, m(TRONCO)); q.mapa(8 + inc, 4 + b, CABECA)
    if flora: q.px(14 + inc, 11 + b, 'r'); q.px(13 + inc, 11 + b, 'r'); [q.px(4 + (k * 9 + f * 3) % 26, 30 - (k * 7 + f * 5) % 27, 'pPY'[k % 3]) for k in range(4)]
    y = 20 + b - tiro; n = 22 + 2 * tiro
    for x in range(17, n): c = 'D' if x >= n - 2 else 'j' if x < n - 3 else m(['p'])[0]; q.px(x, y, c); q.px(x, y + 1, 'd' if c == 'D' else 'A' if c == 'j' else c)       # manga preta com punho bordado


# ------------------------------------------------------------------ formas de deus: uma por evolucao, em quadro de 64x64
TONS = [dict(a='A85E12', A='F4DDB0', j='FFFFFF', b='8A4A10', B='E8A62A', p='FF7A1A', P='FFD23D', q='C2410C', y='FFB01F', Y='FFF3B0', h='E8C98A', r='FFB01F'),
        dict(a='0D0A2C', A='1F1A5C', j='4A44B8', b='15123E', B='3A35A0', p='FF2FA8', P='FFB0F0', q='7A1FC0', y='B8C4FF', Y='FFFFFF', h='B49CF0', r='FF4FD0'),
        dict(a='A98BD6', A='EADCFF', j='FFFFFF', b='A98BD6', B='EADCFF', p='FF5FB4', P='FFC4E6', q='C23AA0', y='F2B030', Y='FFF0A8', h='F2B4E0', r='FF3B7A')]
LUZ = [('C2410C', 'FF8A1F', 'FFD23D', 'FFFDE0'), ('5A1FC0', 'E0219A', 'FF8AE0', 'FFFFFF'), ('A03AC0', 'FF6CB4', 'FFD0EC', 'FFFFFF')]


class Q64:
    """papel de 64x64 com o corpo no meio; as letras usam as cores da forma divina"""
    def __init__(s, v): s.i = Image.new('RGBA', (64, 64)); s.p = s.i.load(); s.t = {**H.COR, **TONS[v]}
    mapa, faixa = H.Q.mapa, H.Q.faixa
    def px(s, x, y, c):
        if c not in '. ': s.cor(x, y, s.t[c])
    def cor(s, x, y, h):
        x, y = round(x) + 16, round(y) + 16
        if 0 <= x < 64 and 0 <= y < 64: s.p[x, y] = tuple(rgb(h))
    def linha(s, pts, w0, w1, cores):
        """traco que afina: borda escura por fora, claro no miolo"""
        for e, c in zip((1, .66, .3), cores):
            for i, (x, y) in enumerate(pts):
                u = i / max(1, len(pts) - 1); w = (w0 + (w1 - w0) * u) * e
                for dy in range(-4, 5):
                    for dx in range(-4, 5):
                        if dx * dx + dy * dy <= w * w + .2: s.cor(x + dx, y + dy, c)


def borda(i, h, cantos=False):
    a = i.getchannel('A').point(lambda v: 255 if v else 0); m = a.copy()
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)) + ((1, 1), (-1, 1), (1, -1), (-1, -1)) * cantos: m = ImageChops.lighter(m, ImageChops.offset(a, *d))
    i.paste(tuple(int(k) for k in rgb(h)), mask=ImageChops.subtract(m, a))


def fundo_divino(q, v, t, flora, cx, cy):
    """o que fica atras do corpo: sol de raios, asas de cometa ou asas de petala com galaxia"""
    c = LUZ[v]; g = 1.0 if flora else .8
    if v == 0:
        R = 14 * g + 1
        for i in range(16):                                                    # raios de duas alturas, girando
            z = (i + t * 2) * TAU / 16; L = (15 if i % 2 == 0 else 8) * g; b_ = R + 1
            for k in range(int(L) + 1): w = 1.7 * (1 - k / L); d = b_ + k; [q.cor(cx + d * math.cos(z) - u * math.sin(z), cy + d * math.sin(z) + u * math.cos(z), c[1] if abs(u) > w * .5 or k > L * .7 else c[2]) for u in np.arange(-w, w + .1, .5)]
        for z in np.arange(0, TAU, .02): [q.cor(cx + d * math.cos(z), cy + d * math.sin(z), k) for d, k in ((R + 1, c[1]), (R, c[2]), (R - 1, c[2]), (R - 2, c[1]))]
        for z in np.arange(0, TAU, .03): q.cor(cx + (R - 4.5) * math.cos(z), cy + (R - 4.5) * math.sin(z), c[0]) if int(z * 12 + t * 12) % 3 else None
        for i in range(3): z = -math.pi / 2 + (i - 1) * 1.15; x, y = cx + R * math.cos(z), cy + R * math.sin(z); [q.cor(x + dx, y + dy, c[3] if abs(dx) + abs(dy) < 2 else c[2]) for dx in range(-3, 4) for dy in range(-3, 4) if abs(dx) * abs(dy) < 2 and abs(dx) + abs(dy) < 4]       # os tres sois
    elif v == 1:
        bate = 2.2 * math.sin(t * TAU)
        for s_ in (-1, 1):
            for i in range(4 if flora else 3):                                 # caudas de cometa em leque
                L = (23, 25, 21, 15)[i] * (g + .1); a = -1.12 + i * .5 + bate * .035 * (i + 1); ox, oy = cx + s_ * 3, cy + 9; ex, ey = ox + s_ * L * math.cos(a), oy + L * math.sin(a); p = bez((ox, oy), (ox + s_ * L * .75 * math.cos(a + .7), oy + L * .75 * math.sin(a + .7)), (ex, ey), 26)
                q.linha(p, .6, 2.3 - i * .25, (c[0], c[1], c[2])); [q.cor(ex + dx, ey + dy, c[3]) for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]; [q.cor(ex + s_ * k * math.cos(a), ey + k * math.sin(a), c[3]) for k in (2, 3)]
        for i in range(24): z = i * TAU / 24 + t * TAU / 8; i % 3 and q.cor(cx + 11 * math.cos(z), cy + 11 * math.sin(z), c[2])
    else:
        bate = math.sin(t * TAU) * .09
        for s_ in (-1, 1):                                                     # tres pares de asas feitas de petalas de luz
            for i in range(3):
                a = (-.95, -.25, .5)[i] + bate * (i - 1.4); L = (25, 24, 17)[i] * g; w = (6, 5.4, 4.4)[i] * g; ox, oy = cx + s_ * 2, cy + 9
                for y in range(-32, 33):
                    for x in range(-32, 33):
                        u, n = x * s_ * math.cos(a) + y * math.sin(a), -x * s_ * math.sin(a) + y * math.cos(a); k = u / L
                        if not 0 < k < 1: continue
                        l = w * math.sin(min(1, k * 1.08) ** .75 * math.pi) ** .7 if k * 1.08 < 1 else 0
                        if k > .84 and abs(n) < (k - .84) * L * .8: continue                 # entalhe da sakura
                        if abs(n) <= l: q.cor(ox + x, oy + y, c[0] if abs(n) > l - 1 else c[3] if abs(n) < .6 and k < .7 else c[2] if (abs(n) < l * .55) else c[1])
        for i in range(44):                                                    # anel de galaxia inclinado
            z = i * TAU / 44 + t * TAU / 11; rr = 15 * g + 1; x, y = rr * math.cos(z), rr * .42 * math.sin(z); q.cor(cx + x, cy - 6 + y - x * .12, ('FFB01F', 'FFF0A8', 'FFFFFF', 'FFB01F')[i % 4])


def deus(q, v, b, f, passo, inc, tiro, flora, t):
    c = LUZ[v]; b -= round(1 + math.sin(t * TAU)) if v == 2 else 0
    fundo_divino(q, v, t, flora, 14 + inc, 9 + b)
    corpo = Q64(v)
    for k in range(3): corpo.faixa(11 + inc, 15 + b + k * 4, (15, 17, 14)[k] if flora else (12, 14, 11)[k], f * 1.05 + k * .7, ('AAap', 'jAAp', 'PpqY')[k], .45 + .14 * k, 2.2, 4)       # capa longa
    akin(corpo, b, f, passo, inc, tiro, flora, v)
    X_, Y_ = 9 + inc // 2, 16 + b                                              # ombreiras, peitoral e tatuagens que brilham
    corpo.mapa(X_ - 3, Y_ - 1, ['..yYY..', '.yYYYy.', 'yYPPYyy', '.yyyyy.']) if v != 1 else corpo.mapa(X_ - 4, Y_ - 4, ['y.......', 'Yy..y...', '.Yy.Yy..', '.yYYYYy.', '.yYPPYYy', '..yyyyy.'])
    corpo.mapa(X_ + 8, Y_ - 1, ['.YY.', 'YYYy', '.yyy']) if v != 1 else corpo.mapa(X_ + 8, Y_ - 3, ['...y', '..Yy', '.YYy', 'YYyy', '.yy.'])
    corpo.mapa(X_ + 4, Y_ + 1, ['yYYy', '.YPY', '..y.']); corpo.mapa(X_ + 2, Y_ + 6, ['yYYPYYy', '..yPy..', '...P...', '...p...'])
    cx, cy = 8 + inc, 4 + b
    for x, y in ((5, 9), (6, 10), (10, 10), (11, 9)): corpo.cor(cx + x, cy + y, c[2])       # marcas de luz no rosto
    corpo.cor(cx + 6, cy + 8, c[3]); corpo.cor(cx + 7, cy + 8, c[2]); corpo.cor(cx + 10, cy + 8, c[3]); corpo.cor(cx + 11, cy + 8, c[2])                            # olhos acesos
    if v == 0: corpo.mapa(cx, cy - 4, ['......Y......', '..y..YYY..y..', '..Yy.YPY.yY..', '..YYyYYYyYY..', '..yYYYPYYYy..'])
    elif v == 1: corpo.mapa(cx - 1, cy - 5, ['Y...........Y..', 'Yy.....Y...yY..', '.Yy...YPY..Yy..', '.yYy..YPY.yYy..', '..yYYyyPyyYY...', '....yyYYYyy....'])
    else:
        corpo.mapa(cx, cy - 1, ['..yYyYPYyYy..'])
        for i in range(5): z = math.pi + (i + .5) * math.pi / 5; x, y = cx + 6.5 + 8 * math.cos(z), cy + 1 + 6.5 * math.sin(z); [corpo.cor(x + dx, y + dy, 'FFFFFF' if not dx and not dy else 'FFD23D') for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]                        # coroa de estrelas flutuando
    borda(corpo.i, ('5A1E06', '0A0524', '4A1A6E')[v])                           # contorno escuro separa o corpo do brilho
    if flora: borda(corpo.i, c[3], True)                                        # transformado, um segundo contorno de luz
    q.i.alpha_composite(corpo.i)
    for i in range(10 if flora else 6): u = (i * .618 + t) % 1; q.cor(14 + 22 * math.sin(i * 2.4 + u), 34 - 44 * u, c[2 + i % 2])                                # centelhas subindo


def folha_deus(v):
    s = Image.new('RGBA', (384, 384))
    for l in (0, 1):
        for k in range(4): q = Q64(v); deus(q, v, (0, 0, 1, 1)[k], k * TAU / 4, None, 0, 0, l, k / 4); s.paste(q.i, (k * 64, l * 192))
        for k in range(6): q = Q64(v); deus(q, v, (0, -1, -1, 0, -1, -1)[k], k * TAU / 6, k, 2, 0, l, k / 6); s.paste(q.i, (k * 64, l * 192 + 64))
        q = Q64(v); deus(q, v, 1, 2, None, -1, 1, l, 0); s.paste(q.i, (0, l * 192 + 128))
    s.save(D / f'hero-{v}.png')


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
def astro(q, x, y, r, c, a=0.0):
    """estrela de quatro pontas, fina"""
    if r < .5: return
    for k in range(4): z = a + k * TAU / 4; L = r * (1 if k % 2 == 0 else .7); poli(q, [(x + r * .2 * math.cos(z - 1.57), y + r * .2 * math.sin(z - 1.57)), (x + L * math.cos(z), y + L * math.sin(z)), (x + r * .2 * math.cos(z + 1.57), y + r * .2 * math.sin(z + 1.57))], c[1 + (r < 4)])
    ponto(q, x, y, max(.5, r * .24), c[3])


def flor_de_luz(q, R, a, c, cheio=1.0, oco=0.0):
    """energia em forma de sakura: brilho que vai do branco no miolo a borda violeta, sem contorno"""
    z = mod((TH - a) * 5) / 5; borda = R * (.62 + .38 * np.cos(z * 2.5) ** .8) * np.where(np.abs(z) < .09, .9, 1)
    v = np.clip(1.12 - RR / np.maximum(borda, .1), 0, 1); v = np.where((RR < R * oco) | (BAY > cheio), 0, v); return tinta(q, v, c, 0, .16)


def rajada(c, v):
    """leque abanado: meia-lua larga de vento que enche, abre e se desfaz em petalas"""
    out = []; rnd = np.random.default_rng(21); ps = [(rnd.uniform(-1.15, 1.15), rnd.uniform(.55, 1.05), rnd.uniform(0, TAU)) for _ in range(11)]
    for k in range(6):
        q = novo(); t = k / 5; r = 26 + 17 * min(1, t * 1.6); g = (9, 17, 19, 13, 8, 4)[k]; ab = (.6, 1.1, 1.3, 1.35, 1.35, 1.3)[k]
        for s in (1, -1): corte(q, r, s * -ab * .15, s * ab, g, c, s, max(0, t - .35) * 1.2) if k > 2 else corte(q, r, -ab, ab, g, c, 1, 0)
        for i in range(4): y = (-22, -8, 9, 24)[i]; risco(q, -34 + 24 * t + i % 2 * 7, y * (.7 + .3 * t), 4 + 26 * t, y, 1.4 * (1.1 - t), c)
        for a, d, z in ps: R = (12 + 33 * t) * d; k and (astro(q, R * math.cos(a), R * math.sin(a), 5 * (1.1 - t * .6), POLEN if z > 5 else c, z) if z > 2.4 else petala_sakura(q, R * math.cos(a), R * math.sin(a), z + t * 5, 5.6 * (1.1 - t * .55), c, math.cos(z + t * 6)))
        out.append(q)
    return out


def polen(o, c, v):
    """galaxia de cinco bracos em forma de flor; gira e engole os graos de luz: puxa tudo para o meio"""
    out = []; rnd = np.random.default_rng(5); gs = [(rnd.uniform(0, TAU / 5), rnd.uniform(0, 1)) for _ in range(7)]; est = [(rnd.uniform(0, TAU / 5), rnd.uniform(15, 44), rnd.uniform(1.6, 4)) for _ in range(5)]
    n = 6 if v == 0 else 5; lr = np.log(np.maximum(RR, 2))
    for k in range(8):
        q = novo(); t = k / 8; g = -t * TAU / n; fase = np.cos(n * (TH - g) + lr * 3.6 * n / 5); braco = np.clip(fase * .5 + .5, 0, 1) ** 1.7; queda = np.clip(1 - RR / 46, 0, 1)
        tinta(q, np.where(RR < 46, braco * queda ** .55 * 1.05, 0), [o[0], o[1], o[1], o[2]], .12, .42)                          # poeira dos bracos
        fio = np.clip(fase - .8, 0, 1) * 5 * queda ** .4; tinta(q, np.where((RR < 43) & (RR > 6), fio, 0), [o[1], o[2], o[3], o[3]], .25, .3)      # fio aceso em cada braco
        fio2 = np.clip(np.cos(n * (TH - g) + lr * 3.6 * n / 5 + 1.5) - .9, 0, 1) * 10 * queda ** .5; tinta(q, np.where((RR < 40) & (RR > 14), fio2, 0), [c[0], c[1], c[1], c[2]], .35, .5)      # veio rosa entre eles
        for j in range(n):
            for a, d, m in est: z = a * 5 / n + g + j * TAU / n; astro(q, d * math.cos(z), d * math.sin(z), m * (.7 + .3 * math.sin(t * TAU + d)), o if d < 34 else c)
            for a, f0 in gs[:4]: u = (t + f0) % 1; d = 46 * (1 - u) ** .8 + 4; z = a + g + j * TAU / n + u * 1.8; risco(q, (d + 5) * math.cos(z - .13), (d + 5) * math.sin(z - .13), d * math.cos(z), d * math.sin(z), 1.3, [o[1], o[2], o[3], o[3]])
        flor_de_luz(q, 13 + math.sin(t * TAU), g + .3, o) if n == 5 else tinta(q, np.clip(1.2 - RR / 11, 0, 1), o, 0, .1)
        astro(q, 0, 0, 9, o, .4); out.append(q)
    return out


def chicote(c, v):
    """cometa: a cabeca dispara para a direita, duas fitas de energia se trancam atras dela e recolhem"""
    out = []; dour = POLEN
    for k in range(8):
        q = novo(); L = (.35, .78, 1, 1, .84, .6, .36, .15)[k]; amp = (13, 11, 8, 9, 11, 12, 10, 6)[k]; fase = k * 1.25; n = max(6, int(46 * L)); volta_ = k > 3
        for j, (cor, w) in enumerate(((c, 4.6), (c, 3.4))):
            pts = [(-46 + 86 * L * i / n, amp * (1 if j else -1) * math.sin(i / n * 7.5 * max(.5, L) + fase) * math.sin(min(1, i / n * 1.15) * math.pi * .92) ** .7) for i in range(n + 1)]
            for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])): u = i / n; g = w * (.25 + .75 * u); risco(q, x0 - 1.5, y0, x1 + 1.5, y1, g, [cor[0], cor[0], cor[1], cor[1]])
            for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])): u = i / n; risco(q, x0 - 1, y0, x1 + 1, y1, (.6 + 1.2 * u) * w / 4, [cor[2 + (u > .5)]] * 4)
        x = min(38, pts[-1][0]); m = np.hypot((X - x) * np.where(X < x, .42, 1.15), Y); r_ = 9 if k < 6 else 6; tinta(q, np.clip(1.2 - m / r_, 0, 1), c, 0, .12); astro(q, x, 0, 11 if k in (2, 3) else 7, c if v != 2 else dour, k * .2)      # cabeca em gota
        for i in range(9): u = ((i * .618 + k * .13) % 1); xx = -44 + 80 * L * u; yy = (13 + 3 * (i % 3)) * (1 if i % 2 else -1) * (.4 + .6 * u); (astro(q, xx, yy, 2 + i % 3, dour if i % 4 == 0 else c) if i % 3 else petala_sakura(q, xx, yy, i + k * .5, 5, c, math.cos(i + k)))
        if v == 1: [risco(q, x - 16 - 6 * i, s_ * (6 + 5 * i), x + 3 - 5 * i, s_ * 3, 1.8, c) for i in range(2) for s_ in (1, -1)]
        out.append(q)
    return out


def florada(c, o, seed=4):
    """sakura de luz: acende no centro, abre inteira e se desfaz em estrelas"""
    out = []; rnd = np.random.default_rng(seed); ps = [(i * TAU / 16 + rnd.uniform(-.2, .2), rnd.uniform(.6, 1.05), rnd.uniform(0, 6)) for i in range(16)]
    for k in range(8):
        q = novo(); t = k / 7
        if k < 5: flor_de_luz(q, (14, 33, 45, 47, 47)[k], .31 + k * .06, c, (1, 1, 1, .75, .35)[k], (0, 0, 0, .28, .55)[k])
        if 0 < k < 4: flor_de_luz(q, (0, 15, 18, 13)[k], .31 + math.pi / 5 + k * .06, o)
        if k < 4: astro(q, 0, 0, (20, 24, 17, 9)[k], o, .2 * k)
        if k > 1: anel(q, 22 + 24 * min(1, t * 1.2), 4.5 * (1.1 - t), [c[0], c[1], o[2]], max(0, t * 1.3 - .4))
        if k > 1:
            for a, d, z in ps: d_ = 45 * d * (.4 + .6 * min(1, (t - .15) * 1.7)); x, y = d_ * math.cos(a + t * .5), d_ * math.sin(a + t * .5); astro(q, x, y, 5.5 * (1.15 - t), o if int(z * 7) % 3 == 0 else c, z) if int(z * 5) % 3 else petala_sakura(q, x, y, z + t * 4, 6.5 * (1.15 - t), c, math.cos(z + t * 7))
        out.append(q)
    return out


def constelacao(c, o):
    """amarelo e rosa juntos: as estrelas se ligam uma a uma, desenham uma sakura no chao e ela floresce"""
    out = []; pts = []
    for i in range(5): z = math.pi / 2 + i * TAU / 5; pts += [(16 * math.cos(z - TAU / 10), 16 * math.sin(z - TAU / 10)), (43 * math.cos(z - .3), 43 * math.sin(z - .3)), (36 * math.cos(z), 36 * math.sin(z)), (43 * math.cos(z + .3), 43 * math.sin(z + .3))]
    for k in range(8):
        q = novo(); t = k / 7; ate = min(20, (4, 11, 20, 20, 20, 20, 20, 20)[k])
        if 2 <= k <= 5: flor_de_luz(q, (30, 45, 47, 47)[k - 2], math.pi / 2, c, (.35, .8, .7, .3)[k - 2], (.0, .0, .2, .5)[k - 2])
        if 2 < k < 6: flor_de_luz(q, (22, 24, 14)[k - 3], math.pi / 2 + math.pi / 5, o, (1, .9, .5)[k - 3])
        if k < 7:
            for i in range(ate):
                p0, p1 = pts[i], pts[(i + 1) % 20]; e = 1 + max(0, k - 4) * .04; risco(q, p0[0] * e, p0[1] * e, p1[0] * e, p1[1] * e, 1.6 if k < 5 else .9, [(o if i % 4 in (1, 2) else c)[1 + (k > 1)]] * 4)
        for i in range(ate): x, y = pts[i]; e = 1 + max(0, k - 4) * .04; astro(q, x * e, y * e, (6.5 if i == ate - 1 and k < 3 else 4.6) * (1 if k < 5 else 1.5 - t), o if i % 4 in (1, 3) else c, k * .3)
        if k in (3, 4): astro(q, 0, 0, 26 - 8 * (k - 3), o, 0)
        if k > 4: anel(q, 30 + 15 * (t - .5) * 2, 3 * (1.2 - t), [c[0], c[1], o[2]], t - .4)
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
        for i in range(15): u = (i * .618) % 1; z = t * TAU * (1 + i % 2) + i * 2.4; y = -38 + 76 * ((u + t) % 1); w = 9 + (y + 38) * .42; petala_sakura(q, w * math.cos(z), y + w * .28 * math.sin(z), z, 5.2, o if i % 5 == 0 else c, math.cos(z)) if i % 3 == 0 else astro(q, w * math.cos(z), y + w * .28 * math.sin(z), 3.6, o if i % 2 else c, z)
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


def energia(q, t, larg, alt, c, forca, semente=0):
    """chama de energia em volta do corpo, por tras dele; ciclo fechado em t"""
    h = (Y + 17) / alt; w = larg * np.clip(1 - np.clip(h, 0, 2) ** 2.2 * .9, .05, 1) * (1 + .16 * np.sin(Y * .42 - t * TAU + semente) + .1 * np.sin(Y * .23 - 2 * t * TAU + X * .1))
    v = np.where((h > 0) & (h < 1.05) & (np.hypot(X / 9, (Y + 2) / 14) > 1), np.clip(1 - np.abs(X) / np.maximum(w, .1), 0, 1), 0); m = novo(); tinta(m, np.where(v > 0, np.clip(1.05 - v * .8, 0, 1) * forca * np.clip(v * 7, 0, 1) * np.clip(1.25 - h, 0, 1), 0), c, .2, .55); p = m[..., 3] > 0; q[p] = m[p]


def orbita(q, t, r, n, c, o, lado, tam):
    """anel inclinado de poeira de estrelas e petalas de luz"""
    for i in range(n * 4): z = i * TAU / (n * 4) + lado * t * TAU / n; x, y = r * math.cos(z), -11 + r * .33 * math.sin(z) + lado * x_(z, r); ponto(q, x, y, .5, c[1 + i % 2])
    for i in range(n): z = i * TAU / n + lado * t * TAU / n; x, y = r * math.cos(z), -11 + r * .33 * math.sin(z) + lado * x_(z, r); astro(q, x, y, tam, o if i % 2 == 0 and n % 2 == 0 and False else c, z) if i % 2 else petala_sakura(q, x, y, z * lado, tam, c, .6)
def x_(z, r): return r * .16 * math.cos(z)


def aura_flora(c, o):
    out = []
    for k in range(8):
        q = novo(); t = k / 8; energia(q, t, 21, 60, [c[0], c[1], c[1], c[2]], 1.5); energia(q, t, 15, 46, [o[1], o[1], o[2], o[3]], .95, 2)
        orbita(q, t, 27, 8, c, o, 1, 4.6); orbita(q, t, 21, 6, o, c, -1, 3.8)
        for i in range(8): u = (i * .618 + t) % 1; x = 18 * math.sin(i * 2.4 + u * 2); astro(q, x, -15 + 50 * u, 4 * math.sin(u * math.pi), o if i % 3 == 0 else c, u * 3)
        out.append(q)
    return out


def aura_calma(c, o):
    out = []
    for k in range(8): q = novo(); t = k / 8; energia(q, t, 14, 42, [c[0], c[1], c[1], c[2]], 1); orbita(q, t, 18, 4, c, o, 1, 3.2); [astro(q, 14 * math.sin(i * 2.4 + u * 2), -14 + 34 * u, 2.8 * math.sin(u * math.pi), o) for i in range(3) for u in [(i / 3 + t) % 1]]; out.append(q)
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
        q = novo(); w_ = o if v == 0 else c; risco(q, -24, 2 * math.sin(k * TAU / 6), 0, 0, 3, w_); risco(q, -16, -2 * math.sin(k * TAU / 6), 0, 0, 1.6, [w_[2]] * 4)
        flor_de_luz(q, 7.5, k * TAU / 30, w_); astro(q, 0, 0, 8.5 if k % 2 else 6.5, w_, k * TAU / 24)
        voa.append(q)
    fimp = estouro(6, 34, o, 8, 9); rnd = np.random.default_rng(2)
    for k, q in enumerate(fimp):
        for i in range(9): z = i * TAU / 9 + .2; r = (8 + 6.4 * k); astro(q, r * math.cos(z), r * math.sin(z), 8 - k, c if i % 3 == 0 else o, k * .3)
    hit = brilho(16, c, 4)
    for k, q in enumerate(hit): [astro(q, (5 + 5 * k) * math.cos(z), (5 + 5 * k) * math.sin(z), 5 - k * .8, c if i % 2 else o, z) for i, z in enumerate(np.arange(5) * TAU / 5 + .3)]
    tiro = brilho(13, c, 3)
    for k, q in enumerate(tiro): [petala_sakura(q, (4 + 6 * k) * math.cos(z), (4 + 6 * k) * math.sin(z), z, 5 - k * .8, c) for z in (-.7, 0, .7)]
    au = aura_calma(c, o); ras = []
    for k in range(5): q = novo(); t = k / 5; [petala_sakura(q, (i - 1.5) * 6 * (1 + t * .5), -14 + (i % 3) * 3 * t, i + t * 3, 3.6 * (1 - t), (c, o, FOLHA)[i % 3]) for i in range(4)]; ras.append(q)
    ic = [novo()]
    if v < 0:
        i1 = polen(SOL, FLOR, 0)[2]; i2 = novo()
        for j in range(4):                                                  # quatro cometas em cruz
            z = j * TAU / 4 + .5; dx, dy = math.cos(z), math.sin(z); risco(i2, 2 * dx, 2 * dy, 36 * dx, 36 * dy, 6, CIPO); risco(i2, 6 * dx - 5 * dy, 6 * dy + 5 * dx, 32 * dx, 32 * dy, 2.4, CIPO); astro(i2, 32 * dx, 32 * dy, 9, CIPO, z)
        flor_de_luz(i2, 14, .3, CIPO); i3 = constelacao(IMORTAL, POLEN)[3]; ic = [moldura('3A1406', 'FFD23D', i1), moldura('2A0520', 'FF8AC0', i2), moldura('3A2030', 'FFE9C2', i3)]
    return [a, espelha(a), polen(o, c, v), chicote(c, v), voa, florada(c, o), redemoinho(c, o), fimp, hit, tiro, au, aura_flora(c, o), ras, ic, explosao(c, o), caindo(c), medidor(c, o), constelacao(c, o)]


# ------------------------------------------------------------------ o jardim: cobre a tela toda
def jardim():
    """8 quadros de 480x270 em ciclo: nebulosa rosa translucida, estrelas que piscam, galaxias ao longe, galhos nos cantos e petalas caindo"""
    W, A = 480, 270; col = lambda h, a: tuple(rgb(h)[:3]) + (a,); rnd = np.random.default_rng(77); b4 = np.tile(B, (A // 4 + 1, W // 4))[:A, :W]
    y, x = np.mgrid[0:A, 0:W]; borda = np.clip(np.hypot((x - W / 2) / (W / 2), (y - A / 2) / (A / 2)), 0, 1.4)      # mais forte nas bordas, claro no meio
    fundo = np.zeros((A, W, 4), np.uint8); nivel = np.clip((borda * 4.2 + b4).astype(int), 0, 5)
    def ruido(sem, passo):                                                  # nuvem suave
        g = np.random.default_rng(sem).random((A // passo + 3, W // passo + 3)); u, v = x / passo, y / passo; i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        return (g[j, i] * (1 - a) + g[j, i + 1] * a) * (1 - b) + (g[j + 1, i] * (1 - a) + g[j + 1, i + 1] * a) * b
    nuv = .5 * ruido(1, 90) + .3 * ruido(2, 42) + .2 * ruido(3, 20); nuv = np.clip((nuv - .28) / .44, 0, 1); nivel = np.clip((nuv * 4.4 + borda * .7 + b4 * .9 + .35).astype(int), 0, 6)
    for i, (h, a) in enumerate((('7A22B0', 128), ('A52CB0', 126), ('D93AA4', 126), ('FA50A2', 128), ('FF6CB4', 132), ('FF8CC8', 138), ('FFAEDC', 144))): fundo[nivel == i] = col(h, a)
    perto = np.hypot(x - W / 2, y - A / 2) + b4 * 10                       # clareira: o heroi e quem encosta nele ficam nitidos
    for r_, a in ((40, 82), (31, 68), (22, 56)): fundo[perto < r_, 3] = a
    for gx, gy, gr, inc, cor in ((112, 196, 34, .5, ('FFB01F', 'FFE870')), (372, 178, 26, .42, ('FFA6DA', 'FFFFFF')), (250, 40, 20, .38, ('FFB01F', 'FFFFFF'))):       # galaxias ao longe
        dx, dy = x - gx, (y - gy) / inc; dr = np.hypot(dx, dy); br = np.cos(2 * np.arctan2(dy, dx) + np.log(np.maximum(dr, 1)) * 5) * .5 + .5; v = np.clip(1 - dr / gr, 0, 1) * (.35 + .8 * br) + np.clip(1 - dr / (gr * .25), 0, 1)
        fundo[v > .28 + b4 * .5] = col(cor[0], 170); fundo[v > .62 + b4 * .5] = col(cor[1], 215)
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
    for i in range(170): u = rnd.uniform(0, 1) ** 2.4; forma(d, rnd.uniform(0, W), A - 2 - 40 * u, rnd.uniform(0, 6), rnd.uniform(2, 4.4), ('F0609A', 'FFB3D1', 'FFD3E4', 'C93A7C')[rnd.integers(4)], 215, .6)         # tapete
    camadas = [(rnd.uniform(0, W), rnd.uniform(0, A), rnd.uniform(0, TAU), n, t, al) for n, t, al, q in ((1, 2.4, 150, 30), (1, 3.8, 205, 34), (2, 6, 235, 14)) for _ in range(q)]
    ceu = [(rnd.uniform(0, W), rnd.uniform(0, A), rnd.uniform(0, TAU), rnd.choice([0, 1, 1, 2, 4])) for _ in range(150)]
    s = Image.new('RGBA', (W * 2, A * 4)); quadros = []
    for k in range(8):
        im = base.copy(); d2 = ImageDraw.Draw(im); T = A + 30
        for i, (ex, ey, ef, et) in enumerate(ceu):                            # estrelas piscando
            b = .5 + .5 * math.sin(TAU * k / 8 + ef); c_ = col(('FFFFFF', 'FFE870', 'FFD3F0')[i % 3], int(90 + 165 * b)); L = round(et * b)
            d2.line((ex - L, ey, ex + L, ey), fill=c_); d2.line((ex, ey - L, ex, ey + L), fill=c_)
        for i, (ex, ey, k0) in enumerate(((60, 30, 0), (300, 60, 3), (420, 20, 5))):        # estrelas cadentes
            u = (k - k0) % 8
            if u < 3: px_, py_ = ex + 34 * u, ey + 15 * u; d2.line((px_ - 30, py_ - 13, px_, py_), fill=col('FFD3F0', 150), width=1); d2.line((px_ - 12, py_ - 5, px_, py_), fill=col('FFFFFF', 245), width=2)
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
    folha_heroi(); [folha_deus(v) for v in range(3)]; retrato(); jardim(); folha_dash()
    for v in range(-1, 3):
        g = Image.fromarray(leque(v)); g.crop(g.getbbox()).save(D / ('gun.png' if v < 0 else f'gun-{v}.png')); linhas = folha(v); s = np.zeros((N * len(linhas), N * 8, 4), np.uint8)
        for y, l in enumerate(linhas):
            for x, q in enumerate(l): s[y * N:y * N + N, x * N:x * N + N] = q
        Image.fromarray(s).save(D / ('fx.png' if v < 0 else f'fx-{v}.png'), optimize=True)
