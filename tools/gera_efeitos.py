#!/usr/bin/env python3
"""Desenha os efeitos (fx.png) e retratos (portrait.png) dos pacotes. Precisa do Pillow.
Quadros de 32x32. Linhas: 0 balas, 1 disparo, 2 aura, 3 rastro, 4 icones das evolucoes. Desenhos originais, uso livre (CC0)."""
import math, pathlib, random
from PIL import Image, ImageDraw
N = 32
P = pathlib.Path(__file__).resolve().parent.parent / 'packs'


def hexa(c, a=255): return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (int(a),)


class Q:                                       # um quadro
    def __init__(s): s.i = Image.new('RGBA', (N, N)); s.p = s.i.load()
    def px(s, x, y, c):
        x, y = round(x), round(y)
        if 0 <= x < N and 0 <= y < N and c[3] >= s.p[x, y][3] * .6: s.p[x, y] = c
    def arc(s, cx, cy, r, a0, a1, w, cores, a=255):   # lua: grossa no meio, fina nas pontas
        for k in range(int(r * 14)):
            t = k / (r * 14 - 1); g = a0 + (a1 - a0) * t; e = w * math.sin(math.pi * t)
            for j in range(int(e * 2) + 1):
                d = r - j / 2
                s.px(cx + math.cos(g) * d, cy + math.sin(g) * d, hexa(cores[min(len(cores) - 1, int(j / 2 / max(w, 1) * len(cores)))], a))
    def disc(s, cx, cy, r, cores, a=255):
        for y in range(N):
            for x in range(N):
                d = math.hypot(x - cx, y - cy)
                if d <= r: s.px(x, y, hexa(cores[min(len(cores) - 1, int((1 - d / max(r, .1)) * len(cores)))], a))
    def line(s, x0, y0, x1, y1, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for k in range(n + 1): s.px(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n, c)
    def poly(s, pts, fill, borda): ImageDraw.Draw(s.i).polygon([tuple(map(round, p)) for p in pts], fill, borda)


def giro(pts, a, cx=15.5, cy=15.5):
    c, s = math.cos(a), math.sin(a)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]


def floco(q, cx, cy, r, a, c, c2):
    for k in range(6):
        g = a + k * math.pi / 3
        q.line(cx, cy, cx + math.cos(g) * r, cy + math.sin(g) * r, c)
        if r > 3:
            for d in (-.6, .6):
                m = r * .6
                q.line(cx + math.cos(g) * m, cy + math.sin(g) * m, cx + math.cos(g) * m + math.cos(g + d) * r * .35, cy + math.sin(g) * m + math.sin(g + d) * r * .35, c2)


def moldura(fundo, borda):
    q = Q(); d = ImageDraw.Draw(q.i); d.rounded_rectangle((1, 1, 30, 30), 5, hexa(fundo), hexa(borda)); return q


def petala(q, x, y, a, t, c):
    p = giro([(-t, 0), (0, -t * .55), (t, 0), (0, t * .55)], a, x, y); q.poly(p, hexa(c[1]), hexa(c[0])); q.px(x, y, hexa(c[2])); q.px(x + math.cos(a), y + math.sin(a), hexa(c[2]))


def machado(q, cx, cy, e):
    m = Image.open(P / 'ninja-gelo' / 'gun.png').convert('RGBA'); m = m.resize((m.width * e, m.height * e), 0)
    q.i.alpha_composite(m, (round(cx - m.width / 2), round(cy - m.height / 2)))


def ronin():
    v = ['2E6F95', '61B8DB', 'BFEFFF', 'FFFFFF']; pet = ['C93C5B', 'F47C93', 'FFC2CC']
    b1, b2 = Q(), Q()
    b1.arc(12, 15.5, 14, -1.25, 1.25, 5, v)
    b2.arc(12, 15.5, 14, -1.25, 1.25, 5, ['8E2741'] + pet)
    b3, b4 = Q(), Q()
    b3.arc(6, 15.5, 15.5, -1.35, 1.35, 9, v); b3.arc(1, 15.5, 14, -.9, .9, 3, ['8E2741'] + pet)
    petala(b4, 15.5, 15.5, 0, 6, pet)
    i1, i2, i3 = moldura('3A1626', 'F47C93'), moldura('0E1B2C', '61B8DB'), moldura('1B2A3A', 'BFEFFF')
    for k in range(5): petala(i1, *giro([(8, 0)], k * 1.257)[0], k * 1.257, 4.5, pet)
    i2.arc(6, 15.5, 17, -.85, .85, 8, v)
    for k in range(3): i3.arc(15.5, 15.5, 11, k * 2.09, k * 2.09 + 1.7, 4, v)
    tiro = []
    for k in range(6):
        q = Q(); a = 255 - k * 38
        q.arc(8, 15.5, 11 + k * 1.6, -1.5 + k * .1, -1.1 + min(k + 1, 4) * .62, 5 - k * .7, v, a)
        for j in range(4): q.px(14 + k * 2.4 + j, 9 + j * 4.3, hexa(v[2], a))
        tiro.append(q)
    aura = []
    for k in range(8):
        q = Q()
        for j in range(5):
            g = k / 8 * 2 * math.pi / 5 + j * 2 * math.pi / 5
            x, y = 15.5 + math.cos(g) * 13, 17 + math.sin(g) * 8 + math.sin(g * 5) * 1.5
            q.px(x, y, hexa(pet[1])); q.px(x + 1, y, hexa(pet[2])); q.px(x, y + 1, hexa(pet[0])); q.px(x + 1, y - 1, hexa(pet[1]))
        aura.append(q)
    ras = []
    for k in range(6):
        q = Q(); a = 200 - k * 32
        for j in range(3): q.line(4 + k * 2 + j * 3, 19 + j * 3, 18 + j * 2 - k, 19 + j * 3, hexa(v[1 + j % 2], a))
        ras.append(q)
    return [[b1, b2, b3, b4], tiro, aura, ras, [i1, i2, i3]], ('24324A', '61B8DB')


def andarilho():
    f = ['8C2F1B', 'E0662B', 'FFB545', 'FFF3B0']; m = ['3D2A6B', '7E57C9', 'C6A4FF', 'F3E8FF']
    b1, b2 = Q(), Q()
    def selo(q, r, x=15.5, y=15.5):
        for t in range(120):
            g = t / 120 * 2 * math.pi
            q.px(x + math.cos(g) * r, y + math.sin(g) * r, hexa(m[2])); q.px(x + math.cos(g) * (r - 3), y + math.sin(g) * (r - 3), hexa(m[1]))
        for z in (0, math.pi / 4):
            e = giro([(r - 3, 0), (0, r - 3), (3 - r, 0), (0, 3 - r), (r - 3, 0)], z, x, y)
            for i in range(4): q.line(*e[i], *e[i + 1], hexa(f[2]))
        q.disc(x, y, 2.5, m[2:])
    selo(b1, 14)
    b3 = Q()
    for j in range(7): b3.disc(3 + j * 1.9, 15.5 + math.sin(j * 1.9) * 2.6, 1.6 + j * .6, f[:2])
    b3.disc(20, 15.5, 8.5, f)
    i1, i2, i3 = moldura('2B2140', 'C6A4FF'), moldura('2A1420', 'FFB545'), moldura('17101F', '7E57C9')
    for k in range(6):
        x, y = giro([(9, 0)], k * 1.047)[0]; i1.poly([(x - 2, y - 3), (x + 2, y - 3), (x + 2, y + 2), (x - 2, y + 2)], hexa('F6E7C1'), hexa('A8804A'))
    i1.disc(15.5, 15.5, 3, m)
    for x, y in ((21, 9), (12, 14), (20, 21)): i2.line(x + 5, y - 6, x, y, hexa(f[1])); i2.line(x + 6, y - 6, x + 1, y, hexa(f[2])); i2.disc(x, y, 3.4, f)
    selo(i3, 12)
    b2.disc(15.5, 15.5, 8, m)
    for k in range(4): b2.line(15.5, 15.5, *giro([(12, 0)], k * math.pi / 2 + .4)[0], hexa(m[2]))
    tiro = []
    for k in range(6):
        q = Q(); r = 5 + k * 1.9; a = 255 - k * 34
        for t in range(80):
            g = t / 80 * 2 * math.pi
            q.px(15.5 + math.cos(g) * r, 15.5 + math.sin(g) * r, hexa(m[2], a))
            if k > 1: q.px(15.5 + math.cos(g) * (r - 3), 15.5 + math.sin(g) * (r - 3), hexa(m[1], a))
        e = giro([(r * math.cos(i * 4 * math.pi / 5), r * math.sin(i * 4 * math.pi / 5)) for i in range(6)], k * .3)
        for i in range(5): q.line(*e[i], *e[i + 1], hexa(f[2], a))
        tiro.append(q)
    aura = []
    for k in range(8):
        q = Q()
        for j in range(3):                     # paginas que orbitam
            g = k / 8 * 2 * math.pi / 3 + j * 2 * math.pi / 3
            x, y = 15.5 + math.cos(g) * 13, 14 + math.sin(g) * 6
            q.poly([(x - 2, y - 2), (x + 1, y - 3), (x + 2, y + 2), (x - 1, y + 3)], hexa('F6E7C1'), hexa('A8804A'))
        for j in range(4):
            y = 28 - ((k + j * 2) % 8) * 2.6
            q.px(6 + j * 6.5 + math.sin(k + j), y, hexa(m[2], 230)); q.px(6 + j * 6.5 + math.sin(k + j), y + 1, hexa(m[1], 160))
        aura.append(q)
    ras = []
    for k in range(6):
        q = Q(); r = random.Random(4)
        for j in range(8): q.disc(8 + r.random() * 16, 24 - r.random() * 6 - k * (1 + r.random()), max(.6, 1.8 - k * .25), [f[1], f[2]], 230 - k * 36)
        ras.append(q)
    return [[b1, b2, b3], tiro, aura, ras, [i1, i2, i3]], ('3B2A2A', 'E0A24B')


def gelo():
    c = ['1F4E8C', '4FA3E3', 'A9E4FF', 'FFFFFF']
    b1, b2 = Q(), Q()
    b1.arc(15.5, 15.5, 15, -.9, 1.1, 3, c, 190); b1.arc(15.5, 15.5, 15, 2.2, 4.2, 3, c, 190)
    machado(b1, 16, 16, 2)
    b2.poly([(5, 16), (13, 12), (27, 16), (13, 20)], hexa(c[1]), hexa(c[0])); b2.line(10, 15, 20, 15, hexa(c[3])); b2.line(12, 14, 17, 14, hexa(c[2]))
    i1, i2, i3 = moldura('10233C', 'A9E4FF'), moldura('0C1A2E', '4FA3E3'), moldura('1A2C46', 'FFFFFF')
    for k in range(3): i1.arc(15.5, 15.5, 12, k * 2.09, k * 2.09 + 1.2, 2, c)
    machado(i1, 16, 16, 1)
    floco(i2, 15.5, 15.5, 11, .26, hexa(c[2]), hexa(c[1])); i2.disc(15.5, 15.5, 2.5, c[2:])
    machado(i3, 11, 11, 1); machado(i3, 21, 21, 1); i3.line(5, 26, 26, 5, hexa(c[2]))
    tiro = []
    for k in range(6):
        q = Q(); a = 255 - k * 36
        for j in range(7):
            g = -.9 + j * .3; r0, r1 = 3 + k * 2.6, 9 + k * 3 + (j % 2) * 3
            q.line(6 + math.cos(g) * r0, 15.5 + math.sin(g) * r0, 6 + math.cos(g) * r1, 15.5 + math.sin(g) * r1, hexa(c[1 + j % 3], a))
        if k < 3: q.disc(7, 15.5, 5 - k * 1.4, c, a)
        tiro.append(q)
    aura = []
    for k in range(8):
        q = Q()
        for j in range(4):
            y = 4 + ((k + j * 2) % 8) * 3.2; x = 5 + j * 7 + math.sin((k + j * 3) * .8) * 1.6
            floco(q, x, y, 2 if j % 2 else 3, k * .13, hexa(c[2], 235), hexa(c[1], 200))
        aura.append(q)
    ras = []
    for k in range(6):
        q = Q(); a = 235 - k * 38
        for x, h in ((9, 5), (13, 8), (18, 6), (22, 4)):
            h = max(1, h - max(0, k - 2) * 1.6)
            q.poly([(x - 2, 26), (x, 26 - h), (x + 2, 26)], hexa(c[1], a), hexa(c[2], a))
        ras.append(q)
    return [[b1, b2], tiro, aura, ras, [i1, i2, i3]], ('16304F', '7FD0FF')


for nome, fn in (('ronin', ronin), ('andarilho', andarilho), ('ninja-gelo', gelo)):
    linhas, (fundo, luz) = fn()
    s = Image.new('RGBA', (N * 8, N * 5))
    for y, l in enumerate(linhas):
        for x, q in enumerate(l): s.paste(q.i, (x * N, y * N))
    s.save(P / nome / 'fx.png', optimize=True)
    # retrato da tela de selecao: o heroi de frente, ampliado, com a aura atras
    t = Image.new('RGBA', (90, 104), hexa(fundo)); d = ImageDraw.Draw(t)
    for r in range(52, 8, -4):
        m = 1 - r / 56; a, b = hexa(fundo), hexa(luz)
        d.ellipse((45 - r, 50 - r, 45 + r, 50 + r), tuple(int(a[i] + (b[i] - a[i]) * m * .75) for i in range(3)) + (255,))
    au = linhas[2][2].i.resize((96, 96), 0); t.alpha_composite(au.crop((3, 0, 93, 96)), (0, 6))
    h = Image.open(P / nome / 'hero.png').convert('RGBA').crop((0, 0, 16, 16)).resize((80, 80), 0)
    t.alpha_composite(h, (5, 16)); d.rectangle((0, 0, 89, 103), outline=hexa(luz), width=2)
    t.resize((270, 312), 0).save(P / nome / 'portrait.png', optimize=True)
