#!/usr/bin/env python3
"""Desenha as habilidades proprias dos herois novos (hab.png), no estilo do jogo: chapado, pontudo, poucas cores.
Uso: python3 tools/gera_habilidades.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from gera_efeitos import *


def espirito():
    """Kenji: duas laminas de lua presas pelo cabo; o jogo faz girar e perseguir"""
    q = novo()
    for a, c in ((0, ACO), (math.pi, SANGUE)):
        for cor, e in ((c[0], 0), (c[1], .9), (c[2], 1.9), (c[3], 2.8)):
            fio = [(3 + 17 * u, 1.5 + 9 * u ** 1.6 + (5.2 - e) * math.sin(u * math.pi) ** .8 * (1 - u * .25)) for u in np.linspace(0, 1, 14)]; dorso = [(3 + (17 - e) * u, 1.5 + 9 * u ** 1.6 - (1.6 - e * .5) * math.sin(u * math.pi)) for u in np.linspace(1, 0, 14)]
            poli(q, gira(fio + dorso, a), cor)
        poli(q, gira([(-1, -2), (5, 0), (5, 4), (-1, 2.5)], a), '5E1230')
    ponto(q, 0, 0, 4, '1B1430'); ponto(q, 0, 0, 2.8, 'FFC95C'); ponto(q, 0, 0, 1.2, 'FFF6D0'); return [q]


def corvo():
    """Tomo: corvo arcano visto de cima, voando para a direita, batendo asas"""
    out = []
    for k in range(6):
        q = novo(); b = math.sin(k * TAU / 6)                                 # abre e fecha
        for cor, e in ((ROXO[0], 1.0), (ROXO[1], .84), (ROXO[2], .5)):
            for s in (1, -1):
                h = (27 + 5 * b) * e; r = (9 - 7 * b)
                pts = [(9, 0), (11, s * 5), (6 + r * .3, s * h * .62), (-r, s * h), (-5 - r * .4, s * h * .8), (-3 - r * .5, s * h * .72), (-10 - r * .3, s * h * .6), (-5, s * h * .5), (-13, s * h * .36), (-6, s * h * .28), (-14, s * h * .12), (-4, 0)]
                poli(q, pts, cor)
        poli(q, [(-6, 0), (-24, 5 + b), (-20, 0), (-27, -b), (-20, 0), (-24, -5 - b)], ROXO[1])
        poli(q, [(19, 0), (13, 4.5), (4, 5), (-10, 2.5), (-15, 0), (-10, -2.5), (4, -5), (13, -4.5)], ROXO[0]); poli(q, [(16, 0), (12, 3), (4, 3.4), (-8, 1.6), (-8, -1.6), (4, -3.4), (12, -3)], ROXO[1])
        poli(q, [(26, 0), (17, 2.8), (17, -2.8)], 'FFB63D'); ponto(q, 14, 2.2, 1.2, 'FFF6E0'); ponto(q, 14, -2.2, 1.2, 'FFF6E0')
        for i in range(4): t = (i / 4 + k / 6) % 1; ponto(q, -20 - 20 * t, 9 * math.sin(i * 2.6 + 1), 2.2 * (1 - t), ('FFB63D', ROXO[2])[i % 2])
        out.append(q)
    return out


def shuriken():
    """Rin, no lugar da mariposa: estrela ninja de gelo"""
    out = []
    for k in range(4):
        q = novo(); a = k * TAU / 16
        for i in range(2): corte(q, 15, a + i * math.pi - 1.1, a + i * math.pi - .1, 3, GELO[:3], 1)
        for i in range(4):
            z = a + i * TAU / 4
            poli(q, gira([(1, -5), (14, -1.5), (15.5, 0), (4, 4.5), (0, 3)], z), GELO[0]); poli(q, gira([(1, -3.4), (13, -.6), (4, 3), (0, 2)], z), GELO[1]); poli(q, gira([(1, -3.4), (13, -.6), (3, .4)], z), GELO[3])
        ponto(q, 0, 0, 3.2, GELO[0]); ponto(q, 0, 0, 1.6, GELO[2]); out.append(q)
    return out


def clone():
    """Rin: sombra de gelo com o proprio corpo dela (hero.png), sobre cristais"""
    im = Image.open(P / 'ninja-gelo' / 'hero.png').convert('RGBA'); out = []
    def pose(cx, cy):
        f = np.array(im.crop((cx * 16, cy * 16, cx * 16 + 16, cy * 16 + 16)).resize((32, 32), 0)); return f, f[..., :3].astype(float) @ [.3, .59, .11] / 255, f[..., 3] > 0
    for k in range(8):
        f, lum, cheio = pose(0, (0, 0, 2, 2, 5, 5, 4, 4)[k])
        q = novo(); y0, x0 = 48 - 16, 48 - 16; corpo = np.zeros((32, 32, 4), np.uint8)
        cor = f[..., :3].astype(float); gelo = np.array([120, 205, 255]); m = np.clip(cor * [.25, .35, .4] + gelo * (.1 + .95 * lum[..., None]), 0, 255)      # mantem o desenho dela, banhado em gelo
        corpo[..., :3] = (np.round(m / 36) * 36).clip(0, 255); corpo[..., 3] = 255; corpo[~cheio] = 0
        faixa = (np.add.outer(np.arange(32), np.arange(32)) - k * 8) % 64; corpo[cheio & (faixa < 4)] = rgb('FFFFFF')          # brilho passando
        borda = np.zeros((34, 34), bool)
        for dy, dx in ((0, 1), (2, 1), (1, 0), (1, 2)): borda[dy:dy + 32, dx:dx + 32] |= cheio
        q[y0 - 1:y0 + 33, x0 - 1:x0 + 33][borda] = rgb('E4F8FF'); q[y0:y0 + 32, x0:x0 + 32][cheio] = corpo[cheio]
        for i, (x, a, L) in enumerate(((-17, 2.1, 9), (-12, 1.75, 6), (17, 1.05, 9), (12, 1.35, 6))): caco(q, a, L + math.sin(k * TAU / 8 + i), x, -16)
        out.append(q)
    return out


def golpe_x():
    """ataque do clone: dois cortes cruzados que viram cacos"""
    out = []
    for k in range(6):
        q = novo(); t = k / 5
        for i, (a, c) in enumerate(((.75, GELO), (-.75, GELO))):
            if k < i: continue
            u = min(1, (k - i + 1) / 2.2); x, y = 40 * math.cos(a), 40 * math.sin(a); g = 9 * (1 - t) + 1.2
            ini = max(0, (k - 2.5) / 3); risco(q, -x + 2 * x * ini, -y + 2 * y * ini, -x + 2 * x * u, -y + 2 * y * u, g, c)
        if 1 <= k <= 3: ponto(q, 0, 0, 9 - 2.4 * k, GELO[2]); ponto(q, 0, 0, 6 - 2 * k, 'FFFFFF')
        if k >= 2:
            for i in range(6): z = i * TAU / 6 + .5; d = 10 + 9 * (k - 1); caco(q, z, 9 - 1.2 * k, d * math.cos(z), d * math.sin(z))
        out.append(q)
    return out


def arranque():
    """dash: rajada de vento gelado para tras (o desenho aponta para a direita)"""
    out = []
    for k in range(6):
        q = novo(); t = k / 5
        for i, y in enumerate((-13, -7, 0, 6, 12)): L = (34, 26, 40, 28, 32)[i]; risco(q, -6 - L * (.4 + t), y, 14 - L * t * 1.1, y, (3.4 - abs(y) * .1) * (1 - t) + .7, GELO if i % 2 == 0 else GELO[:3])
        for s in (1, -1): poli(q, [(12 - 10 * t, s * 2), (-4 - 22 * t, s * (13 + 8 * t)), (-10 - 24 * t, s * (15 + 9 * t)), (-2 - 18 * t, s * 5)], GELO[min(3, 1 + (k < 3))]) if k < 5 else None
        if k < 2: ponto(q, 0, 0, 9 - 4 * k, 'FFFFFF')
        faiscas(q, 6, 24 + 16 * t, 2.2 * (1 - t) + .4, GELO, 31); out.append(q)
    return out


def espinhos():
    """rastro do dash: cristais que nascem do chao e quebram"""
    out = []
    for k, h in enumerate((.35, .8, 1, 1, 1, 1)):
        q = novo()
        if k < 4:
            for x, a, L in ((-7, 1.95, 12), (6, 1.2, 13), (0, 1.57, 19)): caco(q, a, L * h, x, -12 + L * h * .5)
            risco(q, -14, -13, 14, -13, 2.2, GELO[:3])
        else:
            for i in range(7): z = i * TAU / 7 + .4; d = 8 * (k - 2); caco(q, z, 6 - (k - 4) * 2.4, d * math.cos(z), -6 + d * math.sin(z))
        out.append(q)
    return out


def mira():
    """aviso no chao antes do meteoro: o circulo fecha no alvo"""
    out = []
    for k in range(6):
        q = novo(); r = 40 - 5 * k
        for i in range(4): z = i * TAU / 4 + k * .16; corte(q, r, z, z + 1.05, 3.2, NOITE[1:] + ['FFFFFF'])
        estrela(q, 0, 0, 4 + k * 1.5, math.pi / 2 + k * .2, OURO, 4); out.append(q)
    return out


def icone_dash():
    q = novo(); q[(RR < 47)] = rgb('A8ECFF'); q[(RR < 43)] = rgb('0C1F40')
    m = Image.fromarray(clone()[2][32:64, 32:64]).resize((52, 52), 0); m = np.array(m); q[22:74, 34:86][m[..., 3] > 0] = m[m[..., 3] > 0]
    for y, L in ((-14, 22), (-2, 30), (10, 24), (20, 16)): risco(q, -40 + abs(y) * .4, -y, -40 + L + 6, -y, 3.6, GELO)
    q[(RR >= 47)] = 0; q[(RR < 47) & (RR >= 43)] = rgb('A8ECFF'); return q


for nome, linhas in (('ronin', [espirito()]), ('andarilho', [corvo(), mira()]), ('ninja-gelo', [shuriken(), clone(), golpe_x(), arranque(), espinhos(), [icone_dash()]])):
    s = np.zeros((N * len(linhas), N * 8, 4), np.uint8)
    for y, l in enumerate(linhas):
        for x, q in enumerate(l): s[y * N:y * N + N, x * N:x * N + N] = q
    Image.fromarray(s).save(P / nome / 'hab.png'); print(nome, 'hab.png')
