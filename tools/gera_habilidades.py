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


ESC = .68                                             # tamanho da aguia


def pol(q, pts, c): poli(q, [(x * ESC, y * ESC) for x, y in pts], c)


def pena(q, x, y, a, L, w, c1, c2):
    """uma pena: base arredondada, ponta fina, com o eixo mais claro"""
    pol(q, gira([(0, -w * .5), (L * .55, -w * .62), (L * .86, -w * .3), (L, 0), (L * .8, w * .45), (L * .5, w * .55), (0, w * .5)], a, x, y), c1)
    pol(q, gira([(0, -w * .5), (L * .55, -w * .6), (L * .84, -w * .28), (L * .55, -w * .1), (0, 0)], a, x, y), c2)


def aguia():
    """Tomo: aguia arcana vista de cima, voando para a direita; as penas abrem na descida e fecham na subida"""
    out = []
    for k in range(8):
        q = novo(); f = k * TAU / 8; b = math.sin(f); at = math.sin(f - .7)                 # a ponta da asa atrasa em relacao ao ombro
        for i in range(5):                                                                  # rastro magico
            t = (i / 5 + k / 8) % 1; estrela(q, -17 - 20 * t, 8 * math.sin(i * 2.4 + 1) * (1 - t * .4), 3.4 * (1 - t), i + t * 3, OURO if i % 2 else ROXO, 4)
        for i, d in enumerate((-.5, .5, -.25, .25, 0)): pena(q, -12, d * 5, math.pi - d * (.95 + .2 * b), 14 + (i > 1) * 2 + (i == 4) * 2, 5, ROXO[i % 2 if i < 4 else 1], ROXO[1 + (i > 1)])       # cauda em leque
        for s in (1, -1):
            omb = (7, s * 3); cot = (9 - 2 * b, s * (15 + 2.5 * b)); pun = (5 - 5 * at, s * (24 + 5 * at))      # ombro, cotovelo, punho
            for n in range(6):                                                              # remiges: do punho para a ponta
                u = n / 5; x = cot[0] + (pun[0] - cot[0]) * u; y = cot[1] + (pun[1] - cot[1]) * u
                pena(q, x, y, s * (math.pi - 1.62 * u * (.8 + .2 * at) - .12), 15 + 7 * u - 2 * (n == 5), 5.4, ROXO[0], ROXO[1])
            for n in range(5): u = n / 4; pena(q, omb[0] + (cot[0] - omb[0]) * u, omb[1] + (cot[1] - omb[1]) * u, s * (math.pi - .1), 16 - 1.2 * n, 5.4, ROXO[0], ROXO[1])
            for n in range(8):                                                              # cobertura clara por cima
                u = n / 7; x, y = (omb[0] + (cot[0] - omb[0]) * u * 2, omb[1] + (cot[1] - omb[1]) * u * 2) if u < .5 else (cot[0] + (pun[0] - cot[0]) * (u * 2 - 1), cot[1] + (pun[1] - cot[1]) * (u * 2 - 1))
                pena(q, x + .5, y, s * (math.pi - .9 * max(0, u - .35)), 8 - 1.5 * u, 4.6, ROXO[1], ROXO[2])
            for p0, p1 in ((omb, cot), (cot, pun)): risco(q, (p0[0] + 1) * ESC, p0[1] * ESC, (p1[0] + 1.5) * ESC, p1[1] * ESC, 1.5, [ROXO[2], ROXO[2], ROXO[3], ROXO[3]])      # borda de ataque iluminada
        pol(q, [(13, 5), (4, 6.6), (-8, 4.6), (-15, 1.6), (-15, -1.6), (-8, -4.6), (4, -6.6), (13, -5)], ROXO[0]); pol(q, [(12, 3.6), (3, 4.8), (-9, 2.6), (-13, 0), (-9, -2.6), (3, -4.8), (12, -3.6)], ROXO[1])
        for x in (-6, -1, 4): pol(q, [(x + 3, 2.6), (x - 1, 3.2), (x - 2.4, 0), (x - 1, -3.2), (x + 3, -2.6), (x + 1.4, 0)], ROXO[2])
        pol(q, [(21, 0), (18, 4), (13, 5), (8.5, 3.4), (8.5, -3.4), (13, -5), (18, -4)], 'D8C2FF'); pol(q, [(20, 0), (17.4, 2.8), (13, 3.4), (10, 0), (13, -3.4), (17.4, -2.8)], ROXO[3])       # cabeca clara
        pol(q, [(18.4, 2.6), (24, 1.7), (28, 0), (24, -1.7), (18.4, -2.6)], 'E0A03A'); pol(q, [(19, 1.2), (24, .8), (26, 0), (24, -.8), (19, -1.2)], 'FFE07A')
        for s in (1, -1): ponto(q, 16 * ESC, s * 3.2 * ESC, .6, '14081F')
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
        f = np.array(im.crop((cx * 32, cy * 32, cx * 32 + 32, cy * 32 + 32))); return f, f[..., :3].astype(float) @ [.3, .59, .11] / 255, f[..., 3] > 0
    for k in range(8):
        f, lum, cheio = pose(*((0, 0), (1, 0), (2, 0), (3, 0), (0, 2), (0, 2), (0, 0), (1, 0))[k])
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


if __name__ == '__main__':
    for nome, linhas in (('ronin', [espirito()]), ('andarilho', [aguia(), mira()]), ('ninja-gelo', [shuriken(), clone(), golpe_x(), arranque(), espinhos(), [icone_dash()]])):
        s = np.zeros((N * len(linhas), N * 8, 4), np.uint8)
        for y, l in enumerate(linhas):
            for x, q in enumerate(l): s[y * N:y * N + N, x * N:x * N + N] = q
        Image.fromarray(s).save(P / nome / 'hab.png'); print(nome, 'hab.png')
