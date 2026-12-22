#!/usr/bin/env python3
"""Desenha os efeitos (fx.png) dos herois novos, quadro a quadro, em pixel art de poucas cores.
Cada linha da folha e uma animacao; cada quadro tem 96x96 (3 x 3 metros no jogo).
Uso: python3 tools/gera_efeitos.py   (precisa de Pillow e numpy)"""
import math, pathlib
import numpy as np
from PIL import Image

P = pathlib.Path(__file__).parent.parent / 'packs'
N, C, TAU = 96, 47.5, 2 * math.pi
Y, X = np.mgrid[0:N, 0:N].astype(float)
X -= C; Y = C - Y                                     # y para cima, igual ao jogo
RR, TH = np.hypot(X, Y), np.arctan2(Y, X)
B = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
BAY = np.tile(B, (N // 4, N // 4))

ACO = ['1B3A6B', '3F8FD0', '9BE3FF', 'FFFFFF']
SANGUE = ['5E1230', 'D9304F', 'FF8FA0', 'FFF3EA']
ROXO = ['3A1D6E', '7B45D6', 'C79BFF', 'FFF6E0']
FOGO = ['6B1E12', 'E0551F', 'FFB63D', 'FFF6D0']
GELO = ['173F7A', '3F9BE8', 'A8ECFF', 'FFFFFF']


def rgb(h): return [int(h[i:i + 2], 16) for i in (0, 2, 4)] + [255]
def novo(): return np.zeros((N, N, 4), np.uint8)
def mod(a): return (a + math.pi) % TAU - math.pi


def tinta(q, v, cor, corte=0.0, granula=0.0):
    """v: 0 = fora, 1 = miolo. Vira 4 tons chapados; granula espalha a borda em pontinhos."""
    v = v - granula * BAY
    for i, c in enumerate(cor): q[v > corte + (1 - corte) * (0, .22, .5, .78)[i]] = rgb(c)
    return q


def ponto(q, x, y, r, c):
    q[(X - x) ** 2 + (Y - y) ** 2 <= r * r + .3] = rgb(c)


def risco(q, x0, y0, x1, y1, w, cor):
    """gota comprida: grossa no meio, fina nas pontas"""
    dx, dy = x1 - x0, y1 - y0; l = math.hypot(dx, dy) or 1
    t = ((X - x0) * dx + (Y - y0) * dy) / l / l; d = np.abs((X - x0) * dy - (Y - y0) * dx) / l
    g = np.where((t > 0) & (t < 1), np.sin(np.clip(t, 0, 1) * math.pi) ** .7 * w, 0)
    return tinta(q, np.where(g > 0, 1 - d / np.maximum(g, .01), 0), cor)


def corte(q, r, ini, fim, grossura, cor, sentido=1, some=0.0):
    """rastro de lamina: vai de ini a fim (radianos); a ponta (fim) e grossa e clara, a cauda afina e se desfaz"""
    vao = max(.01, abs(fim - ini)); t = ((TH - ini) * sentido) % TAU / vao          # 0 cauda, 1 ponta
    ok = t <= 1
    g = grossura * np.clip(t, 0, 1) ** .8 * np.clip((1.02 - t) * 9, 0, 1) ** .5
    d = (r - RR) / np.maximum(g, .01)                                       # 0 = fio de fora, 1 = lado de dentro
    v = np.where(ok & (d >= -.02) & (d <= 1), (1 - d) * (.55 + .6 * t), 0)
    v = np.where(BAY < some + np.clip(.35 - t, 0, 1) * 1.6, 0, v)
    return tinta(q, v, cor)


def faiscas(q, n, r, tam, cor, seed, gira=0.0):
    rnd = np.random.default_rng(seed)
    for i in range(n):
        a = rnd.uniform(0, TAU) + gira; d = r * rnd.uniform(.65, 1.1)
        ponto(q, d * math.cos(a), d * math.sin(a), max(0, tam * rnd.uniform(.5, 1)), cor[rnd.integers(1, 4)])


def anel(q, r, w, cor, falha=0.0):
    v = np.clip(1 - np.abs(RR - r) / w, 0, 1); return tinta(q, np.where(BAY < falha, 0, v), cor)


def estouro(n, raio, cor, seed, raios=7):
    """impacto: clarao, riscos abrindo e anel que se desfaz"""
    out = []
    for k in range(n):
        q, t = novo(), (k + 1) / n; e = 1 - (1 - t) ** 2.4
        if t > .3 and raio > 25: anel(q, raio * e, max(1, 5 * (1 - t)), cor[:3], max(0, t * 1.5 - .7))
        rnd = np.random.default_rng(seed)
        for i in range(raios):
            a = i * TAU / raios + rnd.uniform(-.25, .25); L = raio * rnd.uniform(.8, 1.35) * (1 if raio > 25 else 1.25)
            a0, a1 = L * max(0, e * 1.15 - .45), L * e
            risco(q, a0 * math.cos(a), a0 * math.sin(a), a1 * math.cos(a), a1 * math.sin(a), (3.4 if raio > 25 else 5) * (1 - t) + .8, cor)
        if t < .5: tinta(q, np.clip(1.25 - RR / (raio * .62 * (1 - t * .8)), 0, 1), cor, .1)
        if t > .35: faiscas(q, raios, raio * e * 1.1, 1.8 * (1 - t) + .4, cor, seed + 1)
        out.append(q)
    return out


def brilho(raio, cor, pontas=4):
    """impacto pequeno: estrela de riscos finos que abre rapido, sem bola no meio"""
    out = []
    for k, (a, b, w) in enumerate(((0, .75, 3.4), (.1, 1.1, 2.6), (.45, 1.25, 1.8), (.8, 1.35, 1.1), (1.1, 1.4, .8))):
        q = novo()
        for i in range(pontas * 2):
            z = i * math.pi / pontas; L = raio * (1 if i % 2 == 0 else .5)
            risco(q, a * L * math.cos(z), a * L * math.sin(z), b * L * math.cos(z), b * L * math.sin(z), w if i % 2 == 0 else w * .7, cor)
        if k == 0: ponto(q, 0, 0, 2.4, cor[3])
        out.append(q)
    return out


def flutua(n, cor, seed, forma, qtd=5):
    """particulas subindo devagar em volta do heroi (ciclo fechado)"""
    rnd = np.random.default_rng(seed); ps = [(rnd.uniform(-15, 15), rnd.uniform(0, 1), rnd.uniform(0, TAU)) for _ in range(qtd)]
    out = []
    for k in range(n):
        q = novo()
        for x, f, a in ps:
            t = (f + k / n) % 1
            forma(q, x + 3 * math.sin(t * TAU + a), -15 + 32 * t, math.sin(t * math.pi), a + t * 5, cor)
        out.append(q)
    return out


def poeira(cor, seed):
    out = []
    for k in range(5):
        q, t = novo(), k / 5; rnd = np.random.default_rng(seed)
        for i in range(5):
            x = rnd.uniform(-6, 6) * (1 + t); ponto(q, x, -15 + rnd.uniform(0, 5) * t * 2, 2.6 * (1 - t), cor[rnd.integers(0, 3)])
        out.append(q)
    return out


def desfaz(quadro, n):
    """fantasma: o mesmo desenho escurecendo e virando pontinhos"""
    out = []
    for k in range(n):
        q = quadro.copy(); q[BAY < (k + 1) / (n + .6)] = 0
        q[..., :3] = (q[..., :3] * np.array([.62, .7, .85]) * (1 - .22 * k)).astype(np.uint8); out.append(q)
    return out


def petala(q, x, y, a, t, cor):
    u, v = (X - x) * math.cos(a) + (Y - y) * math.sin(a), (Y - y) * math.cos(a) - (X - x) * math.sin(a)
    w = t * .52 * np.clip(1 - (u / t) ** 2, 0, 1) ** .6 * (1 + .35 * u / t)
    tinta(q, np.where((np.abs(u) < t) & (w > .3), 1 - np.abs(v - .3) / np.maximum(w, .3), 0), cor)


def espelha(fs): return [f[::-1].copy() for f in fs]


def moldura(fundo, borda, desenho):
    """icone de evolucao: ocupa o quadro todo"""
    q = novo(); d = np.maximum(np.abs(X), np.abs(Y)); c = np.abs(X) + np.abs(Y) < 88
    q[(d < 47) & c] = rgb(borda); q[(d < 43) & (np.abs(X) + np.abs(Y) < 82)] = rgb(fundo)
    m = desenho[..., 3] > 0; m &= d < 42; q[m] = desenho[m]; return q


# ------------------------------------------------------------------ Kenji
def golpe(cor, luz):
    out = []
    for k, (a, b, g, s) in enumerate(((-2.0, -.5, 15, 0), (-2.0, .9, 21, 0), (-1.5, 1.75, 21, 0), (-.7, 1.95, 15, .22), (.3, 2.0, 9, .5), (1.1, 2.05, 5, .7))):
        q = novo(); corte(q, 45, a, b, g, cor, 1, s)
        if k in (1, 2, 3): corte(q, 30, a + .35, b - .25, 5, luz, 1, .25 * k - .1)
        if k > 1: faiscas(q, 5, 42, 2.4 - k * .3, cor, 11 + k)
        out.append(q)
    return out


def onda(vento=True):
    out = []
    for k in range(4):
        q = novo()
        for j in (1, 2, 3) if vento else ():                                                 # riscos de vento atras
            y = (-30, -16, 1, 15, 29)[j]; s = 9 * ((k * .25 + j * .37) % 1); L = 30 - abs(y) * .5
            risco(q, -18 - s - L * .5 - abs(y) * .3, y, -2 - s - abs(y) * .2, y, 1.3, ACO[:2])
        def lua(cx, r1, r2, off, cor, f=1.0):
            d1, d2 = np.hypot(X - cx, Y), np.hypot(X - cx + off, Y); v = np.where((d1 < r1) & (d2 > r2), np.minimum((r1 - d1) * 0 + (d2 - r2) / (r1 - r2 + off) * f, 1), 0); tinta(q, v, cor)
        lua(-9, 41 + k % 2, 40, 13, ACO); lua(-17, 32, 31, 7, SANGUE, 1.1)
        out.append(q)
    return out


def ronin():
    a, b = golpe(ACO, SANGUE), espelha(golpe(SANGUE, ACO)); w = onda(); pt = []
    for k in range(6):
        q = novo(); petala(q, 0, 0, k * TAU / 6, 7.5 * (.72 + .28 * abs(math.cos(k * math.pi / 3))), SANGUE); pt.append(q)
    giro = []
    for k in range(6):
        q = novo(); h = k * TAU / 6
        for j in range(2): corte(q, 45, h + j * math.pi - 2.5, h + j * math.pi, 17, (ACO, SANGUE)[j])
        corte(q, 27, h - 1.2, h + .9, 5, ACO[:3]); faiscas(q, 4, 44, 1.6, ACO, 5 + k); giro.append(q)
    i1 = novo()
    for k in range(5): z = k * TAU / 5 + .3; petala(i1, 22 * math.cos(z), 22 * math.sin(z), z, 15, SANGUE)
    return [a, b, w, desfaz(onda(False)[0], 4), pt, giro, brilho(17, ACO), flutua(8, SANGUE, 3, lambda q, x, y, s, r, c: s > .3 and petala(q, x, y, r, 3.4 * s, c), 4),
            poeira(['2C3350', '5B6B8F', 'A9BBD6'], 2), [moldura('2A0E1C', 'FF8FA0', i1), moldura('0B1730', '9BE3FF', w[0]), moldura('101B33', 'FFFFFF', giro[1])]]


# ------------------------------------------------------------------ Tomo
def selo(r, abre=1.0, pulso=0.0, giro=0.0):
    q = novo(); volta = (TH - math.pi / 2) % TAU / TAU <= abre
    tinta(q, np.where(RR < r, .3 * (BAY < .3 + .25 * pulso) * (abre > .5), 0), ROXO[:1])
    for rr, w, c in ((r, 1.7, ROXO[1:3]), (r - 4, .8, ROXO[1:2]), (r * .42, 1.1, ['E0A03A', 'FFD98A'])):
        m = (np.abs(RR - rr) < w) & volta; q[m] = rgb(c[-1]); q[m & (np.abs(RR - rr) > w * .5)] = rgb(c[0])
    if abre >= .6:
        for z in (0, math.pi):                                             # estrela de seis pontas dourada
            pts = [((r - 4) * math.cos(giro + z + i * TAU / 3), (r - 4) * math.sin(giro + z + i * TAU / 3)) for i in range(4)]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                l = math.hypot(x1 - x0, y1 - y0); t = ((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / l / l
                m = (np.abs((X - x0) * (y1 - y0) - (Y - y0) * (x1 - x0)) / l < .75) & (t > 0) & (t < 1); q[m] = rgb('FFC95C')
        for i in range(6):                                                 # letras magicas no aro
            a = -giro + i * TAU / 6 + .5; x, y = (r + 4) * math.cos(a), (r + 4) * math.sin(a)
            ponto(q, x, y, 1.6, 'C79BFF'); ponto(q, x + 1, y + 1, .5, 'FFF6E0')
    tinta(q, np.clip(1.2 - RR / (4.5 + 2.5 * pulso), 0, 1) * (abre > .3), ROXO)
    return q


def chama(r, cauda, cor, k, n=4):
    q = novo()
    for i in range(16, -1, -1):
        t = i / 16; x = -cauda * t; y = math.sin(t * 7 - k * TAU / n) * 2.6 * t * r / 8
        rr = r * (1 - t) ** .7; q2 = np.clip(1.25 - np.hypot(X - x, Y - y) / max(rr, .6), 0, 1); tinta(q, np.where(q2 > .25, np.clip(q2 * (1 - t * .75), .03, 1), 0), cor)
    for i in range(3): ponto(q, -cauda * (.45 + .5 * ((i * .37 + k / n) % 1)), (-1) ** i * r * .75, r * .12, cor[2])
    return q


def andarilho():
    s = [selo(23, .3), selo(27, .65), selo(24, 1, 1)] + [selo(23, 1, .5 + .5 * math.sin(k * TAU / 5), k * TAU / 30) for k in range(5)]
    orb = [chama(6, 17, FOGO, k) for k in range(4)]; met = [chama(17, 27, FOGO, k) for k in range(4)]; bomba = []
    for k in range(7):
        q, t = novo(), (k + 1) / 7; e = 1 - (1 - t) ** 3; rnd = np.random.default_rng(8)
        for i in range(9):
            a, d = i * TAU / 9 + rnd.uniform(-.3, .3), 27 * e * rnd.uniform(.6, 1); r = 14 * (1 - t) ** .6 * rnd.uniform(.7, 1.1)
            tinta(q, np.clip(1.3 - np.hypot(X - d * math.cos(a), Y - d * math.sin(a)) / max(r, .5), 0, 1) * (1.05 - t * .8), FOGO if k < 5 else ['3B2233', '6B3A3A', 'B0563A'], .12)
        if k < 3: tinta(q, np.clip(1.35 - RR / (22 - 5 * k), 0, 1), FOGO)
        anel(q, 43 * e, max(1, 4.5 * (1 - t)), FOGO[1:], max(0, t * 1.4 - .6)); faiscas(q, 10, 40 * e, 2.4 * (1 - t) + .5, FOGO, 9); bomba.append(q)
    brasa = []
    for k in range(4): q = novo(); ponto(q, 0, 0, 3.4 - k, FOGO[3 - k]); ponto(q, -2, 1, 2 - k * .5, FOGO[max(0, 2 - k)]); brasa.append(q)
    fumo = []
    for k in range(5):
        q = novo(); rnd = np.random.default_rng(3)
        for i in range(5): ponto(q, rnd.uniform(-8, 8) * (1 + k * .15), rnd.uniform(-8, 8) * (1 + k * .15), (8 - 1.5 * k) * rnd.uniform(.6, 1), (FOGO[2], FOGO[1], 'A33A1C', '5B2A2A', '38222E')[k])
        fumo.append(q)
    fim = [selo(23 + 4 * k, 1, 1, .2 * k) for k in range(4)]; fim = [desfaz(f, 5)[k] for k, f in enumerate(fim)]
    def pagina(q, x, y, a):
        u, v = (X - x) * math.cos(a) + (Y - y) * math.sin(a), (Y - y) * math.cos(a) - (X - x) * math.sin(a)
        q[(abs(u) < 6) & (abs(v) < 8)] = rgb('A8743A'); q[(abs(u) < 5) & (abs(v) < 7)] = rgb('FFF0CC'); q[(abs(u) < 3) & (np.abs(v % 4 - 2) < .6) & (abs(v) < 5)] = rgb('C08A4A')
    i1 = novo()
    for k in range(6): z = k * TAU / 6; pagina(i1, 28 * math.cos(z), 28 * math.sin(z), z - math.pi / 2)
    ponto(i1, 0, 0, 9, '7B45D6'); ponto(i1, 0, 0, 6, 'C79BFF'); ponto(i1, 0, 0, 3, 'FFF6E0')
    i2 = novo()
    for x, y, e in ((13, 12, 0), (-15, 1, 1), (12, -20, 2)):
        f = chama(11, 25, FOGO, e); f = np.array(Image.fromarray(f).rotate(-50, 0)); f = np.roll(f, (-y, x), (0, 1)); i2[f[..., 3] > 0] = f[f[..., 3] > 0]
    return [s, orb, met, brasa, fumo, bomba, fim, brilho(14, FOGO, 3), brilho(12, ROXO, 3), flutua(8, ROXO, 5, lambda q, x, y, t, r, c: t > .25 and ponto(q, x, y, 1.7 * t, c[1 + int(t * 2.4)]), 5),
            poeira(['3A3040', '6E5A55', 'B79C78'], 2), [moldura('1E1436', 'C79BFF', i1), moldura('2A0F14', 'FFB63D', i2), moldura('150C26', '7B45D6', selo(34, 1, 1))]]


# ------------------------------------------------------------------ Rin
def machado(q, e=1.0):
    u, v = X / e, Y / e                                                     # cabo deitado, duas laminas de gelo na ponta
    q[(np.abs(v) < 2.6) & (u > -21) & (u < 15)] = rgb('1A1830'); q[(np.abs(v) < 1.6) & (u > -20) & (u < 14)] = rgb('8A5A3C')
    q[(v > .2) & (v < 1.6) & (u > -20) & (u < 14)] = rgb('C98F5A'); q[(np.abs(v) < 2.6) & (np.abs(u + 18) < 2)] = rgb('A8ECFF')
    for s in (1, -1):
        w = v * s; dentro = (w > 1.5) & (np.hypot(u - 8, w - 1) < 17) & (np.hypot(u - 25, w - 9) > 8.5) & (np.hypot(u + 9, w - 9) > 8.5)
        fio = np.hypot(u - 8, w - 1); q[dentro] = rgb(GELO[0])
        g = dentro & (fio < 16); q[g] = rgb('5C7FA6'); q[g & (fio > 10.5)] = rgb('B9D3E8'); q[g & (fio > 14)] = rgb(GELO[3]); q[g & (np.abs(u - 8 - (w - 6) * .4) < 1) & (fio < 11)] = rgb(GELO[1])
    q[np.hypot(u - 8, v) < 3.6] = rgb(GELO[0]); q[np.hypot(u - 8, v) < 2.6] = rgb(GELO[3]); return q


def caco(q, a=0.0, t=10, x=0, y=0):
    u, v = (X - x) * math.cos(a) + (Y - y) * math.sin(a), (Y - y) * math.cos(a) - (X - x) * math.sin(a)
    w = np.where(u > 0, (1 - u / t) * t * .36, (1 + u / (t * .7)) * t * .36)
    m = np.abs(v) < w; q[m] = rgb(GELO[0]); q[np.abs(v) < w - .9] = rgb(GELO[1]); q[(np.abs(v) < w - .9) & (v > -.2)] = rgb(GELO[2]); q[(np.abs(v - .8) < .7) & (np.abs(v) < w - 1)] = rgb(GELO[3]); return q


def rin():
    eixo, vento = [], []
    for k in range(4):
        q = novo()
        for j in range(2): corte(q, 23, .25 + j * math.pi + 1.7, .15 + j * math.pi, 5 - k % 2, GELO[:3], -1)          # o rastro fica atras do giro
        faiscas(q, 2, 25, 1.3, GELO, 20 + k); machado(q, .8); eixo.append(q)
    for k in range(5):
        q = novo()
        for j in range(2): corte(q, 21 - k, -k * .5 + j * math.pi + 1.4, -k * .5 + j * math.pi, 4 - .6 * k, GELO[:2], -1, .17 * k)
        faiscas(q, 3, 14, 1.7 - .3 * k, GELO, 6); vento.append(q)
    cacos = []
    for k in range(3): q = novo(); caco(q, 0, 10); ponto(q, 5 - 5 * k, 1, 1.2, 'FFFFFF'); cacos.append(q)
    quebra = estouro(7, 34, GELO, 15, 10)
    for k, q in enumerate(quebra):
        for i in range(6): a = i * TAU / 6 + .2; d = 34 * (1 - (1 - (k + 1) / 7) ** 2); k < 6 and caco(q, a, 9 - k, d * math.cos(a), d * math.sin(a))
    def floco(q, x, y, t, r, c):
        if t < .3: return
        for i in range(3): risco(q, x - 3.4 * t * math.cos(i * 1.047), y - 3.4 * t * math.sin(i * 1.047), x + 3.4 * t * math.cos(i * 1.047), y + 3.4 * t * math.sin(i * 1.047), .9, c[2:3] * 4)
    i1 = novo()
    for j in range(3): corte(i1, 39, j * TAU / 3, j * TAU / 3 + 1.6, 9, GELO)
    machado(i1); i2 = novo()
    for i in range(6): a = i * TAU / 6 + .5; caco(i2, a, 15, 21 * math.cos(a), 21 * math.sin(a))
    ponto(i2, 0, 0, 7, GELO[1]); ponto(i2, 0, 0, 4, 'FFFFFF')
    m = Image.fromarray(machado(novo())); i3 = novo()
    for g, dx, dy in ((40, -13, -11), (220, 13, 11)): f = np.roll(np.array(m.rotate(g, 0)), (dy, dx), (0, 1)); i3[f[..., 3] > 0] = f[f[..., 3] > 0]
    return [eixo, vento, cacos, quebra, brilho(17, GELO, 3), brilho(12, GELO, 3), flutua(8, GELO, 8, floco, 5), poeira(['2B3F63', '6FA8D8', 'D8F4FF'], 2),
            [moldura('0C1F40', 'A8ECFF', i1), moldura('0A1830', '3F9BE8', i2), moldura('14264A', 'FFFFFF', i3)]]


def recorta(q): im = Image.fromarray(q); return im.crop(im.getbbox())


def katana():
    q = novo()
    for x in range(-14, 17):
        y = round(((x + 14) / 31) ** 2 * 3); L = 3 if x < 14 else 17 - x
        for d in range(L): q[47 - y + d, 47 + x] = rgb((ACO[1], ACO[3], ACO[2])[d] if L == 3 else ACO[3])
    q[44:52, 31:33] = rgb('FFC95C'); q[47:50, 21:31] = rgb('5E1230'); q[48, 22:31:3] = rgb('FF8FA0'); q[47:50, 20] = rgb('FFC95C'); return q


def livro():
    q = novo(); q[38:56, 40:56] = rgb('2A1450'); q[39:55, 41:55] = rgb('7B45D6'); q[39:55, 41:43] = rgb('3A1D6E'); q[40:54, 54:56] = rgb('FFF0CC')
    for y, x in ((40, 44), (40, 52), (53, 44), (53, 52)): q[y, x] = rgb('FFC95C')
    for d in range(4): q[47 - d, 45 + d:52 - d] = rgb('FFC95C'); q[46 + d, 45 + d:52 - d] = rgb('FFC95C')
    q[46:48, 47:50] = rgb('FFF6E0'); return q


for nome, a in (('ronin', katana()), ('andarilho', livro()), ('ninja-gelo', machado(novo())[24:72, :, :])): recorta(a).save(P / nome / 'gun.png')
for nome, f in (('ronin', ronin), ('andarilho', andarilho), ('ninja-gelo', rin)):
    linhas = f(); s = np.zeros((N * len(linhas), N * 8, 4), np.uint8)
    for y, l in enumerate(linhas):
        for x, q in enumerate(l): s[y * N:y * N + N, x * N:x * N + N] = q
    im = Image.fromarray(s); im.save(P / nome / 'fx.png'); print(nome, im.size, (P / nome / 'fx.png').stat().st_size)
