"""Pixel art limpa: desenha formas grandes e entrega blocos de cor sem ponto solto.

As regras vem de guias de pixel art (veja packs/PIXEL-ART.md): luz de um lado so, poucas cores por
material com o tom mudando junto com o brilho, contorno colorido e nada de pixel perdido.
"""
import math
import numpy as np
from PIL import Image, ImageDraw

SS = 8                                             # desenha 8x maior e fica com a cor que mais aparece em cada pixel


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def curva(pts, fechada=True, n=8):
    """passa uma curva suave pelos pontos"""
    p = [np.array(q, float) for q in pts]; k = len(p); r = []
    for i in range(k if fechada else k - 1):
        a, b, c, d = (p[(i + j) % k] if fechada else p[min(max(i + j, 0), k - 1)] for j in (-1, 0, 1, 2))
        for t in np.arange(n) / n: r.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return r if fechada else r + [tuple(p[-1])]


def fita(pts, w0, w1, meio=None):
    """faixa que segue uma curva: largura w0 no comeco, w1 no fim (meio: largura no centro)"""
    c = curva(pts, False); a, b = [], []
    for i, (x, y) in enumerate(c):
        u = i / (len(c) - 1); w = (w0 + (w1 - w0) * u if meio is None else (w0 * (1 - u) + w1 * u) + (meio - (w0 + w1) / 2) * 4 * u * (1 - u)) / 2
        x0, y0 = c[max(0, i - 1)]; x1, y1 = c[min(len(c) - 1, i + 1)]; l = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / l, (x1 - x0) / l
        a.append((x + nx * w, y + ny * w)); b.append((x - nx * w, y - ny * w))
    return a + b[::-1]


def desloca(m, dy, dx):
    """anda com a mascara sem dar a volta pela outra borda"""
    r = np.zeros_like(m); h, w = m.shape; r[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = m[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]; return r


class Tela:
    def __init__(s, w, h, escala=1, ox=0, oy=0):
        s.e, s.ox, s.oy = escala, ox, oy
        s.w, s.h, s.cores = w, h, ['']; s.a = np.zeros((h * SS, w * SS), np.uint8)
    def cor(s, h):
        if h not in s.cores: s.cores.append(h)
        return s.cores.index(h)
    def mascara(s, pts):
        m = Image.new('L', (s.w * SS, s.h * SS)); ImageDraw.Draw(m).polygon([((x * s.e + s.ox) * SS, (y * s.e + s.oy) * SS) for x, y in pts], fill=1); return np.asarray(m).astype(bool)
    def ponto(s, x, y): return x * s.e + s.ox, y * s.e + s.oy
    def pinta(s, m, h): s.a[m] = s.cor(h)
    def forma(s, pts, tons, luz=1.6, sombra=2.2, dx=.6, dy=-.8, dentro=None):
        """tons = (sombra, base, luz). A luz vem de um lado so (dx, dy), entao nunca vira almofada"""
        m = s.mascara(pts) if not isinstance(pts, np.ndarray) else pts
        if dentro is not None: m = m & dentro
        def anda(k): return desloca(m, round(dy * k * s.e * SS), round(dx * k * s.e * SS))
        s.pinta(m, tons[1])
        if sombra and tons[0]: s.pinta(m & ~anda(sombra), tons[0])
        if luz and len(tons) > 2: s.pinta(m & ~anda(-luz), tons[2])
        return m
    def reduz(s):
        b = s.a.reshape(s.h, SS, s.w, SS).transpose(0, 2, 1, 3).reshape(s.h, s.w, -1); n = np.stack([(b == i).sum(2) for i in range(len(s.cores))], 2)
        n[:, :, 0] -= 1; return Mapa(n.argmax(2).astype(np.uint8), s.cores)


class Mapa:
    """imagem pequena em indices de cor"""
    def __init__(s, a, cores): s.a, s.cores = a, cores
    def limpa(s, vezes=2):
        """pixel sem nenhum vizinho igual vira a cor mais comum em volta"""
        for _ in range(vezes):
            p = np.pad(s.a, 1); v = np.stack([p[1 + y:p.shape[0] - 1 + y, 1 + x:p.shape[1] - 1 + x] for y in (-1, 0, 1) for x in (-1, 0, 1) if x or y]); so = (v == s.a).sum(0) == 0
            for y, x in zip(*np.nonzero(so)): s.a[y, x] = np.bincount(v[:, y, x]).argmax()
        return s
    def contorno(s, h, claro=None, cantos=False):
        """borda por fora; claro: cor das bordas viradas para a luz (cima e direita)"""
        i = len(s.cores); s.cores = s.cores + [h, claro or h]; m = np.pad(s.a > 0, 1); o = s.a == 0
        d = lambda y, x: m[1 + y:m.shape[0] - 1 + y, 1 + x:m.shape[1] - 1 + x]
        baixo = d(-1, 0) | d(0, 1); cima = d(1, 0) | d(0, -1)
        if cantos: baixo |= d(-1, -1) | d(1, 1) | d(-1, 1) | d(1, -1)
        s.a[o & cima] = i + 1; s.a[o & baixo] = i; return s
    def carimba(s, x, y, linhas, t):
        for j, l in enumerate(linhas):
            for i, c in enumerate(l):
                if c in t and 0 <= y + j < s.a.shape[0] and 0 <= x + i < s.a.shape[1]:
                    if t[c] not in s.cores: s.cores = s.cores + [t[c]]
                    s.a[y + j, x + i] = s.cores.index(t[c])
        return s
    def imagem(s):
        t = np.array([(0, 0, 0, 0)] + [rgb(c) + (255,) for c in s.cores[1:]], np.uint8); return Image.fromarray(t[s.a])


def confere(im, nome, cores=28, soltos=.03):
    """reprova desenho com cores demais, pontos soltos demais ou transparencia pela metade"""
    a = np.asarray(im.convert('RGBA')).astype(int); m = a[:, :, 3] > 0; c = a[:, :, 0] << 16 | a[:, :, 1] << 8 | a[:, :, 2]; c = np.where(m, c, -1); p = np.pad(c, 1, constant_values=-1)
    v = np.stack([p[1 + y:p.shape[0] - 1 + y, 1 + x:p.shape[1] - 1 + x] for y in (-1, 0, 1) for x in (-1, 0, 1) if x or y]); so = ((v == c).sum(0) == 0) & m
    r = {'cores': len(set(c[m])), 'soltos': round(so.sum() / max(1, m.sum()), 3), 'meio': int(((a[:, :, 3] > 0) & (a[:, :, 3] < 255)).sum())}
    r['soltos'] = float(r['soltos']); print(nome, r, 'ok' if r['cores'] <= cores and r['soltos'] <= soltos and not r['meio'] else 'REVER'); return r
