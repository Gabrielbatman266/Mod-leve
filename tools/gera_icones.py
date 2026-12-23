#!/usr/bin/env python3
"""Desenha packs/<heroi>/icones.png: um icone de 48x48 para cada carta propria, na ordem das linhas habilidade= do pack.txt.
Uso: python3 tools/gera_icones.py [heroi]"""
import math, pathlib, sys
from PIL import Image
from pixel import Tela, curva, fita, confere, SS

PACKS = pathlib.Path(__file__).parent.parent / 'packs'
L = 48
sin, cos, pi = math.sin, math.cos, math.pi


def circ(x, y, r, n=28, ry=None): return [(x + r * cos(i * 2 * pi / n), y + (ry or r) * sin(i * 2 * pi / n)) for i in range(n)]
def ret(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def gira(p, x, y, a, k=1): return [(x + k * (u * cos(a) - v * sin(a)), y + k * (u * sin(a) + v * cos(a))) for u, v in p]
def estrela(x, y, r, n=4, dentro=.32, a=-pi / 2): return [(x + (r if i % 2 == 0 else r * dentro) * cos(a + i * pi / n), y + (r if i % 2 == 0 else r * dentro) * sin(a + i * pi / n)) for i in range(2 * n)]
def lua(x, y, r, a=0, fino=.55): return gira([(r * cos(t), r * sin(t)) for t in [-pi / 2 + i * pi / 14 for i in range(15)]] + [(r * fino * cos(t), r * sin(t)) for t in [pi / 2 - i * pi / 14 for i in range(15)]], x, y, a)
def gota(x, y, r, a, c=2.2): return gira([(c * r, 0), (.5 * r, -.75 * r), (-.4 * r, -.85 * r), (-r, 0), (-.4 * r, .85 * r), (.5 * r, .75 * r)], x, y, a)


class Icone:
    def __init__(s, borda, fundo):
        s.t = Tela(L, L); k = 5
        q = lambda m: [(m + k, m), (L - m - k, m), (L - m, m + k), (L - m, L - m - k), (L - m - k, L - m), (m + k, L - m), (m, L - m - k), (m, m + k)]
        s.f(q(1), borda, 1.4, 1.6); s.p(q(4), fundo[0]); s.dentro = s.t.mascara(q(4))
        s.p(circ(24, 24, 17), fundo[1]); s.p(circ(24, 24, 11), fundo[2])
    def f(s, pts, tons, luz=1.3, sombra=1.7): s.t.forma(pts, tons, luz, sombra, dentro=getattr(s, 'dentro', None))
    def p(s, pts, cor): m = s.t.mascara(pts); s.t.pinta(m & s.dentro if hasattr(s, 'dentro') else m, cor)
    def b(s, pts, tons, borda='140d1c', g=1.1, **k):
        """forma com contorno escuro, para separar do fundo"""
        cx, cy = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts); m = s.t.mascara(pts); r = m.copy(); q = round(g * SS)
        from pixel import desloca
        for a in range(12): r |= desloca(m, round(q * sin(a * pi / 6)), round(q * cos(a * pi / 6)))
        s.t.pinta(r & s.dentro, borda); s.f(pts, tons, **k)
    def fim(s): return s.t.reduz().limpa().imagem()


# ---------------- cores: sombra, base, luz
OURO, PAPEL = ('9a5a1e', 'e8a53a', 'ffe08a'), ('8fa8c8', 'dbe8f4', 'ffffff')
FERRO, VERM = ('39465e', '6b7f9e', 'b4c8dc'), ('7e2034', 'c8404a', 'f0806a')
CEU, LUZ = ('2c6ea0', '4cb4e0', 'b6f0ff'), ('e8a53a', 'ffe08a', 'fffbe0')
ROSA, ROXO = ('a03070', 'ea5fa2', 'ffb6d4'), ('41297a', '7a4cc4', 'bc94f4')
VERDE, OSSO = ('1f6b4a', '3fbf74', 'b6f79a'), ('8c8468', 'd8d0b0', 'fbf6e0')
GELO, MADEIRA = ('3a7fc8', '86ccf4', 'eafcff'), ('4e2c26', '8a5236', 'c08a54')
BRASA, ACO = ('a83a1c', 'f07a2a', 'ffcf6a'), ('5c6684', 'a8b6cc', 'f4faff')

FUNDO = {'engenheiro': (OURO, ('0d1a30', '14284a', '1d3a66')), 'andarilho': (BRASA, ('1e1020', '35182c', '52243a')), 'guardiao': (ROSA, ('160c2a', '26144a', '3c2070')),
         'necromante': (VERDE, ('0b1716', '122a26', '1b4238')), 'ninja-gelo': (GELO, ('0c1630', '14284e', '1f3f76')), 'ronin': (VERM, ('1c0c16', '341422', '541e30'))}


# ---------------- Ravi
def aviao(i, x, y, k, a=-.5):
    i.b(gira([(12, 0), (-9, -8), (-5, 0), (-9, 6)], x, y, a, k), PAPEL); i.p(gira([(12, 0), (-5, 0), (-8, 5)], x, y, a, k), CEU[1])
def torre(i, x, y, k, topo=LUZ):
    i.b(gira([(-7, 12), (-4, 0), (4, 0), (7, 12)], x, y, 0, k), FERRO); i.b(gira(ret(-6, -5, 6, 1), x, y, 0, k), VERM); i.b(gira(circ(0, -8, 4.6), x, y, 0, k), topo)
def ravi1(i):
    for x, y in ((12, 36), (33, 38)): i.p(estrela(x, y, 7, 8, .55), OURO[0]); i.f(circ(x, y, 4), LUZ)
    aviao(i, 15, 26, .62); aviao(i, 34, 27, .62); aviao(i, 25, 17, 1)
def ravi2(i): torre(i, 13, 28, .72, CEU); torre(i, 35, 28, .72, BRASA); torre(i, 24, 25, 1.05)
def ravi3(i):
    d = [(24 + (15 if (j // 2) % 2 == 0 else 11.4) * cos((j + .5) * pi / 16), 24 + (15 if (j // 2) % 2 == 0 else 11.4) * sin((j + .5) * pi / 16)) for j in range(32)]
    i.b(d, FERRO); i.b(circ(24, 24, 6), CEU); i.b([(27, 7), (17, 26), (23, 26), (20, 41), (32, 20), (25, 20)], LUZ)
def bomba(i, x, y, r):
    i.b(circ(x, y, r), ('1a2238', '39465e', '8fa8c8')); i.b(gira(ret(-2.4, -r - 2.4, 2.4, -r + 1), x, y, .5), OURO); i.f(estrela(x + r * .82, y - r * 1.15, r * .62, 4), LUZ, 0, 0)
def ravi4(i):
    i.p(estrela(24, 26, 19, 12, .74), BRASA[0]); i.p(estrela(24, 26, 15.5, 12, .72), BRASA[1]); bomba(i, 17, 30, 7.6); bomba(i, 31, 24, 7.6)
def ravi5(i):
    i.p([(14, 22), (47, 6), (47, 30)], '8a7a4a'); i.p([(14, 22), (47, 12), (47, 25)], LUZ[1]); i.p([(14, 22), (47, 16), (47, 21)], LUZ[2])
    i.b([(8, 42), (10, 25), (18, 25), (20, 42)], PAPEL); i.p([(9.4, 31), (18.6, 31), (19.2, 36), (8.8, 36)], VERM[1]); i.b(ret(9, 18, 19, 25), LUZ); i.b([(7, 18), (14, 10), (21, 18)], VERM)


# ---------------- Tomo
def selo(i, x, y, r, tom=BRASA):
    i.b(circ(x, y, r), tom); i.p(circ(x, y, r * .74), '35182c'); i.f(estrela(x, y, r * .72, 3, .5), LUZ, 0, 0)
def livro(i, x, y, k):
    for d in (-1, 1): i.b(gira([(0, -7), (d * 12, -10), (d * 12, 6), (0, 9)], x, y, 0, k), PAPEL if d > 0 else ('b89a78', 'ecdcb8', 'fff8e0'))
    i.p(gira(ret(-1, -7, 1, 10), x, y, 0, k), VERM[0])
def tomo1(i): selo(i, 24, 14, 8); selo(i, 13, 31, 8, ROXO); selo(i, 35, 31, 8, ROXO)
def orbe(i, x, y, r, a, tom=BRASA): i.b(gota(x, y, r, a, 3), tom); i.f(circ(x, y, r * .55), LUZ, 0, 0)
def tomo2(i): livro(i, 24, 35, .9); orbe(i, 15, 18, 5, pi / 2 - pi * 1.12 + pi); orbe(i, 33, 18, 5, pi / 2 + .38); orbe(i, 24, 12, 5.6, pi / 2)
def tomo3(i):
    i.b([(46, 2), (14, 25), (24, 36)], BRASA); i.p([(43, 6), (18, 27), (24, 32)], LUZ[1]); i.b(circ(17, 32, 9), MADEIRA); i.p(circ(14, 33, 2.2), MADEIRA[0]); i.p(circ(20, 28, 1.8), MADEIRA[0]); i.p(circ(20, 35, 1.5), MADEIRA[0])
def tomo4(i):
    for j in range(8): orbe(i, 24 + 15 * cos(j * pi / 4 + .39), 24 + 15 * sin(j * pi / 4 + .39), 2.5, j * pi / 4 + .39 + pi)
    i.b(estrela(24, 24, 13, 8, .55), BRASA); i.f(estrela(24, 24, 8, 4, .4), LUZ, 0, 0)
def bota(i, tom, extra):
    i.b([(18, 9), (29, 9), (29, 26), (39, 31), (41, 38), (17, 38)], tom); i.b(ret(16, 36, 41, 40), MADEIRA); i.b(ret(16.5, 8, 30.5, 13), extra)
    for y, c in ((18, 6), (25, 9), (32, 6)): i.f(fita([(15 - c, y), (14, y)], .6, 2.4), LUZ if tom is MADEIRA else ACO, 0, 0)
def tomo5(i): bota(i, MADEIRA, BRASA)


# ---------------- Akin
def galaxia(i, x, y, r, tom, a=0, braco=2):
    for j in range(braco):
        b = a + j * 2 * pi / braco
        i.b(fita([(x + r * u * cos(b + u * 3.4), y + r * u * sin(b + u * 3.4) * .82) for u in (.12, .35, .6, .82, 1)], r * .42, r * .08, r * .34), tom)
    i.f(circ(x, y, r * .3), LUZ, 0, 0)
def akin1(i): galaxia(i, 16, 17, 12, OURO); galaxia(i, 32, 31, 12, OURO, 1.4)
def akin2(i):
    galaxia(i, 24, 24, 19, ROXO, .4, 3); i.p(circ(24, 24, 8.4), 'ffe08a'); i.p(circ(24, 24, 7), '08040f')
def cometa(i, x, y, r, a): i.b(gota(x, y, r, a, 4.4), ROSA); i.p(gota(x, y, r * .6, a, 4), ROSA[2]); i.f(circ(x, y, r * .5), LUZ, 0, 0)
def akin3(i): cometa(i, 13, 16, 5, .28); cometa(i, 35, 32, 5, pi + .28)
def akin4(i):
    for x, y, r, t in ((24, 24, 12, OURO), (11, 13, 5.5, ROSA), (37, 14, 6.5, ROSA), (12, 35, 6.5, ROXO), (36, 36, 5.5, OURO)): i.b(estrela(x, y, r, 4, .36), t); i.f(circ(x, y, r * .2), LUZ, 0, 0)
def flor(i, x, y, r, n, tom, miolo=OURO):
    for j in range(n): i.b(gira(curva([(.15 * r, 0), (.55 * r, -.34 * r), (r, -.1 * r), (r, .1 * r), (.55 * r, .34 * r)]), x, y, j * 2 * pi / n - pi / 2), tom)
    i.b(circ(x, y, r * .27), miolo)
def akin5(i): flor(i, 24, 24, 18, 6, ROXO); flor(i, 24, 24, 12, 6, ROSA)


# ---------------- Morvan
def cranio(i, x, y, k, olho='3fbf74', tom=OSSO):
    i.b(gira(curva([(0, -9), (7, -6), (8.4, 0), (5, 4.6), (4.4, 8.6), (-4.4, 8.6), (-5, 4.6), (-8.4, 0), (-7, -6)]), x, y, 0, k), tom)
    for d in (-1, 1): i.p(circ(x + d * 3.6 * k, y + .2 * k, 2.4 * k), '0b1716'); i.p(circ(x + d * 3.6 * k, y + .4 * k, 1.25 * k), olho)
    i.p(gira([(0, 2.6), (1.4, 5), (-1.4, 5)], x, y, 0, k), '0b1716')
def morvan1(i): cranio(i, 12.5, 29, .8); cranio(i, 35.5, 29, .8); cranio(i, 24, 21, 1.25)
def morvan2(i):
    i.b(curva([(24, 6), (39, 13), (42, 25), (24, 21), (6, 25), (9, 13)]), OSSO); i.p([(8, 24), (40, 24), (37, 34), (11, 34)], '4a1020')
    for j in range(5): i.b([(10 + j * 5.8, 22), (15.4 + j * 5.8, 22), (12.7 + j * 5.8, 29.5)], OSSO, luz=0)
    i.b(curva([(9, 33), (24, 36), (39, 33), (34, 42), (24, 44), (14, 42)]), OSSO)
    for j in range(4): i.b([(13 + j * 5.8, 36), (18.4 + j * 5.8, 36), (15.7 + j * 5.8, 29.5)], OSSO, luz=0)
def morvan3(i):
    i.b(circ(24, 9, 3.6), OURO); i.b(curva([(24, 9), (31, 13), (33, 26), (38, 34), (10, 34), (15, 26), (17, 13)]), OURO); i.b(ret(8.5, 32, 39.5, 36), OURO); i.b(circ(24, 39.5, 3.4), VERDE)
    for d in (-1, 1): i.f(lua(24 + d * 17, 21, 6, 0 if d > 0 else pi, .6), VERDE, 0, 0)
def alma(i, x, y, k, d=1):
    i.b(gira(curva([(0, -8), (6, -4), (6, 4), (2, 10), (d * 8, 15), (-3, 13), (-6, 4), (-6, -4)]), x, y, 0, k), VERDE)
    for e in (-1, 1): i.p(circ(x + e * 2.5 * k, y - 1.6 * k, 1.5 * k), '0b1716')
    i.p(circ(x, y + 3 * k, 1.5 * k, ry=2.1 * k), '0b1716')
def morvan4(i): alma(i, 13, 27, .8, -1); alma(i, 35, 27, .8); alma(i, 24, 18, 1.2)
def morvan5(i):
    i.b(curva([(24, 40), (9, 26), (8, 15), (16, 9), (24, 15), (32, 9), (40, 15), (39, 26)]), VERM); cranio(i, 24, 23, .9, 'f0806a')


# ---------------- Rin
def caco(i, x, y, r, a, tom=GELO): i.b(gira([(r, 0), (0, -.36 * r), (-.62 * r, 0), (0, .36 * r)], x, y, a), tom); i.p(gira([(r * .8, 0), (0, -.12 * r), (-.4 * r, 0)], x, y, a), GELO[2])
def machado(i, x, y, k, a=.7):
    i.b(gira(ret(-1.5, -14, 1.5, 17), x, y, a, k), MADEIRA)
    for d in (-1, 1): i.b(gira(curva([(d * 1, -11), (d * 8, -16), (d * 13, -8), (d * 9, 1), (d * 1, -4)]), x, y, a, k), GELO)
    i.b(gira(circ(0, -8, 2.6), x, y, a, k), ACO)
def rin1(i):
    for j in range(7): caco(i, 24 + 11 * cos(j * 2 * pi / 7 - pi / 2), 24 + 11 * sin(j * 2 * pi / 7 - pi / 2), 9, j * 2 * pi / 7 - pi / 2)
    i.f(estrela(24, 24, 5, 4), ACO, 0, 0)
def rin2(i): machado(i, 22, 28, 1.32)
def rin3(i): machado(i, 14, 27, .68, -.45); machado(i, 34, 27, .68, .45); machado(i, 24, 24, .95, 0)
def rin4(i):
    for y, w in ((15, 20), (25, 14), (35, 19)): i.b(fita([(24 - w + 3, y + 2), (24 - 4, y + 3), (24 + 6, y - 3), (44, y - 1)], .8, 1.2, 3.6), CEU, luz=0)
    machado(i, 25, 26, .92, 1.25)
def rin5(i): bota(i, ('2a4a8a', '4a7ac4', '9cc8f4'), PAPEL); i.f(estrela(35, 15, 6, 3, .3), GELO, 0, 0); i.f(estrela(35, 15, 6, 3, .3, pi / 2), GELO, 0, 0)


# ---------------- Kenji
def katana(i, x, y, k, a):
    i.b(gira([(-1.7, 5), (-1.7, -17), (1.2, -21), (1.7, -17), (1.7, 5)], x, y, a, k), ACO, sombra=1); i.b(gira(ret(-1.7, 6, 1.7, 15), x, y, a, k), ROXO); i.b(gira(ret(-4.4, 4, 4.4, 6.6), x, y, a, k), OURO)
def petala(i, x, y, r, a): i.b(gira(curva([(-r, 0), (-.2 * r, -.6 * r), (r, -.3 * r), (.7 * r, 0), (r, .3 * r), (-.2 * r, .6 * r)]), x, y, a), ROSA)
def kenji1(i):
    katana(i, 22, 27, 1.05, .75)
    for x, y, r, a in ((13, 13, 5.5, .6), (24, 9, 4, 2), (36, 27, 5.5, 1.1), (33, 38, 4.4, 2.6), (10, 26, 4, -.7)): petala(i, x, y, r, a)
def kenji2(i):
    i.b(lua(17, 24, 20, 0, .35), VERM); i.b(lua(15, 24, 15, 0, .35), BRASA); i.f(lua(13, 24, 10, 0, .4), LUZ, 0, 0)
def kenji3(i):
    for j in range(6): i.b(lua(24 + 8 * cos(j * pi / 3), 24 + 8 * sin(j * pi / 3), 8, j * pi / 3, .45), VERM if j % 2 else ROSA)
    katana(i, 24, 26, .92, 0)
def kenji4(i): i.b(circ(24, 24, 17), VERM); i.p(circ(24, 24, 14), '341422'); katana(i, 24, 25, 1, -.75); katana(i, 24, 25, 1, .75)
def kenji5(i):
    bota(i, ('2c2440', '4a3c6a', '8474ac'), VERM); petala(i, 36, 15, 5, .6)


TODOS = {'engenheiro': (ravi1, ravi2, ravi3, ravi4, ravi5), 'andarilho': (tomo1, tomo2, tomo3, tomo4, tomo5), 'guardiao': (akin1, akin2, akin3, akin4, akin5),
         'necromante': (morvan1, morvan2, morvan3, morvan4, morvan5), 'ninja-gelo': (rin1, rin2, rin3, rin4, rin5), 'ronin': (kenji1, kenji2, kenji3, kenji4, kenji5)}

if __name__ == '__main__':
    for h in sys.argv[1:] or TODOS:
        folha = Image.new('RGBA', (L * 5, L))
        for n, d in enumerate(TODOS[h]):
            i = Icone(*FUNDO[h]); d(i); im = i.fim(); confere(im, f'{h} {n + 1}'); folha.paste(im, (n * L, 0))
        folha.save(PACKS / h / 'icones.png')
