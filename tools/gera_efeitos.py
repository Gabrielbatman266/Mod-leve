#!/usr/bin/env python3
"""Desenha os efeitos (fx.png) dos herois novos, quadro a quadro, em pixel art de poucas cores.
Cada linha da folha e uma animacao; cada quadro tem 96x96 (3 x 3 metros no jogo).
Uso: python3 tools/gera_efeitos.py   (precisa de Pillow e numpy)"""
import math, pathlib
import numpy as np
from PIL import Image, ImageDraw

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
SAKURA = ['7A1F4E', 'F0609A', 'FFB3D1', 'FFFFFF']
VAZIO = ['1D0C3A', '6A34CC', 'BE94FF', 'FFFFFF']
BREU = ['0A0614', '150A28', '2B1454', '6A34CC']
OURO = ['6B3A0A', 'E09A1F', 'FFE07A', 'FFFFFF']
VERDE = ['14402E', '2FA36B', '9BF0B8', 'FFFBE0']
NOITE = ['14235C', '3F6BE0', '9CC8FF', 'FFF7C2']
MALDITO = ['2A0610', 'B3122F', 'FF5A4E', 'FFE0C0']
AURORA = ['0F4A4A', '22B59A', '9BFFD6', 'FFFFFF']
NEVE = ['5B7AA6', 'A9C6E6', 'E4F4FF', 'FFFFFF']
GEMEO = ['3B1A6B', 'B04AE0', 'FFB0F0', 'FFFFFF']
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
        if t < .62:
            pts = [rnd.uniform(.55, 1.15) if i % 2 == 0 else rnd.uniform(.3, .45) for i in range(raios * 4)]; R0 = raio * (.55 + 1.05 * t)
            for e2, c in ((1, cor[0]), (.82, cor[1]), (.62, cor[2]), (.42, cor[3])):
                f = max(0, e2 - max(0, t - .3) * 1.3)                      # o miolo esvazia primeiro
                if f > .05: poli(q, [(R0 * f * p * math.cos(i * TAU / len(pts) + .2), R0 * f * p * math.sin(i * TAU / len(pts) + .2)) for i, p in enumerate(pts)], c)
            if t > .3: q[RR < R0 * (t - .3) * 1.7] = 0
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
            x = rnd.uniform(-6, 6) * (1 + t); ponto(q, x - 3, -14 + rnd.uniform(0, 5) * t * 2, 1.5 * (1 - t), cor[rnd.integers(0, 3)])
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


GIRO = None                                                                 # (angulo, eixo): poli desenha ja girado
def girado(f, q, a, eixo=0.0):
    """chama f(q) com o papel girado: pixels sempre alinhados, sem entortar"""
    global X, Y, GIRO
    x, y = X, Y; X, Y, GIRO = x * math.cos(a) + y * math.sin(a) + eixo, y * math.cos(a) - x * math.sin(a), (a, eixo)
    try: f(q)
    finally: X, Y, GIRO = x, y, None
    return q


def volta(f, eixo, r, grossura, cores, n=16, laminas=2, frente=math.pi / 2, cauda=2.0, chao=None):
    """uma volta inteira em n quadros (horario): sopro atras de cada lamina, flocos soltos e a arma por cima"""
    out = []; rnd = np.random.default_rng(3); pos = [(rnd.uniform(0, TAU), rnd.uniform(.85, 1.2), rnd.uniform(0, 1)) for _ in range(5)]
    for k in range(n):
        a = -k * TAU / n; q = novo()
        if chao: m = RR < r - 1; q[m] = rgb(chao)[:3] + [26]                  # disco de vento, bem fraco
        for j in range(laminas):
            z = a + frente + j * TAU / laminas; c = cores[j % len(cores)]
            corte(q, r, z + cauda, z + .1, grossura, c[:3], -1); corte(q, r - grossura * .75, z + cauda * .7, z + .25, grossura * .45, [c[1], c[1], c[2], c[2]], -1)
        for z, d, t0 in pos:                                                # flocos escapam na direcao do giro e somem
            t = (k / n + t0) % 1; ponto(q, r * (d + .35 * t) * math.cos(z - t * 1.6), r * (d + .35 * t) * math.sin(z - t * 1.6), 1.7 * (1 - t), cores[0][2 + (t < .5)])
        w = girado(f, novo(), a, eixo); m = w[..., 3] > 0; q[m] = w[m]; out.append(q)
    return out


def po(c):                                                                  # poeira de gelo que fica no caminho
    out = []; rnd = np.random.default_rng(9); g = [(rnd.uniform(-13, 13), rnd.uniform(-13, 13), rnd.uniform(1.8, 3.4)) for _ in range(6)]
    for k in range(6):
        q = novo(); t = k / 6
        for x, y, s in g: s *= 1 - t; y -= 7 * t; poli(q, [(x - s, y), (x, y - s), (x + s, y), (x, y + s)], c[1 + (t < .55)]); s > 1.6 and ponto(q, x, y, .8, c[3])
        out.append(q)
    return out


def giros(f, eixo, r, g, cores, chao, mini, **kw):                           # linhas: 2 do grande, 2 do pequeno, 1 de poeira
    a = volta(lambda q: f(q, .95), eixo * .95, r, g, cores, chao=chao, **kw); b = volta(lambda q: f(q, mini), eixo * mini, r * mini * 1.05, g * mini * 1.05, cores, **kw)
    return [a[:8], a[8:], b[:8], b[8:], po(cores[0])]


def poli(q, pts, c):
    if GIRO: a, e = GIRO; pts = [((x - e) * math.cos(a) - y * math.sin(a), (x - e) * math.sin(a) + y * math.cos(a)) for x, y in pts]
    m = Image.new('L', (N, N)); ImageDraw.Draw(m).polygon([(C + x, C - y) for x, y in pts], fill=1); q[np.array(m) > 0] = rgb(c)


def estrela(q, x, y, r, a, cor, n=5):
    for k, c in ((1, cor[0]), (.78, cor[1]), (.56, cor[2]), (.3, cor[3])):
        poli(q, [(x + r * k * (1 if i % 2 == 0 else .45) * math.cos(a + i * math.pi / n), y + r * k * (1 if i % 2 == 0 else .45) * math.sin(a + i * math.pi / n)) for i in range(2 * n)], c)


def gira(pts, a, x=0, y=0): return [(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u, v in pts]


def lamina(q, x, y, a, t, cor):
    poli(q, gira([(-t, -2.6), (t * .5, -2.6), (t, 0), (t * .5, 2.6), (-t, 2.6)], a, x, y), cor[0]); poli(q, gira([(-t + 1, -1.4), (t * .5, -1.4), (t - 2, 0), (t * .5, 1.4), (-t + 1, 1.4)], a, x, y), cor[2])
    poli(q, gira([(-t + 1, 0), (t - 2, 0), (t * .5, 1.4), (-t + 1, 1.4)], a, x, y), cor[3]); poli(q, gira([(-t - 1, -4), (-t + 1, -4), (-t + 1, 4), (-t - 1, 4)], a, x, y), cor[1])


def flor(q, x, y, a, r, cor):
    for i in range(5): z = a + i * TAU / 5; petala(q, x + r * .55 * math.cos(z), y + r * .55 * math.sin(z), z, r * .55, cor)
    ponto(q, x, y, r * .16, 'FFE07A')


def pagina(q, x, y, a, e=1.0):
    u, v = ((X - x) * math.cos(a) + (Y - y) * math.sin(a)) / e, ((Y - y) * math.cos(a) - (X - x) * math.sin(a)) / e
    q[(abs(u) < 6) & (abs(v) < 8)] = rgb('A8743A'); q[(abs(u) < 5) & (abs(v) < 7)] = rgb('FFF0CC'); q[(abs(u) < 3) & (np.abs(v % 4 - 2) < .6) & (abs(v) < 5)] = rgb('C08A4A')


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


def onda(vento=True, c1=ACO, c2=SANGUE, extra=None):
    out = []
    for k in range(4):
        q = novo()
        for j in (1, 2, 3) if vento else ():                                                 # riscos de vento atras
            y = (-30, -16, 1, 15, 29)[j]; s = 9 * ((k * .25 + j * .37) % 1); L = 30 - abs(y) * .5
            risco(q, -18 - s - L * .5 - abs(y) * .3, y, -2 - s - abs(y) * .2, y, 1.3, c1[:2])
        def lua(cx, r1, r2, off, cor, f=1.0):
            d1, d2 = np.hypot(X - cx, Y), np.hypot(X - cx + off, Y); v = np.where((d1 < r1) & (d2 > r2), np.minimum((r1 - d1) * 0 + (d2 - r2) / (r1 - r2 + off) * f, 1), 0); tinta(q, v, cor)
        lua(-9, 41 + k % 2, 40, 13, c1); lua(-17, 32, 31, 7, c2, 1.1)
        if extra: extra(q, k)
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


def ronin_evo(v):
    c, c2 = ((SAKURA, SAKURA), (VAZIO, BREU), (OURO, ACO))[v]
    a = golpe(c, c2)
    if v == 0:
        for k, q in enumerate(a):
            for i in range(6): z = (-1.9, -1.6, -1.2, -.5, .3, .9)[k] + i * .32; r = 36 + 7 * math.sin(i * 2.4) + k; k and petala(q, r * math.cos(z), r * math.sin(z), z + i + k * .5, 6 - k * .5, SAKURA)
    def enfeite(q, k):
        for i in range(6):
            x, y = -8 - (i * 9 + k * 5) % 34, (-26, 19, -9, 28, 4, -18)[i]
            if v == 0: petala(q, x, y, i + k * .8, 5.5, SAKURA)
            elif v == 1: ponto(q, x, y, 1.4 if (i + k) % 3 else 2.2, VAZIO[2 + (i + k) % 2])
            else: lamina(q, x + 14, y, 0, 8, OURO)
    w = onda(v != 1, c, c2, enfeite); pt = []
    for k in range(6):
        q = novo()
        if v == 0: flor(q, 0, 0, k * TAU / 30, 9, SAKURA)
        elif v == 1: petala(q, 0, 0, k * TAU / 6, 8, VAZIO); petala(q, 0, 0, k * TAU / 6, 4, BREU)
        else: lamina(q, 0, 0, k * TAU / 6, 8, OURO)
        pt.append(q)
    giro = []
    for k in range(6):
        q = novo(); h = k * TAU / 6
        for j in range(2): corte(q, 45, h + j * math.pi - 2.2, h + j * math.pi, 9, c)
        for j in range(6): z = h + j * TAU / 6; lamina(q, 33 * math.cos(z), 33 * math.sin(z), z + math.pi / 2 - .35, 12, OURO if j % 2 else ACO)
        giro.append(q)
    hit = brilho(18, c, (3, 4, 2)[v])
    for k, q in enumerate(hit):
        if v == 0:
            for i in range(5): z = i * TAU / 5 + .4; petala(q, (5 + 5 * k) * math.cos(z), (5 + 5 * k) * math.sin(z), z + k * .4, 5.5 - k * .8, SAKURA)
        elif v == 1: anel(q, 19 - 4 * k, 3 - k * .4, VAZIO)                    # implode em vez de explodir
    aura = flutua(8, c, 3 + v, lambda q, x, y, s, r, cc: s > .3 and (petala(q, x, y, r, 3.6 * s, cc) if v == 0 else ponto(q, x, y, 1.8 * s, cc[1 + int(s * 2.4)]) if v == 1 else estrela(q, x, y, 3.4 * s, r, cc, 4)), 5)
    return [a, espelha(golpe(c2 if v == 2 else c, c)), w, desfaz(onda(False, c, c2)[0], 4), pt, giro, hit, aura, poeira(c[:3], 2)]


# ------------------------------------------------------------------ Tomo
def selo(r, abre=1.0, pulso=0.0, giro=0.0, R=ROXO, G=('E0A03A', 'FFD98A', 'FFC95C'), lados=3, salto=1, miolo=None):
    q = novo(); volta = (TH - math.pi / 2) % TAU / TAU <= abre
    tinta(q, np.where(RR < r, .3 * (BAY < .3 + .25 * pulso) * (abre > .5), 0), R[:1])
    for rr, w, c in ((r, 1.7, R[1:3]), (r - 4, .8, R[1:2]), (r * .42, 1.1, list(G[:2]))):
        m = (np.abs(RR - rr) < w) & volta; q[m] = rgb(c[-1]); q[m & (np.abs(RR - rr) > w * .5)] = rgb(c[0])
    if abre >= .6:
        for z in ((0, math.pi / lados) if salto == 1 else (0,)):                                             # estrela de seis pontas dourada
            pts = [((r - 4) * math.cos(giro + z + i * salto * TAU / lados), (r - 4) * math.sin(giro + z + i * salto * TAU / lados)) for i in range(lados + 1)]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                l = math.hypot(x1 - x0, y1 - y0); t = ((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / l / l
                m = (np.abs((X - x0) * (y1 - y0) - (Y - y0) * (x1 - x0)) / l < .75) & (t > 0) & (t < 1); q[m] = rgb(G[2])
        for i in range(6):                                                 # letras magicas no aro
            a = -giro + i * TAU / 6 + .5; x, y = (r + 4) * math.cos(a), (r + 4) * math.sin(a)
            ponto(q, x, y, 1.6, R[2]); ponto(q, x + 1, y + 1, .5, R[3])
    tinta(q, np.clip(1.2 - RR / (4.5 + 2.5 * pulso), 0, 1) * (abre > .3), R)
    if miolo and abre > .6: miolo(q, pulso)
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
    i1 = novo()
    for k in range(6): z = k * TAU / 6; pagina(i1, 28 * math.cos(z), 28 * math.sin(z), z - math.pi / 2)
    ponto(i1, 0, 0, 9, '7B45D6'); ponto(i1, 0, 0, 6, 'C79BFF'); ponto(i1, 0, 0, 3, 'FFF6E0')
    i2 = novo()
    for x, y, e in ((13, 12, 0), (-15, 1, 1), (12, -20, 2)):
        f = chama(11, 25, FOGO, e); f = np.array(Image.fromarray(f).rotate(-50, 0)); f = np.roll(f, (-y, x), (0, 1)); i2[f[..., 3] > 0] = f[f[..., 3] > 0]
    return [s, orb, met, brasa, fumo, bomba, fim, brilho(14, FOGO, 3), brilho(12, ROXO, 3), flutua(8, ROXO, 5, lambda q, x, y, t, r, c: t > .25 and ponto(q, x, y, 1.7 * t, c[1 + int(t * 2.4)]), 5),
            poeira(['3A3040', '6E5A55', 'B79C78'], 2), [moldura('1E1436', 'C79BFF', i1), moldura('2A0F14', 'FFB63D', i2), moldura('150C26', '7B45D6', selo(34, 1, 1))]]


def andarilho_evo(v):
    c, f = ((VERDE, OURO), (NOITE, OURO), (MALDITO, BREU))[v]
    G = (('C9962E', 'FFE9A8', 'F2C14E'), ('E0A03A', 'FFF7C2', 'FFE07A'), ('7A0E22', 'FF5A4E', 'FF3B3B'))[v]
    def miolo(q, p):
        if v == 0: livro_aberto(q, 0, 0, .55, VERDE)
        elif v == 1: estrela(q, 0, 0, 10 + 2 * p, math.pi / 2, OURO)
        else: olho(q, 0, 0, 9, p)
    k_ = dict(R=c, G=G, lados=(4, 5, 5)[v], salto=(1, 2, 2)[v], miolo=miolo)
    s = [selo(23, .3, **k_), selo(27, .65, **k_), selo(24, 1, 1, **k_)] + [selo(23, 1, .5 + .5 * math.sin(k * TAU / 5), (math.pi / 2 if v == 1 else -math.pi / 2 if v == 2 else 0) + k * TAU / 5 / (8, 5, 5)[v], **k_) for k in range(5)]
    orb = []
    for k in range(4):
        q = novo()
        for i in range(4): ponto(q, -9 - i * 4 - k, 3 * math.sin(i * 2 + k * 1.6), 2 - i * .4, c[2 - i // 2])
        if v == 0: pagina(q, 0, 0, math.pi / 2 + .25 * math.sin(k * TAU / 4), .75)
        elif v == 1: q |= 0; risco(q, -24, 0, 2, 0, 4, NOITE); estrela(q, 2, 0, 8.5, k * TAU / 20, OURO)
        else: q = chama(8, 18, MALDITO, k); ponto(q, 2, 2.4, 1.7, '0A0614'); ponto(q, 2, -2.4, 1.7, '0A0614')
        orb.append(q)
    met = []
    for k in range(4): q = chama(16, 28, NOITE if v == 1 else c, k); v == 1 and estrela(q, 2, 0, 16, k * TAU / 20, OURO); met.append(q)
    brasa = []
    for k in range(4): q = novo(); (estrela(q, 0, 0, 5 - k, k * .4, OURO, 4) if v == 1 else ponto(q, 0, 0, 3.2 - k * .9, c[3 - k])); brasa.append(q)
    fumo = []
    for k in range(5):
        q = novo(); rnd = np.random.default_rng(3)
        for i in range(6): x, y = rnd.uniform(-9, 9) * (1 + k * .15), rnd.uniform(-9, 9) * (1 + k * .15); (estrela(q, x, y, 5.5 - k, k * .5 + i, OURO if i % 2 else NOITE, 4) if v == 1 else ponto(q, x, y, (7 - 1.4 * k) * rnd.uniform(.6, 1), c[max(0, 2 - k // 2)]))
        fumo.append(q)
    if v == 0:
        s = [livro_voa(0, .1, .6, 0), livro_voa(1, .45, .8, .45), livro_voa(1, .8, 1.05, .8)] + [livro_voa(k) for k in range(5)]; orb = [folha_corta(k) for k in range(4)]
        for k, q in enumerate(s[:3]): risco(q, -20 - 8 * k, 0, 20 + 8 * k, 0, 2.5 - k * .7, VERDE); risco(q, 0, -20 - 8 * k, 0, 20 + 8 * k, 2.5 - k * .7, VERDE)
    bomba = estouro(7, 38, c, 9, 9)
    for k, q in enumerate(bomba):
        for i in range(7): z = i * TAU / 7 + .3; d = 38 * (1 - (1 - (k + 1) / 7) ** 2); k < 6 and estrela(q, d * math.cos(z), d * math.sin(z), 9 - k * 1.2, z + k * .3, OURO if v == 1 else c)
    fim = [desfaz(selo(23 + 4 * k, 1, 1, .2 * k, **k_), 5)[k] for k in range(4)]
    if v == 0:                                                             # o livro fecha e as folhas se espalham
        fim = [livro_voa(3, .7, 1, 1.05), livro_voa(3, .3, .9, 1.15), novo(), novo()]
        for k, q in enumerate(fim):
            for i in range(6): z = i * TAU / 6 + .4; d = 10 + 11 * k; k and pagina(q, d * math.cos(z), d * math.sin(z) + 2 * k, z + k * .7, .8 - .15 * k)
    aura = flutua(8, c, 5 + v, lambda q, x, y, s, r, cc: s > .3 and (pagina(q, x, y, r * .4, .32 * s) if v == 0 else estrela(q, x, y, 3.8 * s, r, OURO) if v == 1 else ponto(q, x, y, 2 * s, cc[1 + int(s * 1.4)])), 5)
    return [s, orb, met, brasa, fumo, bomba, fim, brilho(15, f if v < 2 else c, (3, 5, 3)[v]), brilho(13, c, 3), aura, poeira(c[:3], 2)]


def livro_aberto(q, x, y, e, c):
    for s in (1, -1):
        poli(q, [(x, y - 9 * e), (x + s * 21 * e, y - 4 * e), (x + s * 21 * e, y + 15 * e), (x, y + 10 * e)], c[0]); poli(q, [(x, y - 7 * e), (x + s * 19 * e, y - 2 * e), (x + s * 19 * e, y + 15 * e), (x, y + 10 * e)], 'FFF0CC')
        for k in range(3): poli(q, [(x + s * 4 * e, y + (6 - 5 * k) * e), (x + s * 15 * e, y + (9 - 5 * k) * e), (x + s * 15 * e, y + (7.6 - 5 * k) * e), (x + s * 4 * e, y + (4.6 - 5 * k) * e)], c[1])
    poli(q, [(x - 1.2 * e, y - 9 * e), (x + 1.2 * e, y - 9 * e), (x + 1.2 * e, y + 11 * e), (x - 1.2 * e, y + 11 * e)], 'F2C14E')


def livro_voa(k, abre=1.0, e=1.0, brilho_=1.0):
    """livro visto de frente batendo as folhas como asas; k = fase do bater, abre = 0 fechado a 1 aberto"""
    q = novo(); b = math.sin(k * TAU / 5); w, sobe = 25 * e * max(.16, abre), (9 + 7 * b) * e * abre
    if brilho_ > 0:                                                        # halo pontilhado e letras girando em volta
        q[(RR < 31 * brilho_) & (BAY < .16)] = rgb(VERDE[0])
        for i in range(6): a = i * TAU / 6 + k * TAU / 30; x, y = 37 * brilho_ * math.cos(a), 30 * brilho_ * math.sin(a); ponto(q, x, y, 1.7, VERDE[2]); ponto(q, x, y, .6, 'FFFFFF')
    for s in (1, -1):
        capa = [(0, -11 * e), (s * w * 1.08, -11 * e + sobe - 2), (s * w * 1.08, 12 * e + sobe), (0, 12 * e)]; poli(q, capa, VERDE[0])
        for n in range(3):                                                 # folhas em camadas, cada uma um pouco atrasada
            u, h = w * (1 - .1 * n), sobe * (1 + .28 * n); c = ('C9B98A', 'F1E3BC', 'FFFBE8')[n]
            poli(q, [(0, (-9 + n) * e), (s * u * .55, (-9 + n) * e + h * .8), (s * u, (-9 + n) * e + h), (s * u, (11 + n) * e + h), (s * u * .55, (12 + n) * e + h * .8), (0, (11 + n) * e)], c)
        if abre > .5:
            for l in range(4): y = (8 - 4.4 * l) * e; poli(q, [(s * 4 * e, y + sobe * .3), (s * w * .72, y + sobe * 1.12), (s * w * .72, y + sobe * 1.12 - 1.5), (s * 4 * e, y + sobe * .3 - 1.5)], VERDE[1])
    poli(q, [(-1.6 * e, -11 * e), (1.6 * e, -11 * e), (1.6 * e, 13 * e), (-1.6 * e, 13 * e)], OURO[1]); poli(q, [(-.6, -10 * e), (.6, -10 * e), (.6, 12 * e), (-.6, 12 * e)], OURO[2]); poli(q, [(-1.5, -11 * e), (1.5, -11 * e), (2, -18 * e), (0, -15.5 * e), (-2, -18 * e)], 'D9304F')
    return q


def folha_corta(k):
    """pagina que voa de lado, dobrando no vento, com rastro verde"""
    q = novo()
    for i, y in enumerate((-4, 0, 4)): risco(q, -30 + 4 * ((k + i) % 3), y, 2, y * .7, 2 - abs(y) * .2, VERDE[:3])
    d = 3.2 * math.sin(k * TAU / 4)
    poli(q, [(-9, -7 + d), (0, -7 - d), (11, -5 + d), (13, 1 + d), (10, 7 + d), (0, 7 - d), (-9, 7 + d)], 'A8743A'); poli(q, [(-8, -5.6 + d), (0, -5.6 - d), (10, -4 + d), (11.4, 1 + d), (9, 5.6 + d), (0, 5.6 - d), (-8, 5.6 + d)], 'FFFBE8')
    for y in (-3, 0, 3): poli(q, [(-5, y + d + .6), (0, y - d + .6), (6, y + d + .6), (6, y + d - .6), (0, y - d - .6), (-5, y + d - .6)], VERDE[1])
    return q


def olho(q, x, y, r, p=0):
    m = np.abs(Y - y) < r * .62 * np.clip(1 - ((X - x) / r) ** 2, 0, 1); q[m] = rgb('FFE0C0'); ponto(q, x, y, r * (.42 + .08 * p), 'FF3B3B'); ponto(q, x, y, r * .2, '0A0614')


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
            [moldura('0C1F40', 'A8ECFF', i1), moldura('0A1830', '3F9BE8', i2), moldura('14264A', 'FFFFFF', i3)]] + giros(machado, 6, 25, 9, [GELO], '3F9BE8', .55)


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


def machado_evo(q, v, e=1.0):
    u, w = X / e, Y / e
    def cabo(x0, x1): q[(np.abs(w) < 2.6) & (u > x0) & (u < x1)] = rgb('1A1830'); q[(np.abs(w) < 1.6) & (u > x0 + 1) & (u < x1 - 1)] = rgb(('2F6B62', '7C93B5', '5A3C8A')[v])
    if v == 0:                                                              # lua crescente
        cabo(-22, 6); d1, d2 = np.hypot(u - 6, w), np.hypot(u - .5, w); m = (d1 < 20) & (d2 > 14.5); q[m] = rgb(AURORA[0]); m &= d1 < 19; q[m] = rgb(AURORA[1]); q[m & (d1 > 14)] = rgb(AURORA[2]); q[m & (d1 > 17)] = rgb(AURORA[3])
        ponto(q, 4 * e, 0, 4 * e, AURORA[0]); ponto(q, 4 * e, 0, 2.8 * e, 'FFF7C2')
    elif v == 1:                                                            # floco de neve
        cabo(-22, 8)
        for i in range(6):
            z = i * TAU / 6; cx, cy = 7 * e, 0
            poli(q, [(cx + a, cy + b) for a, b in gira([(0, -2.6 * e), (13 * e, -2.2 * e), (18 * e, 0), (13 * e, 2.2 * e), (0, 2.6 * e)], z)], NEVE[0]); poli(q, [(cx + a, cy + b) for a, b in gira([(0, -1.4 * e), (13 * e, -1.1 * e), (16.5 * e, 0), (13 * e, 1.1 * e), (0, 1.4 * e)], z)], NEVE[3])
            for s in (1, -1): poli(q, [(cx + a, cy + b) for a, b in gira([(6 * e, 0), (12.5 * e, s * 6.5 * e), (9.5 * e, 0)], z)], NEVE[2])
        ponto(q, 7 * e, 0, 4 * e, NEVE[1]); ponto(q, 7 * e, 0, 2.4 * e, 'FFFFFF')
    else:                                                                   # duas cabecas, uma de cada cor
        cabo(-16, 16)
        for s, c in ((1, GELO), (-1, GEMEO)):
            for t in (1, -1):
                a, b = u * s - 14, w * t; f = np.hypot(a, b - 1); m = (b > 1.2) & (f < 15) & (np.hypot(a - 14, b - 8) > 8) & (np.hypot(a + 14, b - 8) > 8); q[m] = rgb(c[0]); m &= f < 14; q[m] = rgb(c[1]); q[m & (f > 9)] = rgb(c[2]); q[m & (f > 12)] = rgb(c[3])
            ponto(q, s * 14 * e, 0, 3 * e, c[0]); ponto(q, s * 14 * e, 0, 2 * e, c[3])
    return q


def rin_evo(v):
    c = (AURORA, NEVE, GEMEO)[v]; eixo, vento, cacos = [], [], []
    for k in range(4):
        q = novo()
        for j in range(2 if v != 1 else 3): n = 2 if v != 1 else 3; corte(q, (25, 24, 27)[v], .15 + j * TAU / n + (2.2, 1.2, 1.7)[v], .15 + j * TAU / n, (7, 4, 6)[v] - k % 2, (c if v != 2 or j else GELO)[:3], -1)
        faiscas(q, (2, 6, 2)[v], 27, 1.5, c, 20 + k); machado_evo(q, v, .8); eixo.append(q)
    for k in range(5):
        q = novo()
        if v == 1:
            for i in range(5): z = i * TAU / 5 + k * .2; ponto(q, (10 + 3 * k) * math.cos(z), (10 + 3 * k) * math.sin(z), 2.4 - k * .45, NEVE[2 + i % 2])
        else:
            for j in range(2): corte(q, 22 - k, -k * .5 + j * math.pi + (2.4 if v == 0 else 1.4), -k * .5 + j * math.pi, 5 - .8 * k, (c if j or v == 0 else GELO)[:3], -1, .16 * k)
        vento.append(q)
    def cristal(q, x, y, a, t):
        if v == 1:
            for i in range(3): z = a + i * math.pi / 3; risco(q, x - t * .8 * math.cos(z), y - t * .8 * math.sin(z), x + t * .8 * math.cos(z), y + t * .8 * math.sin(z), 1.7, NEVE)
        else: poli(q, gira([(-t * .7, 0), (0, -t * .42), (t, 0), (0, t * .42)], a, x, y), c[0]); poli(q, gira([(-t * .5, 0), (0, -t * .26), (t * .8, 0), (0, t * .26)], a, x, y), c[2]); poli(q, gira([(-t * .4, .5), (t * .7, .5), (0, t * .24)], a, x, y), c[3])
    for k in range(3): q = novo(); cristal(q, 0, 0, k * .35 if v == 1 else 0, 9); cacos.append(q)
    quebra = estouro(7, 34, c, 15, 10)
    for k, q in enumerate(quebra):
        for i in range(6): a = i * TAU / 6 + .2; d = 34 * (1 - (1 - (k + 1) / 7) ** 2); k < 6 and cristal(q, d * math.cos(a), d * math.sin(a), a, 9 - k)
    aura = flutua(8, c, 8 + v, lambda q, x, y, s, r, cc: s > .3 and (cristal(q, x, y, r, 4.5 * s) if v else ponto(q, x, y, 1.9 * s, cc[1 + int(s * 2.4)])), 6)
    return [eixo, vento, cacos, quebra, brilho(18, c, (3, 3, 2)[v]), brilho(12, c, 3), aura, poeira(c[:3], 2), [novo()]] + giros(lambda q, e: machado_evo(q, v, e), (3, 7, 0)[v], (25, 24, 31)[v], (11, 6, 9)[v], ([c], [c], [c, GELO])[v], c[1], .55, **({}, dict(laminas=3, cauda=1.5), dict(frente=math.pi, cauda=2.2))[v])


def katana_evo(v):
    q = novo()
    if v < 2:
        c, L = ((SAKURA, 17), (VAZIO, 23))[v]
        for x in range(-14, L):
            y = round(((x + 14) / 31) ** 2 * 3); h = (4 if v else 3) if x < L - 3 else L - x
            for d in range(h): q[47 - y + d, 47 + x] = rgb((c[3], c[2], c[1])[min(d, 2)] if v == 0 else (VAZIO[2], '150A28', '0A0614', '0A0614')[d])
        q[47:50, 21:31] = rgb(('5E1230', '0A0614')[v]); q[48, 22:31:3] = rgb(c[2])
        if v == 0: flor(q, -15.5, -1, .3, 7, SAKURA)
        else: q[43:54, 31:33] = rgb('6A34CC'); q[45:52, 32] = rgb('BE94FF')
    else:                                                                   # duas espadas
        for s, c in ((1, OURO), (-1, ACO)):
            a = s * .16; lamina(q, 6, s * 4, a, 17, c); poli(q, gira([(-21, -1.3), (-11, -1.3), (-11, 1.3), (-21, 1.3)], a, 6, s * 4), '5E1230')
    return q


def livro_evo(v):
    q = novo()
    if v == 0: livro_aberto(q, 0, -2, .62, VERDE); return q
    c, borda = ((NOITE, 'FFE07A'), (['1A0509', '3A0A14', 'B3122F', 'FF5A4E'], 'B3122F'))[v - 1]
    q[37:57, 39:57] = rgb('0A0614'); q[38:56, 40:56] = rgb(c[0] if v == 1 else c[1]); q[38:56, 40:42] = rgb(c[1] if v == 1 else c[0]); q[39:55, 55:57] = rgb('FFF0CC')
    for y, x in ((38, 43), (38, 54), (55, 43), (55, 54)): q[y, x] = rgb(borda)
    if v == 1: estrela(q, 1, .5, 6.5, math.pi / 2, OURO)
    else: olho(q, 1, .5, 6); q[43, 46:52] = rgb('FF5A4E'); q[52, 46:52] = rgb('FF5A4E')
    return q


if __name__ == '__main__':
    for v in range(3):
        for nome, arma, f in (('ronin', katana_evo(v), ronin_evo), ('andarilho', livro_evo(v), andarilho_evo), ('ninja-gelo', machado_evo(novo(), v), rin_evo)):
            recorta(arma).save(P / nome / f'gun-{v}.png'); linhas = f(v); s = np.zeros((N * len(linhas), N * 8, 4), np.uint8)
            for y, l in enumerate(linhas):
                for x, q in enumerate(l): s[y * N:y * N + N, x * N:x * N + N] = q
            Image.fromarray(s).save(P / nome / f'fx-{v}.png')
    for nome, a in (('ronin', katana()), ('andarilho', livro()), ('ninja-gelo', machado(novo())[24:72, :, :])): recorta(a).save(P / nome / 'gun.png')
    for nome, f in (('ronin', ronin), ('andarilho', andarilho), ('ninja-gelo', rin)):
        linhas = f(); s = np.zeros((N * len(linhas), N * 8, 4), np.uint8)
        for y, l in enumerate(linhas):
            for x, q in enumerate(l): s[y * N:y * N + N, x * N:x * N + N] = q
        im = Image.fromarray(s); im.save(P / nome / 'fx.png'); print(nome, im.size, (P / nome / 'fx.png').stat().st_size)
