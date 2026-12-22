#!/usr/bin/env python3
"""Desenha os herois novos (hero.png) no padrao do jogo: 32x32, esguios, sem contorno, poucas cores, olhando para a direita.
Linha 0 = parado (4), linha 1 = correndo (6), linha 2 = atirando parado (1). Uso: python3 tools/gera_herois.py"""
import math, pathlib
from PIL import Image

P = pathlib.Path(__file__).parent.parent / 'packs'
COR = dict(n='1F2740', N='2D3A58', M='41557A', t='344B4C', g='577163', G='7E9A83', r='FD5161', R='B02A48', c='F5D6C1', C='D3A08F', w='FFF6EE',
           v='3A2466', V='6B3FC4', L='B48CFF', y='E0A03A', Y='FFD98A', b='2A62A8', B='4FA6EE', i='A8E6FF', I='E9FBFF', k='14182A')


def rgb(c): h = COR[c]; return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


class Q:
    def __init__(s): s.i = Image.new('RGBA', (32, 32)); s.p = s.i.load()
    def px(s, x, y, c):
        x, y = round(x), round(y)
        if c not in '. ' and 0 <= x < 32 and 0 <= y < 32: s.p[x, y] = rgb(c)
    def mapa(s, x, y, linhas, inclina=0):
        n = len(linhas)
        for j, l in enumerate(linhas):
            for i, c in enumerate(l): s.px(x + i + (inclina * (n - j) // n if inclina else 0), y + j, c)
    def faixa(s, x, y, n, fase, cores, queda=.35, onda=1.3, larg=2):
        """pano solto ao vento, para tras"""
        for k in range(n):
            yy = y + queda * k + onda * math.sin(fase - k * .75) * k / n
            for w in range(larg if k < n - 2 else 1): s.px(x - k, yy + w, cores[min(len(cores) - 1, w)])


# pernas: (frente, tras) = joelho dx, pe dx, pe dy  em 6 quadros de corrida
CORRE = (((3, 5, 0), (-2, -5, -2)), ((2, 2, 0), (-1, -4, -3)), ((0, -2, 0), (2, 0, -3)), ((-2, -5, -2), (3, 5, 0)), ((-1, -4, -3), (2, 2, 0)), ((2, 0, -3), (0, -2, 0)))


def perna(q, x, y, h, j, p, dy, cor, pe):
    for k in range(h):
        t = k / max(1, h - 1); xx = x + (j * t * 2 if t < .5 else j + (p - j) * (t - .5) * 2); yy = y + k + (dy * t)
        q.px(xx, yy, cor[0]); q.px(xx + 1, yy, cor[1])
    q.px(x + p, y + h + dy, pe); q.px(x + p + 1, y + h + dy, pe); q.px(x + p + 2, y + h + dy, pe)


KENJI = ["....NN.......",
         "...NNNM......",
         "....nN.......",
         "...NNNNNM....",
         "..NNNNNNNMM..",
         ".nNNNNNNNNMM.",
         ".nNNNNNNNNNM.",
         ".rrrrrrrrrrr.",
         ".nNNnNCccccc.",
         ".nnNnCccnccn.",
         "..nnnCccncck.",
         "...nnCCccccc.",
         "....nCCCccc.."]
KENJI_T = ["...rrrrrr..",
           "..RrrrrrrR.",
           ".NNRRcNNNM.",
           ".NNNNccNNNM",
           ".nNNNcNNNNM",
           ".nnNNNNNNM.",
           "..nRrrrrr..",
           "..nNNNNNN.."]


def kenji(q, b, f, passo, inc, tiro):
    q.faixa(9 + inc, 11 + b, 9, f * 1.05, 'rR', .25, 2); q.faixa(10 + inc, 17 + b, 7, f * 1.05 + 1, 'rR', .5, 1.6)
    a = CORRE[passo] if passo is not None else ((1, 1, 0), (-1, -2, 0))
    perna(q, 13, 26 + b, 4 - b, *a[1], 'tt', 'k'); perna(q, 16, 26 + b, 4 - b, *a[0], 'gG' if passo is None else 'tg', 'n')
    for y in range(4):                                                      # hakama
        for x in range(11 - y // 2, 20 + y // 2): q.px(x + (a[0][0] + a[1][0]) * y * .12, 24 + b + y, 'g' if x > 15 else 't')
    q.mapa(10 + inc // 2, 16 + b, KENJI_T); q.mapa(9 + inc, 4 + b, KENJI)
    y = 19 + b; [q.px(x, y - (tiro and x > 19), 'N' if x < 20 else 'c') for x in range(17, 22 + 2 * tiro)]; [q.px(x, y + 1 - (tiro and x > 19), 'n' if x < 20 else 'C') for x in range(17, 22 + 2 * tiro)]


CHAPEU = [".........cc.........",
          "........cwwc........",
          ".......ccwwcc.......",
          "......Cccwwccc......",
          "....CCcccwwcccc.....",
          "...CCccccwwccccc....",
          ".CCCccccccwcccccccc.",
          "CCCCCCCccccccccccccc",
          "..kkkkkkkkkkkkkkkk.."]
TOMO_R = ["....kkkkkYkkYk..",
          "....vkkkkYkkYk..",
          "...vvVVVVVVVVL..",
          "..vvVVVVVVVVVLL.",
          "..vvvVVVVVVVVL.."]
TOMO_T = ["..vvVVVVVVV..",
          ".tttgVVVVggG.",
          ".ttttgggggGG.",
          ".tttttggYgGG.",
          ".tttttgggggG.",
          ".tttttggYgGG.",
          ".ttttttggggG.",
          "ttttttgggggGG",
          "ttttttggggGGG"]


def tomo(q, b, f, passo, inc, tiro):
    a = CORRE[passo] if passo is not None else ((1, 1, 0), (-1, -2, 0))
    q.faixa(9 + inc, 14 + b, 8, f * 1.05, 'Vv', .45, 1.8)
    perna(q, 13, 27 + b, 3 - b, *a[1], 'nn', 'k'); perna(q, 16, 27 + b, 3 - b, *a[0], 'nN', 'k')
    q.mapa(9 + inc // 2, 16 + b, TOMO_T)
    for x in range(13): d = math.sin(f * 1.05 + x * .6); q.px(9 + x - (passo is not None), 25 + b + (d > .1), 'y' if x < 5 else 'Y'); q.px(9 + x - (passo is not None), 24 + b + (d > .1), 't' if x < 5 else 'g')
    q.mapa(8 + inc, 12 + b, TOMO_R); q.mapa(5 + inc, 4 + b, CHAPEU)
    for k in range(3): q.px(22 + inc, 13 + b + k, 'r' if k < 2 else 'R')           # borla vermelha do chapeu
    y = 20 + b; [q.px(x, y - (tiro and x > 19), 'g' if x < 20 else 'c') for x in range(17, 22 + 2 * tiro)]; [q.px(x, y + 1 - (tiro and x > 19), 't' if x < 20 else 'C') for x in range(17, 22 + 2 * tiro)]


RIN = ["..bBBBBBBi...",
       "..bBBBBBiii..",
       "..bBBBBBBii..",
       ".bbBBBBBBBii.",
       ".bbBBBBBBBBi.",
       ".bbBnnnnnnni.",
       ".bbNnIcccIcc.",
       ".bbNnccIkcIk.",
       ".bbBnCccccCc.",
       ".bbBBnNNNNNM.",
       "..bbBNNNNNM..",
       "...bbbNNNN..."]
RIN_T = ["..iiIIIIi..",
         ".bbiiIIIi..",
         "..nNNNNNM..",
         "..nNNBNNNM.",
         "..nnNBNNM..",
         "...nNNNNM..",
         "...iiIIIi..",
         "..nnNNNNM..",
         "..nNNNNNNM."]


def rin(q, b, f, passo, inc, tiro):
    a = CORRE[passo] if passo is not None else ((1, 1, 0), (-1, -2, 0))
    q.faixa(10 + inc, 15 + b, 10, f * 1.05, 'IiB', .28, 1.7, 3)
    perna(q, 13, 25 + b, 5 - b, *a[1], 'nn', 'b'); perna(q, 16, 25 + b, 5 - b, *a[0], 'nN', 'B')
    if passo is None: q.px(16, 28, 'i'); q.px(17, 28, 'i')
    q.mapa(11 + inc // 2, 16 + b, RIN_T); q.mapa(9 + inc, 5 + b, RIN)
    q.mapa(9 + inc, 1 + b, ['.b.....', '.bB...i', '.bBB.Bi', '.bBBBBi'])                 # orelhas do capuz
    y = 19 + b; [q.px(x, y - (tiro and x > 19), 'N' if x < 19 else 'i') for x in range(17, 22 + 2 * tiro)]; [q.px(x, y + 1 - (tiro and x > 19), 'n' if x < 19 else 'B') for x in range(17, 22 + 2 * tiro)]


# ------------------------------------------------------------------ retratos: tinta chapada, sem moldura, como os do jogo
from PIL import ImageDraw
E4 = 4
TIN = dict(n='272030', N='293448', M='3B4B66', t='3D5555', g='58705F', s='848B7D', c='F5D6C1', w='FFF3E8', r='FD5161', R='B93A4C', v='3A2466', V='6B3FC4', L='A67BF5', y='E0A03A', Y='FFD98A', b='2A62A8', B='4FA6EE', i='A8E6FF', I='EAFBFF')


def curva(pts, n=14):
    """linha fechada suave (Catmull-Rom); ponto com 3o valor 1 e canto vivo"""
    out = []; m = len(pts)
    for k in range(m):
        p0, p1, p2, p3 = pts[k - 1], pts[k], pts[(k + 1) % m], pts[(k + 2) % m]
        c1, c2 = len(p1) > 2, len(p2) > 2
        for j in range(n):
            u = j / n; q = []
            for a in (0, 1):
                m1 = 0 if c1 else (p2[a] - p0[a]) / 2; m2 = 0 if c2 else (p3[a] - p1[a]) / 2
                if c1: m1 = (p2[a] - p1[a]) * (1 if c2 else .8)
                if c2: m2 = (p2[a] - p1[a]) * (1 if c1 else .8)
                q.append((2 * u ** 3 - 3 * u * u + 1) * p1[a] + (u ** 3 - 2 * u * u + u) * m1 + (3 * u * u - 2 * u ** 3) * p2[a] + (u ** 3 - u * u) * m2)
            out.append((q[0] * E4, q[1] * E4))
    return out


class T:
    def __init__(s): s.i = Image.new('RGBA', (270 * E4, 313 * E4)); s.d = ImageDraw.Draw(s.i)
    def f(s, c, *pts): s.d.polygon(curva(list(pts)), fill=tuple(int(TIN[c][k:k + 2], 16) for k in (0, 2, 4)) + (255,))
    def fim(s, nome): s.i.resize((270, 313), Image.LANCZOS).save(P / nome / 'portrait.png')


def olho(t, x, y, e, iris, s=1, bravo=6):
    """olho amendoado; s = -1 espelha"""
    X = lambda v: x + s * v * e
    t.f('w', (X(-17), y + 4 * e, 1), (X(-6), y - 5 * e), (X(8), y - 6 * e), (X(18), y - bravo * e, 1), (X(10), y + 6 * e), (X(-4), y + 7 * e))
    t.f(iris, (X(-3), y - 6 * e), (X(8), y - 6 * e), (X(9), y + 3 * e), (X(3), y + 7 * e), (X(-4), y + 3 * e)); t.f('n', (X(1), y - 5 * e), (X(5), y - 5 * e), (X(5), y + 2 * e), (X(1), y + 2 * e))
    t.f('n', (X(-19), y + 5 * e, 1), (X(-7), y - 7 * e), (X(8), y - 9 * e), (X(23), y - (bravo + 6) * e, 1), (X(18), y - bravo * e), (X(8), y - 5 * e), (X(-6), y - 4 * e))


def retrato_kenji():
    t = T()
    t.f('r', (176, 112, 1), (226, 104), (262, 132, 1), (232, 128), (250, 170, 1), (214, 138), (176, 126, 1)); t.f('R', (176, 118, 1), (214, 124), (250, 170, 1), (212, 138), (176, 128, 1))       # pontas da faixa
    t.f('N', (118, 34), (108, 10), (128, 2), (138, 12), (154, 4), (164, 18), (150, 40)); t.f('M', (128, 6), (140, 14), (136, 34), (128, 34)); t.f('r', (112, 34, 1), (154, 34, 1), (152, 44, 1), (114, 44, 1))      # coque
    t.f('n', (62, 96), (74, 52), (110, 36), (160, 36), (196, 58), (208, 104), (200, 172), (182, 196), (84, 196), (66, 168))                      # cabelo de tras
    t.f('s', (108, 190, 1), (162, 190, 1), (166, 236, 1), (134, 252), (104, 236, 1)); t.f('c', (136, 212), (162, 200, 1), (166, 236, 1), (142, 246))
    t.f('N', (20, 313, 1), (30, 262), (72, 238), (104, 226, 1), (136, 292, 1), (166, 226, 1), (200, 238), (240, 262), (250, 313, 1)); t.f('n', (20, 313, 1), (30, 262), (62, 243), (54, 280), (62, 313, 1)); t.f('M', (196, 240), (240, 262), (250, 313, 1), (226, 313, 1), (222, 276))
    t.f('c', (100, 228, 1), (112, 222, 1), (140, 284, 1), (166, 222, 1), (176, 228, 1), (142, 313, 1), (132, 313, 1)); t.f('s', (100, 228, 1), (112, 222, 1), (138, 284, 1), (134, 300, 1))
    t.f('r', (70, 222), (100, 206), (138, 220), (176, 204), (204, 220), (196, 246), (168, 252), (138, 262), (104, 252), (78, 246)); t.f('R', (70, 222), (96, 214), (110, 236), (138, 262), (104, 252), (78, 246))    # lenco
    t.f('s', (80, 100), (92, 80), (178, 80), (192, 100), (188, 158), (168, 190), (138, 208), (104, 190), (84, 158)); t.f('c', (138, 84), (180, 84), (190, 104), (186, 156), (167, 188), (139, 205), (126, 178), (148, 150), (136, 122))   # rosto com meia sombra
    olho(t, 108, 142, .95, 'g', -1); olho(t, 164, 142, .95, 'g', 1)
    t.f('n', (86, 120, 1), (108, 124), (126, 133, 1), (108, 130), (86, 126, 1)); t.f('n', (186, 120, 1), (164, 124), (146, 133, 1), (164, 130), (186, 126, 1))
    t.f('g', (136, 148, 1), (143, 166, 1), (133, 167, 1)); t.f('R', (124, 183, 1), (138, 181), (152, 182, 1), (138, 185)); t.f('R', (172, 152, 1), (178, 150, 1), (170, 176, 1), (166, 175, 1))                         # cicatriz
    t.f('N', (64, 112, 1), (68, 62), (106, 40), (160, 40), (194, 60), (206, 116, 1), (196, 152, 1), (190, 108, 1), (178, 124, 1), (170, 100, 1), (150, 122, 1), (142, 98, 1), (122, 126, 1), (112, 100, 1), (94, 128, 1), (90, 106, 1), (78, 156, 1))     # franja
    t.f('M', (150, 44), (184, 58), (198, 92, 1), (178, 70), (152, 56)); t.f('M', (112, 48), (136, 44), (124, 58), (104, 70, 1))
    t.f('r', (66, 92, 1), (100, 82), (138, 79), (176, 82), (206, 94, 1), (206, 108, 1), (176, 97), (138, 94), (100, 97), (66, 107, 1)); t.f('R', (66, 92, 1), (100, 82), (108, 81, 1), (108, 96, 1), (100, 97), (66, 107, 1)); t.f('c', (128, 81, 1), (148, 81, 1), (148, 93, 1), (128, 93, 1))
    t.fim('ronin')


def retrato_tomo():
    t = T()
    t.f('g', (14, 313, 1), (26, 250), (74, 222), (196, 222), (244, 250), (256, 313, 1)); t.f('t', (14, 313, 1), (26, 250), (74, 222), (110, 222, 1), (98, 262), (112, 313, 1)); t.f('s', (196, 222), (244, 250), (256, 313, 1), (236, 313, 1), (228, 262))
    t.f('y', (128, 262, 1), (138, 262, 1), (142, 313, 1), (130, 313, 1)); t.f('Y', (152, 276), (160, 276), (160, 285), (152, 285)); t.f('Y', (154, 296), (162, 296), (162, 305), (154, 305))
    t.f('n', (78, 118, 1), (194, 118, 1), (200, 170), (180, 206), (92, 206), (72, 170)); t.f('t', (92, 120, 1), (180, 120, 1), (184, 166), (136, 184), (88, 166)); t.f('g', (136, 124, 1), (180, 124, 1), (184, 166), (140, 182))      # rosto na sombra
    olho(t, 110, 150, 1.05, 'y', -1, 3); olho(t, 164, 150, 1.05, 'y', 1, 3)
    t.f('n', (88, 130, 1), (110, 130), (128, 139, 1), (110, 136), (88, 137, 1)); t.f('n', (186, 130, 1), (164, 130), (146, 139, 1), (164, 136), (186, 137, 1))
    t.f('V', (62, 176), (92, 164), (136, 178), (182, 164), (210, 178), (216, 222), (190, 248), (136, 258), (84, 248), (56, 222)); t.f('v', (62, 176), (92, 166), (106, 200), (98, 236), (118, 256), (84, 248), (56, 222)); t.f('L', (182, 166), (210, 178), (216, 222), (198, 238), (204, 200))     # cachecol
    t.f('v', (112, 188, 1), (150, 204), (194, 194, 1), (150, 211)); t.f('v', (120, 220, 1), (156, 234), (198, 220, 1), (156, 240)); t.f('L', (130, 178, 1), (160, 180), (180, 170, 1), (160, 186))
    t.f('n', (22, 124, 1), (136, 142), (250, 124, 1), (236, 136), (136, 152), (36, 136))                                                               # sombra da aba
    t.f('c', (6, 122, 1), (64, 74), (112, 28), (136, 8), (160, 28), (208, 74), (264, 122, 1), (204, 138), (136, 143), (66, 138)); t.f('s', (6, 122, 1), (64, 74), (112, 28), (134, 9, 1), (112, 70), (92, 141, 1), (66, 138)); t.f('w', (140, 14, 1), (160, 30), (186, 60), (212, 134, 1), (188, 138, 1), (166, 78))
    for x0, x1 in ((112, 126), (138, 142), (160, 172)): t.f('g', (136, 14, 1), (x0 + 1, 142, 1), (x0 - 1, 142, 1))
    t.f('r', (120, 26, 1), (136, 8), (153, 26, 1), (136, 31)); t.f('r', (232, 126, 1), (238, 126, 1), (240, 160, 1), (246, 196, 1), (236, 190, 1), (228, 196, 1), (232, 160, 1)); t.f('Y', (228, 154, 1), (243, 154, 1), (243, 162, 1), (228, 162, 1))
    t.fim('andarilho')


def retrato_rin():
    t = T()
    t.f('B', (176, 220, 1), (232, 206), (268, 226, 1), (238, 230), (262, 262, 1), (222, 246), (180, 244, 1)); t.f('b', (180, 232, 1), (222, 238), (262, 262, 1), (222, 248), (180, 246, 1))
    t.f('b', (50, 76, 1), (48, 8, 1), (98, 48, 1)); t.f('i', (62, 60, 1), (58, 28, 1), (86, 52, 1)); t.f('B', (222, 76, 1), (226, 8, 1), (174, 48, 1)); t.f('I', (210, 60, 1), (215, 28, 1), (188, 52, 1))                       # orelhas
    t.f('N', (24, 313, 1), (36, 262), (84, 236), (188, 236), (236, 262), (248, 313, 1)); t.f('n', (24, 313, 1), (36, 262), (84, 236), (104, 236, 1), (92, 280), (98, 313, 1)); t.f('i', (96, 254, 1), (136, 300, 1), (178, 254, 1), (188, 260, 1), (142, 313, 1), (130, 313, 1), (86, 260, 1))
    t.f('B', (42, 128), (54, 66), (100, 36), (136, 30), (172, 36), (218, 66), (230, 128), (222, 196), (190, 238), (136, 250), (82, 238), (50, 196)); t.f('b', (42, 128), (54, 66), (100, 36), (122, 32, 1), (84, 80), (74, 150), (92, 214), (118, 248, 1), (82, 238), (50, 196))      # capuz
    t.f('i', (172, 38), (218, 66), (230, 128), (222, 180, 1), (214, 124), (198, 78))
    t.f('n', (76, 128), (88, 92), (136, 80), (184, 92), (196, 128), (190, 180), (136, 212), (82, 180)); t.f('s', (84, 128), (96, 100), (176, 100), (188, 128), (182, 172), (90, 172)); t.f('c', (140, 102, 1), (178, 102), (188, 128), (182, 170, 1), (142, 172, 1), (128, 140))
    olho(t, 108, 146, 1.1, 'B', -1, 7); olho(t, 165, 146, 1.1, 'B', 1, 7)
    t.f('N', (78, 104, 1), (100, 84), (136, 78), (176, 84), (194, 106, 1), (190, 132, 1), (176, 112, 1), (166, 128, 1), (152, 106, 1), (136, 134, 1), (126, 106, 1), (108, 128, 1), (102, 110, 1), (84, 134, 1)); t.f('M', (150, 82), (180, 90), (190, 118, 1), (172, 100), (150, 94))
    t.f('N', (76, 168, 1), (110, 166), (136, 158, 1), (164, 166), (196, 168, 1), (190, 200), (166, 228), (136, 238), (106, 228), (82, 200)); t.f('n', (76, 168, 1), (108, 167, 1), (118, 200), (126, 236, 1), (106, 228), (82, 200)); t.f('M', (164, 168, 1), (196, 170, 1), (190, 200), (178, 214, 1), (180, 188))           # mascara
    t.f('n', (132, 164, 1), (140, 164, 1), (138, 184, 1)); t.f('i', (66, 82, 1), (96, 62), (136, 54), (176, 62), (206, 82, 1), (204, 94, 1), (174, 74), (136, 67), (98, 74), (68, 94, 1))
    t.f('I', (136, 42, 1), (149, 61, 1), (136, 82, 1), (123, 61, 1)); t.f('B', (136, 52, 1), (142, 61, 1), (136, 72, 1), (130, 61, 1))
    t.f('i', (62, 226), (100, 240), (136, 244), (174, 240), (212, 226), (214, 250), (176, 268), (136, 274), (96, 268), (58, 250)); t.f('B', (62, 226), (92, 238), (90, 254), (110, 272), (96, 268), (58, 250)); t.f('I', (150, 246, 1), (186, 240), (208, 232, 1), (186, 252))
    t.fim('ninja-gelo')


if __name__ == '__main__':
    for nome, f in (('ronin', kenji), ('andarilho', tomo), ('ninja-gelo', rin)):
        s = Image.new('RGBA', (32 * 6, 32 * 3))
        for k in range(4): q = Q(); f(q, (0, 0, 1, 1)[k], k * 1.5, None, 0, False); s.paste(q.i, (k * 32, 0))
        for k in range(6): q = Q(); f(q, (0, -1, -1, 0, -1, -1)[k], k, k, 2, False); s.paste(q.i, (k * 32, 32))
        q = Q(); f(q, 1, 2, None, -1, True); s.paste(q.i, (0, 64)); s.save(P / nome / 'hero.png')
    retrato_kenji(); retrato_tomo(); retrato_rin()
