#!/usr/bin/env python3
"""Necromante: heroi, retrato, adagas, efeitos (normal e 3 evolucoes) e habilidades. Uso: python3 tools/gera_necromante.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from gera_habilidades import *
import gera_herois as H

D = P / 'necromante'; D.mkdir(exist_ok=True)
ECTO = ['1F3A12', '5DB32A', 'BDF25A', 'F8FFDC']           # ectoplasma
OSSO = ['4A3F3A', '9C8B78', 'E3D3B4', 'FFF9E8']
REI = ['5A2E0C', 'C98A1E', 'FFD966', 'FFFBE0']            # exercito: ouro velho
CEIFA = ['12323F', '1E8C94', '7EF0E0', 'F0FFFC']          # ceifador: azul-esverdeado
CARNE = ['3B0D22', '9E2347', 'E8587A', 'FFC2B8']          # mutante
H.COR.update(z='14121C', Z='262133', x='39324A', X='564B6B', o='9C8B78', O='E3D3B4', q='FFF9E8', e='5DB32A', E='BDF25A', F='F8FFDC')


# ------------------------------------------------------------------ heroi
CAPUZ = ["......zZZ.....",
         "....zZZxxx....",
         "...zZZxxxxX...",
         "..zZZxxxxxXX..",
         "..zZxxxxxxxXX.",
         ".zZZxzzzzzzzX.",
         ".zZxzOOqqqqzX.",
         ".zZxzOzEqzEqX.",
         ".zZxzOzeqzeq..",
         ".zZxzOOqzqqO..",
         ".zZZxzoOqOqo..",
         "..zZxxzOzOz...",
         "..zZZxxzzzz..."]
MANTO = ["..xXXxxxxXX..",
         ".zZxoOqOoxXX.",
         ".zZZxoOoxxXX.",
         ".zZZxxExxxxX.",
         ".zZZZxexxxxX.",
         ".zzZZxExxxxX.",
         ".zzZZxxxxxxX.",
         "zzZZZxxxxxxXX",
         "zzZZZxxxxxxxX"]


def necro(q, b, f, passo, inc, tiro):
    a = H.CORRE[passo] if passo is not None else ((1, 1, 0), (-1, -2, 0)); an = passo is not None
    q.faixa(9 + inc, 17 + b, 7, f * 1.05, 'Zz', .8, 1.6, 3)
    H.perna(q, 13, 27 + b, 3 - b, *a[1], 'oo', 'o'); H.perna(q, 16, 27 + b, 3 - b, *a[0], 'oO', 'O')
    q.mapa(9 + inc // 2, 16 + b, MANTO)
    for x in range(14):                                                    # barra rasgada, acesa por baixo
        d = math.sin(f * 1.05 + x * 1.7); y = 25 + b + (d > -.2) + (d > .6); q.px(8 + x - an, 25 + b, 'Z' if x < 6 else 'x'); q.px(8 + x - an, y, 'e' if x % 4 == 1 else 'z' if x < 6 else 'Z')
    q.mapa(8 + inc, 4 + b, CAPUZ)
    for k in range(3): t = (f * .16 + k / 3) % 1; q.px(7 + inc + k * 7 + 2 * math.sin(t * 6 + k), 24 + b - 20 * t, 'E' if t < .5 else 'e')       # fagulhas
    y = 20 + b; [q.px(x, y - (tiro and x > 19), 'x' if x < 20 else 'q') for x in range(17, 22 + 2 * tiro)]; [q.px(x, y + 1 - (tiro and x > 19), 'Z' if x < 20 else 'O') for x in range(17, 22 + 2 * tiro)]


def folha_heroi():
    s = Image.new('RGBA', (192, 96))
    for k in range(4): q = H.Q(); necro(q, (0, 0, 1, 1)[k], k * 1.5, None, 0, False); s.paste(q.i, (k * 32, 0))
    for k in range(6): q = H.Q(); necro(q, (0, -1, -1, 0, -1, -1)[k], k, k, 2, False); s.paste(q.i, (k * 32, 32))
    q = H.Q(); necro(q, 1, 2, None, -1, True); s.paste(q.i, (0, 64)); s.save(D / 'hero.png')


def retrato():
    H.TIN.update(z='14121C', Z='262133', x='39324A', X='564B6B', o='9C8B78', O='E3D3B4', q='FFF9E8', e='5DB32A', E='BDF25A', F='F8FFDC'); t = H.T(); f = t.f
    f('Z', (10, 313, 1), (22, 256), (66, 226), (204, 226), (248, 256), (260, 313, 1)); f('z', (10, 313, 1), (22, 256), (66, 226), (98, 228, 1), (84, 270), (92, 313, 1)); f('x', (204, 226), (248, 256), (260, 313, 1), (232, 313, 1), (222, 268))
    for i, (x, y) in enumerate(((74, 262), (92, 280), (113, 292), (136, 297), (159, 292), (180, 280), (198, 262))): e = 10 if i == 3 else 8; f('o', (x - e, y - e), (x + e, y - e), (x + e, y + e * .7), (x, y + e * 1.3), (x - e, y + e * .7)); f('O', (x - e * .5, y - e), (x + e, y - e), (x + e, y + e * .5), (x, y + e)); f('z', (x - e * .5, y - 1), (x - 1, y - 1), (x - 1, y + 4), (x - e * .5, y + 4)); f('z', (x + 2, y - 1), (x + e * .7, y - 1), (x + e * .7, y + 4), (x + 2, y + 4))      # colar de cranios
    f('Z', (34, 214), (44, 112), (84, 40), (120, 12), (152, 2, 1), (160, 22), (204, 60), (232, 124), (240, 214), (206, 246), (136, 256), (66, 246)); f('z', (34, 214), (44, 112), (84, 40), (120, 12), (134, 16, 1), (92, 74), (68, 140), (72, 214), (92, 251, 1), (66, 246)); f('x', (160, 22), (204, 60), (232, 124), (240, 214), (214, 236, 1), (212, 140), (186, 78))
    f('X', (178, 40, 1), (206, 66), (226, 118), (232, 176, 1), (214, 116), (198, 74)); f('z', (70, 206), (74, 122), (104, 72), (136, 58), (170, 72), (198, 122), (204, 206), (174, 240), (136, 248), (98, 240))      # sombra do capuz
    f('o', (84, 140), (96, 96), (136, 78), (176, 96), (190, 140), (182, 178), (166, 192, 1), (162, 222), (136, 232), (110, 222), (106, 192, 1), (92, 178)); f('O', (128, 80, 1), (150, 80), (178, 98), (190, 140), (182, 178), (166, 192, 1), (162, 222), (136, 232), (124, 200), (136, 160), (120, 120)); f('q', (152, 84, 1), (178, 102), (188, 140), (182, 160, 1), (172, 116))      # cranio
    for s in (1, -1):
        X = lambda v: 137 + s * v
        f('z', (X(10), 150), (X(16), 130), (X(34), 126), (X(48), 138), (X(44), 162), (X(26), 170), (X(13), 164)); f('e', (X(18), 150), (X(24), 139), (X(36), 139), (X(41), 149), (X(35), 159), (X(23), 160)); f('E', (X(23), 150), (X(27), 143), (X(35), 144), (X(36), 151), (X(30), 156)); f('F', (X(27), 149), (X(30), 146), (X(33), 149), (X(30), 152))
        f('E', (X(38), 138, 1), (X(44), 122), (X(56), 104, 1), (X(52), 124), (X(47), 142, 1)); f('e', (X(42), 134, 1), (X(49), 112), (X(64), 92, 1), (X(56), 120), (X(48), 142, 1)); f('z', (X(8), 118, 1), (X(28), 116), (X(52), 104, 1), (X(46), 126), (X(26), 126))
    f('z', (137, 162, 1), (146, 184, 1), (138, 180, 1), (129, 184, 1)); f('z', (108, 196, 1), (137, 201), (166, 196, 1), (164, 203, 1), (137, 208), (110, 203, 1))
    for x in range(114, 164, 9): f('z', (x, 192, 1), (x + 2.4, 192, 1), (x + 2.4, 214, 1), (x, 214, 1))
    f('z', (150, 84, 1), (156, 98, 1), (150, 106, 1), (158, 122, 1), (152, 106, 1), (158, 98, 1), (153, 84, 1))
    for x, y, r in ((30, 90, 7), (18, 140, 4), (246, 76, 5), (258, 130, 8), (40, 40, 4)): f('e', (x, y - 2.4 * r, 1), (x + r, y), (x, y + r), (x - r, y)); f('E', (x, y - 1.2 * r, 1), (x + r * .55, y + r * .1), (x, y + r * .6), (x - r * .55, y + r * .1))
    t.i.resize((270, 313), Image.LANCZOS).save(D / 'portrait.png')


# ------------------------------------------------------------------ adagas
def adaga(v=-1):
    q = novo(); c = (ECTO, REI, CEIFA, CARNE)[v + 1]
    if v == 1:                                                             # foice
        poli(q, [(-22, -1.5), (14, -1.5), (14, 1.5), (-22, 1.5)], '2B2438'); poli(q, [(-22, 0), (14, 0), (14, 1.5), (-22, 1.5)], '5A4C6B')
        bez = lambda a, b, d: [tuple((1 - u) ** 2 * a[m] + 2 * u * (1 - u) * b[m] + u * u * d[m] for m in (0, 1)) for u in np.linspace(0, 1, 14)]
        ponta = (-11, -19)                                                 # lamina em meia-lua: lombo escuro, fio claro
        for cor, e in ((c[0], 0), (c[1], 1.8), (c[2], 4.2), (c[3], 6.4)): poli(q, bez((18 - e, 3 - e * .3), (21 - e * 1.15, -17 + e * 1.1), ponta) + bez((10, 0), (10, -9), ponta)[::-1], cor)
        ponto(q, 13, 1, 3.4, OSSO[1]); ponto(q, 13, 1, 2.2, OSSO[3]); return q
    onda = [(0, 0), (4, 1.6), (8, -1.2), (12, 1.4), (16, -.8), (22, 0)]
    if v == 2:                                                             # garra viva
        poli(q, [(-4, -5), (6, -6), (15, -4), (24, 3), (14, .5), (6, 2), (12, 6), (4, 5), (-4, 5)], c[0]); poli(q, [(-3, -3.6), (6, -4.6), (14, -3), (21, 1.4), (12, -1), (4, .6), (-3, 3.4)], c[1]); poli(q, [(-2, -2.6), (6, -3.8), (13, -2.6), (5, -1.6)], c[2])
        ponto(q, 1, 0, 3.2, 'FFF0C0'); ponto(q, 1.6, 0, 1.6, '14081F')
        for x, y in ((8, -7), (13, -5.5)): poli(q, [(x - 2, y + 2), (x + 1, y - 3), (x + 2, y + 2)], OSSO[2])
    else:                                                                  # lamina ondulada
        for e, cor in ((3.6, c[0]), (2.5, c[1]), (1.4, c[2])): poli(q, [(x, y + e * (1 - x / 26)) for x, y in onda] + [(x, y - e * (1 - x / 26)) for x, y in onda[::-1]], cor)
        for (x0, y0), (x1, y1) in zip(onda, onda[1:]): risco(q, x0 - 1, y0, x1 + 1, y1, .9, [c[3]] * 4)
    poli(q, [(-3, -6), (0, -5), (1, 0), (0, 5), (-3, 6), (-2, 0)], OSSO[1]); poli(q, [(-2.4, -4.6), (0, -4), (.4, 0), (0, 4), (-1.4, 0)], OSSO[2])
    poli(q, [(-12, -1.8), (-2, -1.8), (-2, 1.8), (-12, 1.8)], '2B2438')
    for x in (-10, -7, -4): poli(q, [(x, -1.8), (x + 1, -1.8), (x + 1, 1.8), (x, 1.8)], '5A4C6B')
    ponto(q, -14, 0, 3.4, OSSO[1]); ponto(q, -14, .3, 2.6, OSSO[2 + (v == 0)]); ponto(q, -14.6, 1.1, .7, c[1]); ponto(q, -14.6, -1.1, .7, c[1])
    if v == 0:
        for y in (-7, 7): ponto(q, -2, y, 1.6, REI[2])
    return q


# ------------------------------------------------------------------ mortos
def crane(q, x, y, r, s, olho_, boca=0.0, coroa=False, cor=OSSO):
    poli(q, [(x + r * math.cos(a) * 1.05, y + r * math.sin(a)) for a in np.linspace(0, TAU, 16)], cor[1]); poli(q, [(x + s * r * .18 + r * .86 * math.cos(a), y + r * .12 + r * .84 * math.sin(a)) for a in np.linspace(0, TAU, 16)], cor[2]); poli(q, [(x + s * r * .3, y + r * .8), (x + s * r * .8, y + r * .4), (x + s * r * .5, y + r * .3)], cor[3])
    poli(q, [(x - s * r * .1, y - r * .6), (x + s * r * .95, y - r * .5), (x + s * r * .85, y - r * (1.15 + boca)), (x + s * r * .1, y - r * (1.2 + boca))], cor[2]); poli(q, [(x + s * r * .1, y - r * .78), (x + s * r * .9, y - r * .72), (x + s * r * .85, y - r * (.86 + boca)), (x + s * r * .15, y - r * (.92 + boca))], '14121C')
    for k in (.12, .7): ponto(q, x + s * r * k, y - r * .05, r * .27, '14121C'); ponto(q, x + s * r * (k + .05), y - r * .02, r * .15, olho_)
    if coroa:
        poli(q, [(x - r, y + r * .6), (x - r * 1.1, y + r * 1.7), (x - r * .5, y + r * 1.15), (x, y + r * 1.9), (x + r * .5, y + r * 1.15), (x + r * 1.1, y + r * 1.7), (x + r, y + r * .6)], REI[1]); poli(q, [(x - r * .8, y + r * .75), (x - r * .9, y + r * 1.3), (x - r * .5, y + r), (x, y + r * 1.5), (x + r * .5, y + r), (x + r * .9, y + r * 1.3), (x + r * .8, y + r * .75)], REI[2])


def membro(q, pts, w, c1, c2):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        l = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / l, (x1 - x0) / l
        poli(q, [(x0 + nx * w, y0 + ny * w), (x1 + nx * w * .8, y1 + ny * w * .8), (x1 - nx * w * .8, y1 - ny * w * .8), (x0 - nx * w, y0 - ny * w)], c1); poli(q, [(x0 + nx * w * .7, y0 + ny * w * .7), (x1 + nx * w * .5, y1 + ny * w * .5), (x1, y1), (x0, y0)], c2)
    for x, y in pts: ponto(q, x, y, w * .95, c1)


def esqueleto(v, fase=0.0, bate=None, sobe=1.0):
    """sobe 0..1 = saindo da terra; bate 0..1 = golpe"""
    q = novo(); c = (ECTO, REI, CEIFA, CARNE)[v + 1]; o = OSSO; pe = -14; B = pe + 11 + abs(math.sin(fase)) * 1.2; ab = 0 if bate is None else math.sin(bate * math.pi)
    lean = 2 + 5 * ab
    if v == 1:                                                             # espectro encapuzado
        for k in range(7): x = -7 + k * 2.2; h = 5 + 2.2 * math.sin(fase * 2 + k * 1.4); poli(q, [(x - 1.6, B + 2), (x + 1.8, B + 2), (x + .6 - 1.5 * math.sin(fase + k), B - h)], c[0] if k % 2 else c[1])
        poli(q, [(-8, B + 1), (-6, B + 11), (-1 + lean, B + 15), (6 + lean, B + 11), (8, B + 1), (0, B - 3)], c[0]); poli(q, [(-4, B + 1), (-1, B + 12), (4 + lean, B + 11), (6, B + 2)], c[1])
        poli(q, [(-6 + lean, B + 10), (-5 + lean, B + 19), (1 + lean, B + 25), (7 + lean, B + 20), (8 + lean, B + 12), (2 + lean, B + 9)], c[0]); crane(q, 2.4 + lean, B + 15.5, 4.2, 1, c[2])
        braco = [(2 + lean, B + 9), (9 + lean + 3 * ab, B + 8 - 6 * ab)]; membro(q, braco, 1.5, c[0], c[1]); m = braco[-1]
    else:
        for s_, f0 in ((-1, math.pi), (1, 0)):
            a = math.sin(fase + f0); joelho = (1.2 * s_ + 3.4 * a + 1, B - 5); pes = (s_ + 5.2 * a, pe + max(0, math.cos(fase + f0)) * 3 if bate is None else pe); membro(q, [(s_ * 1.4, B), joelho, pes], 1.25, o[1] if s_ < 0 else o[1], o[2] if s_ > 0 else o[1]); poli(q, [(pes[0] - 1.4, pes[1] + .6), (pes[0] + 3.2, pes[1] + .4), (pes[0] + 3.2, pes[1] - 1), (pes[0] - 1.4, pes[1] - 1)], o[2] if s_ > 0 else o[1])
        membro(q, [(-1 + lean * .6, B + 9), (-6 + lean, B + 6 + 1.5 * math.sin(fase)), (-3 + lean, B + 2)], 1.1, o[1], o[1])
        poli(q, [(-3.6, B + 1.6), (3.6, B + 1.6), (2.4, B - 2), (-2.4, B - 2)], o[1]); poli(q, [(-1, B + 1), (3, B + 1), (2, B - 1), (0, B - 1)], o[2]); membro(q, [(0, B + 1), (lean * .5, B + 9)], 1, o[1], o[2])
        for k in range(3): y = B + 4.2 + k * 2.4; x = lean * .5 * (k + 1.4) / 3.4; poli(q, [(x - 4.2, y), (x + 4.4, y + .4), (x + 4.4, y + 1.7), (x - 4.2, y + 1.3)], o[2]); poli(q, [(x + 1, y + .3), (x + 4.4, y + .5), (x + 4.4, y + 1.7), (x + 1, y + 1.5)], o[3])
        ponto(q, lean * .4 + .6, B + 5.6, 1.5, c[1]); ponto(q, lean * .4 + .8, B + 5.8, .8, c[2])                                                 # alma acesa no peito
        if v == 0: poli(q, [(-5 + lean * .6, B + 8), (5 + lean * .6, B + 8), (6.4 + lean * .6, B + 12.4), (-6 + lean * .6, B + 12)], REI[1]); poli(q, [(0 + lean * .6, B + 8.6), (4.6 + lean * .6, B + 8.6), (5.6 + lean * .6, B + 11.6), (0 + lean * .6, B + 11.6)], REI[2])
        crane(q, 1.4 + lean, B + 16.4, 4.9, 1, c[2], .15 * ab, v == 0)
        cot = (6 + lean, B + 6.5 + 6 * ab); m = (10.5 + lean + 3 * ab, B + 8 - 3 * ab + 2 * math.cos(fase)); membro(q, [(2.4 + lean * .6, B + 10.4), cot, m], 1.2, o[1], o[2])
    ang = 1.15 if bate is None else 2.3 - 3.2 * min(1, bate * 1.6); L = 17 if v == 0 else 14
    poli(q, gira([(-3, -1), (L * .7, -2), (L, 0), (L * .7, 1.6), (-3, 1)], ang, *m), c[0] if v != 0 else REI[0]); poli(q, gira([(0, -.6), (L * .7, -1.2), (L - 1.5, 0), (0, .6)], ang, *m), c[2]); poli(q, gira([(-1, -2.6), (.6, -2.6), (.6, 2.6), (-1, 2.6)], ang, *m), o[1])
    if bate is not None and .15 < bate < .85: corte(q, 25, 1.3, 1.3 - 2.7 * min(1, bate * 1.6), 6, c, -1, max(0, bate - .5))
    if sobe < 1:                                                           # corpo sobe por tras da terra
        d = int(round((1 - sobe) * 34)); q = np.roll(q, d, 0); q[:d] = 0; q[int(C - pe) + 1:] = 0
        for i in range(9): z = i * 1.9; x = (i - 4) * 3.4; h = (4.5 - abs(i - 4) * .6) * min(1, sobe * 2 + .3) * (1.15 - sobe * .7); poli(q, [(x - 2.6, pe - 1.5), (x - .6 + math.sin(z), pe + h), (x + 2.6, pe - 1.5)], ('2B2438', '453A55', '1C1728')[i % 3])
        for i in range(4): t = (sobe * 1.5 + i * .27) % 1; ponto(q, (i - 1.5) * 7, pe + 22 * t, 1.6 * (1 - t), c[1 + i % 2])
    return q


def aberracao(fase=0.0, bate=None, sobe=1.0):
    q = novo(); c = CARNE; pe = -30; ab = 0 if bate is None else math.sin(min(1, bate * 1.15) * math.pi); r = 1 + .04 * math.sin(fase * 2); B = pe + 13 + 1.6 * abs(math.sin(fase)); av = 6 * ab
    for i in range(3):                                                    # tentaculos nas costas
        pts = [(-10 - 3 * i + av * .4, B + 20 + 6 * i)]
        for k in range(1, 7): pts.append((pts[-1][0] - 4.2 + k * .5, pts[-1][1] + 3.4 * math.sin(fase * 1.3 + k * .9 + i * 2) + (2.5 - i) * .9))
        for k, (p0, p1) in enumerate(zip(pts, pts[1:])): membro(q, [p0, p1], 3.1 - .42 * k, c[0], c[1])
        ponto(q, *pts[-1], 1.2, OSSO[2])
    for s_, f0 in ((-1, math.pi), (1, 0)):
        a = math.sin(fase + f0); px_ = s_ * 7 + 6 * a - 2; membro(q, [(s_ * 6 - 2, B + 5), (s_ * 8 + 4 * a - 1, B - 3), (px_, pe + 2 + max(0, math.cos(fase + f0)) * 3)], 4.6, c[0], c[1]); poli(q, [(px_ - 5, pe), (px_ - 4, pe + 4), (px_ + 5, pe + 4), (px_ + 9, pe)], c[0])
        for d in (3, 6): poli(q, [(px_ + d - 1, pe + 2.4), (px_ + d + 3, pe), (px_ + d - 1, pe)], OSSO[2])
    corpo = [(-17, B + 14), (-15, B + 27), (-6, B + 36), (6 + av * .5, B + 37), (16 + av, B + 29), (17 + av * .6, B + 14), (11, B + 3), (-4, B), (-14, B + 4)]; m = (0, B + 17)
    def esc(e, dx=0, dy=0): return [(m[0] + (x - m[0]) * e * r + dx, m[1] + (y - m[1]) * e * r + dy) for x, y in corpo]
    poli(q, esc(1.06), c[0]); poli(q, esc(.96), c[1]); poli(q, esc(.7, 3.5, 4.5), 'C23A5C'); poli(q, esc(.42, 5, 8.5), c[2])
    for x, y, rr in ((-9, 26, 3), (-12, 13, 2.4), (-3, 5, 2.6), (12, 8, 2.2)): ponto(q, x, B + y, rr, c[0]); ponto(q, x + .5, B + y + .6, rr * .6, c[2])                       # bolhas
    for k in range(4): y = B + 6 + 4.6 * k; poli(q, [(2 + k, y), (13 + av * .5 - k * .4, y + 1.4), (14 + av * .5 - k * .4, y + 3), (2 + k, y + 1.8)], OSSO[1 + (k > 0)])          # costelas
    for x, y, a in ((-16, 24, 2.6), (-11, 33, 2.2), (-3, 38, 1.8)): poli(q, gira([(-2, -2.6), (8.5, 0), (-2, 2.6)], a, x, B + y), OSSO[1]); poli(q, gira([(-1, -1), (7, 0), (-1, 1.8)], a, x, B + y), OSSO[3])      # espinhos
    crane(q, 9 + av, B + 30, 7.4, 1, ECTO[2], .1 + .4 * ab); crane(q, -3 + av * .4, B + 27, 3.6, 1, ECTO[2])
    for x, y, rr in ((3, 21, 2.6), (-8, 19, 2), (13, 19.5, 1.7)): ponto(q, x, B + y, rr + .9, c[0]); ponto(q, x, B + y, rr, 'FFF0C0'); ponto(q, x + .8, B + y, rr * .5, '14081F')      # olhos espalhados
    membro(q, [(-12, B + 24), (-20, B + 13 + 2 * math.sin(fase)), (-15, B + 3)], 4, c[0], c[1])                                                                                    # braco de tras
    sob = 13 * (1 - min(1, (bate or 0) * 2)) if bate is not None else 0; mao = (25 + av * 1.6, B + 9 + sob * 1.5 - 13 * ab * (bate is not None and bate > .4)); membro(q, [(13 + av * .7, B + 25), (23 + av, B + 21 + sob), mao], 5.4, c[0], c[1])
    ponto(q, *mao, 7, c[0]); ponto(q, mao[0] + .6, mao[1] + .8, 5.6, c[1]); ponto(q, mao[0] + 1.6, mao[1] + 2, 3, c[2])
    for k in range(3): a = -.1 - .55 * k; poli(q, gira([(4, -2), (13, 0), (4, 2)], a, *mao), OSSO[1]); poli(q, gira([(4, -.6), (11.5, 0), (4, 1.4)], a, *mao), OSSO[3])
    if bate is not None and bate > .45:
        e = (bate - .45) / .55; risco(q, mao[0] - 30 * e, pe, min(46, mao[0] + 22 * e), pe, 3.4 * (1 - e) + .6, c)
        for k in range(6): a = .3 + k * .5; d = 8 + 16 * e; poli(q, gira([(-2, -1.6), (3.5, 0), (-2, 1.6)], a, mao[0] + d * math.cos(a), pe + 2 + d * .8 * math.sin(a)), ('453A55', c[2])[k % 2])
    if sobe < 1:
        d = int(round((1 - sobe) * 70)); q = np.roll(q, d, 0); q[:d] = 0; q[int(C - pe) + 1:] = 0
        for i in range(11): x = (i - 5) * 6; h = (12 - abs(i - 5) * 1.6) * min(1, sobe * 2 + .3) * (1.2 - sobe * .8); poli(q, [(x - 5, pe - 1.5), (x - 1 + 2 * math.sin(i * 1.9), pe + h), (x + 5, pe - 1.5)], ('2B2438', '453A55', c[0])[i % 3])
    return q


def espirito_alma(c, k, n=6, r=6.4):
    """cranio em chamas; a chama sobe para tras (o desenho aponta para a direita)"""
    q = novo()
    for camada, (cor, e) in enumerate(((c[0], 1.0), (c[1], .8), (c[2], .5))):
        for i in range(5):
            y = (i - 2) * r * .5; L = (r * (2.7 - abs(i - 2) * .5) + 2.4 * math.sin(k * TAU / n + i * 2.1)) * e; poli(q, [(r * .3, y + r * .52 * e), (-L * .5, y + r * .42 * e + math.sin(k * TAU / n + i)), (-L, y * .72), (-L * .5, y - r * .42 * e), (r * .3, y - r * .52 * e)], cor)
    crane(q, r * .15, r * .1, r * .95, 1, c[2], .12 + .12 * math.sin(k * TAU / n), cor=[c[0], c[1], c[3], 'FFFFFF']); return q


def folha(v):
    c = (ECTO, REI, CEIFA, CARNE)[v + 1]; monstro = v == 2
    lin = []
    d0 = []
    for k in range(4):                                                     # adaga espectral em voo
        q = novo()
        for i, y in enumerate((-4, 0, 4)): risco(q, -34 + 3 * ((k + i) % 3), y, -2, y * .5, 2.2 - abs(y) * .2, c[:3])
        a = adaga(-1 if v == 1 else v); m = a[..., 3] > 0; q[m] = a[m]; faiscas(q, 3, 18, 1.4, c, 40 + k); d0.append(q)
    lin.append(d0); lin.append([espirito_alma(c, k) for k in range(6)])
    corre = lambda f: aberracao(f) if monstro else esqueleto(v, f)
    lin.append([corre(k * TAU / 6) for k in range(6)])
    fc = []
    for k in range(4):                                                     # foice girando (so o ceifador usa)
        q = novo()
        for j in range(2): corte(q, 34, j * math.pi + 2.2, j * math.pi + .1, 10 - k % 2 * 2, c[:3], -1)
        a = adaga(1); m = a[..., 3] > 0; q[m] = a[m]; fc.append(q)
    lin.append(fc)
    sb = [.08, .2, .38, .58, .78, .92, 1]; lin.append([(aberracao(0, None, e) if monstro else esqueleto(v, 0, None, e)) for e in sb])
    bt = [.02, .3, .5, .72, .98]; lin.append([(aberracao(.6, e) if monstro else esqueleto(v, .6, e)) for e in bt])
    lin.append([desfaz(d0[k], 4)[k] for k in range(4)])
    ruina = []
    base = corre(0)
    for k in range(6):                                                     # desmonta: ossos caem e a alma sobe
        q = novo(); t = (k + 1) / 6; rnd = np.random.default_rng(6); E_ = 2 if monstro else 1; chao = -30 if monstro else -14
        for i in range(12 if monstro else 8):
            x, y = rnd.uniform(-9, 9) * E_ * (1 + t * .7), max(chao + 1, rnd.uniform(-6, 14) * E_ - 46 * E_ * t * t); a = rnd.uniform(0, 6) + t * 7 * (y > chao + 1.1)
            if t < .95 or i % 2: poli(q, gira([(-3.2 * E_, -1), (3.2 * E_, -1), (3.2 * E_, 1), (-3.2 * E_, 1)], a, x, y), (CARNE if monstro and i % 2 else OSSO)[1 + (i % 2)]); ponto(q, x + 3 * E_ * math.cos(a), y + 3 * E_ * math.sin(a), 1.3 * E_, (CARNE if monstro and i % 2 else OSSO)[2])
        if k < 5: ponto(q, 0, chao + 14 + 34 * t, 4.6 * (1 - t) + 1, c[1]); ponto(q, 0, chao + 15 + 34 * t, 2.8 * (1 - t) + .6, c[3])
        ruina.append(q)
    lin.append(ruina); lin.append(brilho(18, c, 3)); lin.append(brilho(14, c, 4))
    lin.append(flutua(8, c, 12 + v, lambda q, x, y, s, r, cc: s > .3 and (ponto(q, x, y, 2 * s, cc[1]), ponto(q, x, y + 1.5, 1.2 * s, cc[2])), 5)); lin.append(poeira(['2B2438', '453A55', c[1]], 2))
    if v < 0:
        i1 = novo(); e1 = esqueleto(0, .8)
        for dx, dy, e in ((-19, 6, 1), (19, 6, 1), (0, -8, 1)): f = np.roll(e1, (dy, dx), (0, 1)); m = f[..., 3] > 0; i1[m] = f[m]
        i2 = novo(); corte(i2, 38, 2.6, .2, 9, CEIFA[:3], -1); f = np.array(Image.fromarray(adaga(1)).resize((144, 144), 0))[24:120, 24:120]; m = f[..., 3] > 0; i2[m] = f[m]
        lin.append([moldura('2A1A08', 'FFD966', i1), moldura('08222B', '7EF0E0', i2), moldura('240814', 'E8587A', aberracao(.4))])
    if v >= 0: lin.append([novo()])
    lin.append([desfaz(fc[k], 4)[k] for k in range(4)])                      # linha 13: rastro da foice
    def so_foice(q): w = adaga(1); m = w[..., 3] > 0; q[m] = w[m]
    g = volta(so_foice, -2, 31, 10, [CEIFA], laminas=1, frente=-.6, cauda=3.4, chao=CEIFA[1]); lin += [g[:8], g[8:]]      # 14 e 15: uma volta da foice
    return lin


# ------------------------------------------------------------------ poderes
def mao_cova():
    """maos que rompem a terra, agarram e afundam"""
    out = []
    for k in range(8):
        q = novo(); t = k / 8; pe = -24; alt = (.35, .75, 1, 1.05, 1, .98, 1.02, 1)[k]; fecha = (0, 0, .1, .9, 1, .5, .1, 0)[k]; bal = 2.5 * math.sin(t * TAU)
        for x0, h, e, frente in ((-15, 25, .8, 0), (14, 29, .85, 0), (0, 40, 1.15, 1)):
            H_ = h * alt; topo = (x0 + bal * (1 + frente * .6) * (1 if x0 >= 0 else -1), pe + H_); o = OSSO if frente else [OSSO[0], '7C6E62', 'BDAE96', OSSO[2]]
            membro(q, [(x0 - 2, pe - 1), (x0 + bal * .3, pe + H_ * .55), topo], 2.5 * e, o[1], o[2]); poli(q, [(x0 - 5 * e, pe - 1), (x0 - 3.6 * e, pe + H_ * .46), (x0 - 1, pe + H_ * .34), (x0 + 2, pe + H_ * .5), (x0 + 5.4 * e, pe - 1)], '39324A' if frente else '262133')
            ponto(q, topo[0], topo[1] + 2 * e, 4.4 * e, o[1]); ponto(q, topo[0] + .6, topo[1] + 2.6 * e, 3.4 * e, o[2])
            for d in range(5):
                a = 1.57 + (d - 2) * .46 * (1 - fecha * .35); b1 = (topo[0] + 5 * e * math.cos(a), topo[1] + 2 * e + 5 * e * math.sin(a)); a2 = a - fecha * 1.9 * (1 if d < 3 else -1); L = (4.6, 6, 6.6, 6, 4.2)[d] * e; b2 = (b1[0] + L * math.cos(a2), b1[1] + L * math.sin(a2)); a3 = a2 - fecha * .9 * (1 if d < 3 else -1); b3 = (b2[0] + L * .75 * math.cos(a3), b2[1] + L * .75 * math.sin(a3)); membro(q, [b1, b2, b3], 1.25 * e, o[1], o[2 + frente]); ponto(q, *b3, .9, ECTO[2])
        for i in range(13): x = (i - 6) * 4.4; h = 5 - abs(i - 6) * .5 + 1.4 * math.sin(i * 2.2 + (k < 2) * k); poli(q, [(x - 3.4, pe - 2.5), (x - .8 + math.sin(i * 1.9), pe + h), (x + 3.4, pe - 2.5)], ('2B2438', '453A55', '1C1728')[i % 3])
        for i in range(5): u = (t + i * .2) % 1; ponto(q, (i - 2) * 10 + 2 * math.sin(u * 6), pe + 44 * u, 1.9 * (1 - u), ECTO[1 + i % 2])
        out.append(q)
    return out


def garra_area():
    """area do ataque das maos: tres rasgos no chao, comecando na borda esquerda"""
    q = novo()
    for y, L in ((-13, 74), (0, 92), (13, 74)): risco(q, -47, y * .4, -47 + L, y, 6, ECTO); risco(q, -40, y * .5, -47 + L * .8, y, 2, ['FFFFFF'] * 4)
    faiscas(q, 9, 38, 2, ECTO, 5); return [q]


if __name__ == '__main__':
    folha_heroi(); retrato()
    for v in range(-1, 3):
        Image.fromarray(adaga(v)).crop(Image.fromarray(adaga(v)).getbbox()).save(D / ('gun.png' if v < 0 else f'gun-{v}.png')); linhas = folha(v); s = np.zeros((N * len(linhas), N * 8, 4), np.uint8)
        for y, l in enumerate(linhas):
            for x, q in enumerate(l): s[y * N:y * N + N, x * N:x * N + N] = q
        Image.fromarray(s).save(D / ('fx.png' if v < 0 else f'fx-{v}.png')); print('necromante', v, s.shape)
    linhas = [[espirito_alma(ECTO, k, 6, 8.5) for k in range(6)], mao_cova(), garra_area()]; s = np.zeros((N * 3, N * 8, 4), np.uint8)
    for y, l in enumerate(linhas):
        for x, q in enumerate(l): s[y * N:y * N + N, x * N:x * N + N] = q
    Image.fromarray(s).save(D / 'hab.png')
