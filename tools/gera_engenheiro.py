#!/usr/bin/env python3
"""Ravi, o Engenheiro dos Farois: corpo (normal e 3 evolucoes), retrato, compasso, torretas e efeitos. Tudo desenhado aqui, com tools/pixel.py.
Uso: python3 tools/gera_engenheiro.py [corpo|efeitos|retrato]"""
import math, pathlib, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
from pixel import Tela, curva, fita, confere, desloca
from gera_deuses import Pose, estrela, disco

D = pathlib.Path(__file__).parent.parent / 'packs/engenheiro'; D.mkdir(exist_ok=True); TAU = math.tau
PELE = ('8E4A34', 'CF8456', 'F2B27C')
LUZ = ('E8871E', 'FFD04A', 'FFF6C8')
# casaco, forro, metal, cabelo, cachecol: (sombra, base, luz)
RAVI = [
    dict(roupa=('A89478', 'F0E4CA', 'FFFDF2'), forro=('6E1A20', 'B8322C', 'E8604A'), metal=('8A5220', 'D9962E', 'FFDE7E'), cabelo=('161A30', '2C3458', '5468A0'), pano=('6E1A20', 'B8322C', 'E8604A'), escuro=('1A1826', '34303F', '5A5468'), linha='24101A'),
    dict(roupa=('12382E', '1F6448', '46A468'), forro=('0C2622', '164638', '2A7050'), metal=('8A6A1C', 'D8B83A', 'FBF29A'), cabelo=('161A30', '2C3458', '5468A0'), pano=('7A9A1E', 'C8EC3C', 'F8FFB0'), escuro=('0C1C1E', '183234', '2E5450'), linha='06181A'),
    dict(roupa=('16246A', '2448B4', '4E86EC'), forro=('101642', '1C2A78', '3450B0'), metal=('8494C8', 'CCDCF8', 'FFFFFF'), cabelo=('6CA8DC', 'C2ECFF', 'FFFFFF'), pano=('2E9AD8', '7CE8FF', 'F0FFFF'), escuro=('0C1030', '1A2050', '303C80'), linha='080A28'),
    dict(roupa=('17465A', '2A7C92', '62BCC4'), forro=('6A2A1C', 'A8482A', 'DC7A44'), metal=('8A5220', 'D9962E', 'FFDE7E'), cabelo=('161A30', '2C3458', '5468A0'), pano=('C2701A', 'F7B030', 'FFE48C'), escuro=('43303A', '6E5254', '9C7C70'), linha='0C1220'),      # 3 = antes de evoluir
]


class Boneco(Pose):
    def __init__(s, v, t, corre, tiro):
        s.q = Tela(64, 64) if v < 3 else Tela(40, 40, .62, -.6, .6); s.c = RAVI[v]; s.w = t * TAU; s.k = 3 if corre else 0; s.L = (1 if v else .5) if corre else 0; s.tiro, s.forte = tiro, False
        s.b = (-abs(math.sin(s.w)) * 1.6 if corre else math.sin(s.w) * .8) if v in (0, 3) else 1 + math.sin(s.w) * (1 if v == 1 else .8)
        if v in (0, 3): s.L *= .7
    def placa(s, pts, tons, luz=1.2, sombra=1.6, solto=False):
        """no corpo pequeno a linha entre as pecas e mais fina, senao come a cor"""
        if s.q.w > 40: return super().placa(pts, tons, luz, sombra, solto)
        p = pts if solto else s.pp(pts); m = s.q.mascara(p); g = m.copy()
        for i in range(8): g |= desloca(m, round(4 * math.sin(i * TAU / 8)), round(4 * math.cos(i * TAU / 8)))
        s.q.pinta(g, s.c['linha']); return s.q.forma(p, tons, luz, sombra)
    def luz(s, x, y, r, forte=1.0):
        """vidro aceso: borda ambar, miolo quase branco"""
        x, y = s.p(x, y); s.placa(disco(x, y, r), (LUZ[0], LUZ[1], LUZ[1]), 0, 1, solto=True); s.q.pinta(s.q.mascara(disco(x, y, r * .55 * forte)), LUZ[2])


def rosto(z, olho='FFC83C'):
    m = z.q.forma(curva(z.pp([(28.6, 15), (35, 13), (41.2, 15.4), (41.6, 21), (39.6, 25.4), (36.6, 27.6), (32.4, 25.8), (29, 21.6)])), PELE, 0, 0)
    z.cor([(27, 12), (31.4, 12), (32.4, 22), (36, 28.4), (27, 29)], PELE[0], m); z.cor([(38.6, 21.4), (43, 20), (43, 25), (39.4, 24.6)], PELE[2], m)


def topete(z, e=0.0):
    """cabelo curto dos lados e um topete que quebra para a frente, como onda"""
    H = z.c['cabelo']; s = z.onda(.5) * .5
    z.q.forma(z.pp([(30.6, 24), (28, 22), (26.4, 17), (27.6, 11.6 - e), (31.4, 7 - e + s), (37, 4.6 - e + s), (43.6, 5.6 - e + s), (47.2, 9.6 - e * .5 + s), (45.6, 9.4), (46, 13.4 + s), (42.6, 11.4), (41.4, 14.6), (38.4, 12.8), (35.4, 16), (33.4, 14.8), (32.4, 19), (31.2, 18.6)]), H, 1.5, 2.4)
    z.q.pinta(z.q.mascara(fita(z.pp([(30.6, 11.4 - e), (35.4, 7.6 - e + s), (42.4, 8.4 - e + s)]), .4, .6, 1.6)), H[2])


def pernas(z, corre, tons, bota):
    """passo de verdade: pe de tras no escuro"""
    w = z.w; c = z.c
    for f, frente in ((w + math.pi, False), (w, True)):
        x, y = (33 + 7.4 * math.cos(f), 56.5 - max(0, 5 * math.sin(f))) if corre else (28.6 if frente else 38.6, 56.5)
        a = tons if frente else (tons[0], tons[0], tons[1]); b = bota if frente else (bota[0], bota[0], bota[1])
        z.placa(fita([z.p(33, 40), ((33 + x) / 2 + 2.2, 47.6 + z.b * .5), (x, y - 2)], 6.4, 4.6), a, 1.1, 0, solto=True)
        z.placa([(x - 2.8, y - 6), (x + 2.2, y - 6), (x + 2.4, y - 2.6), (x + 5.4, y - 1.4), (x + 5.4, y + .6), (x - 2.8, y + .6)], b, .9, 1.2, solto=True)


def ravi(z, corre):
    """antes de evoluir: casaco comprido petroleo, cachecol cor de lampiao e uma lanterna de farol nas costas"""
    c = z.c; R, F, M, S, X = c['roupa'], c['forro'], c['metal'], c['pano'], c['escuro']; k, o, T = z.k, z.onda, z.tiro
    # mochila: a sala da luz de um farol, com teto, vidro e base
    z.placa(z.pp([(9, 22), (24, 22), (24, 38), (9, 38)]), (LUZ[0], LUZ[1], LUZ[1]), 0, 2.4, solto=True); z.cor([(13, 24.4), (19, 24.4), (19, 36), (13, 36)], LUZ[2])
    z.placa([(6.6, 37), (25, 37), (23.6, 42), (8.4, 42)], M, 1.6, 1.6); z.placa([(5.6, 23), (16.4, 11.6), (26.6, 23)], F, 1.8, 2.4)
    # casaco: aba de tras que abre ao correr
    z.placa(curva(z.pp([(27, 36), (39, 36), (40.6, 43), (39 - k * .4, 49 + o(.4)), (34 - k, 47), (27 - 2 * k, 52 + o(1) * 1.4), (21 - 2 * k, 48 + o(1.4)), (24 - k, 42)])), (R[0], R[0], R[1]), 1.2, 0, solto=True)
    z.tubo([(40, 32), (45, 35.4), (48.4, 33 - 2 * T)], 5, 4, (R[0], R[0], R[1])); z.placa(disco(*z.p(50, 32 - 2 * T), 2.4), X, .8, .8, solto=True)      # braco de tras
    pernas(z, corre, X, (F[0], F[1], F[2]))
    z.placa(curva(z.pp([(26.6, 29.4), (33, 28), (41, 29), (41.4, 34), (39.6, 39), (41, 46.6 + o(.3) * .6), (37, 45), (35, 42), (32.6, 49), (27 - k * .5, 51 + o(.7)), (23 - k * .7, 49), (26.4, 38)])), R, 1.4, 2.4, solto=True)
    z.cor([(34, 29), (38.6, 29), (37, 38), (34.6, 38)], 'EADFC8'); z.cor([(34, 29), (35.4, 29), (35.4, 38), (34.6, 38)], 'B8A48C')                                                                              # camisa
    z.cor([(27.4, 38), (40, 37.6), (39.8, 40.6), (27.6, 41)], F[0]); z.cor([(34.6, 37.6), (38.4, 37.6), (38.4, 41), (34.6, 41)], M[1])
    z.tubo([(27.4, 31.6), (23.4, 37), (27, 41.4)], 5.8, 4.6, R); z.placa(disco(*z.p(28.4, 42.6), 2.5), X, .8, 1, solto=True)
    # cachecol com as pontas ao vento
    rosto(z); z.placa(curva(z.pp([(28, 26), (33, 27.6), (40.6, 25.8), (42.6, 28.4), (39.6, 31.8), (33, 32.6), (27.4, 30.6)])), S, 1.2, 1.6, solto=True)
    z.placa(fita(z.pp([(38.6, 30), (39.6, 35), (38.4 - k, 40 + o(.6))]), 4.4, 3.6), S, 1, 1.6, solto=True); topete(z)


def fundo(v, t):
    q = Tela(64, 64); s = math.sin(t * TAU); L = RAVI[v]['linha']
    if v == 0:                                     # dois feixes de farol saindo de tras
        for g, w in ((-.42 + .1 * s, .17), (math.pi + .42 - .1 * s, .17)):
            for f, cor in ((1, '7A3A14'), (.55, 'C87A24')): q.pinta(q.mascara([(32, 14), (32 + 46 * math.cos(g - w * f), 14 + 46 * math.sin(g - w * f)), (32 + 46 * math.cos(g + w * f), 14 + 46 * math.sin(g + w * f))]), cor)
    elif v == 1:                                   # quatro asas de vitral: caixilho de latao e vidro em gomos
        for l in (-1, 1):
            for a, C_, w, f in ((.5, 22, 5.4, .8), (-.5, 30, 7, 0)):
                a += .16 * math.sin(t * TAU * 2 + f); ox, oy = 31 + l * 2, 30; ca, sa = math.cos(a), math.sin(a); P = lambda u, n: (ox + l * (u * C_ * ca - n * sa), oy + u * C_ * sa + n * ca)
                borda = [P(0, 0), P(.3, -w * .62), P(.75, -w), P(1, -w * .35), P(.94, w * .5), P(.6, w * .9), P(.2, w * .4)]; dentro = [P(.1, 0), P(.33, -w * .42), P(.74, -w * .74), P(.92, -w * .25), P(.87, w * .32), P(.58, w * .62), P(.24, w * .24)]
                m = q.mascara(curva(borda)); g = m.copy()
                for i in range(8): g |= desloca(m, round(6 * math.sin(i * TAU / 8)), round(6 * math.cos(i * TAU / 8)))
                q.pinta(g, L); q.pinta(m, 'B0902A'); d = q.mascara(curva(dentro)); q.pinta(d, '3E8C4C'); q.pinta(d & q.mascara([P(.42, -w), P(.7, -w * 1.1), P(.62, w), P(.36, w)]), '7CC850'); q.pinta(d & q.mascara([P(.76, -w * 1.1), P(1.1, -w), P(1.1, w), P(.7, w)]), 'C8EC6A')
                for u in (.38, .7): q.pinta(m & q.mascara(fita([P(u, -w * 1.1), P(u - .06, w * 1.1)], 1.1, 1.1)), 'B0902A')
    else:                                          # transferidor de luz: aro com marcas e uma agulha
        R = 25; cx, cy = 32, 25
        q.pinta(q.mascara(disco(cx, cy, R + 1.4)) & ~q.mascara(disco(cx, cy, R - 2.6)), L); q.pinta(q.mascara(disco(cx, cy, R + .4)) & ~q.mascara(disco(cx, cy, R - 1.4)), '4E86EC')
        for i in range(16):
            z = i * TAU / 16; g = 6.4 if i % 4 == 0 else 3.6; q.pinta(q.mascara(fita([(cx + (R - .4) * math.cos(z), cy + (R - .4) * math.sin(z)), (cx + (R - g) * math.cos(z), cy + (R - g) * math.sin(z))], 1.5, 1.5)), '7CE8FF' if i % 4 == 0 else '2E62C8')
        for i in range(3): z = t * TAU / 3 + i * TAU / 3 - math.pi / 2; q.pinta(q.mascara(estrela(cx + R * math.cos(z), cy + R * math.sin(z), 4.6, .36)), 'F0FFFF')
    return q.reduz().limpa()


def colosso(z, corre):
    """um farol inteiro vestido: torre listrada nos ombros, lente no peito e a sala da luz virou capacete aberto"""
    c = z.c; R, F, M, X = c['roupa'], c['forro'], c['metal'], c['escuro']; o, T = z.onda, z.tiro; w = z.w
    def torre(x, y, l, a, topo=True):
        """torrinha listrada de vermelho e creme, com luz em cima"""
        n = 2; h = a / n
        for i in range(n): z.placa([(x - l * (.5 + .06 * i), y + h * i), (x + l * (.5 + .06 * i), y + h * i), (x + l * (.56 + .06 * i), y + h * (i + 1)), (x - l * (.56 + .06 * i), y + h * (i + 1))], F if i % 2 == 0 else R, 1, 1.6)
        z.placa([(x - l * .36, y - 5), (x + l * .36, y - 5), (x + l * .36, y), (x - l * .36, y)], (LUZ[0], LUZ[1], LUZ[2]), .8, 1); z.placa([(x - l * .62, y - 4.6), (x, y - 9.4), (x + l * .62, y - 4.6)], M, 1, 1.2)
    # braco de tras
    z.tubo([(45, 32), (50.6, 38), (51.6, 42 - 3 * T)], 7, 6.6, (X[0], X[0], X[1])); z.placa(curva(z.pp([(47, 41 - 4 * T), (54, 39 - 4 * T), (59.6, 42 - 4 * T), (59.6, 49 - 4 * T), (54, 52 - 4 * T), (47.6, 49 - 4 * T)])), (M[0], M[0], M[1]), 1.4, 1.6, solto=True)
    # pernas: dois pilares
    for f, frente in ((w + math.pi, False), (w, True)):
        x, y = (32 + 8 * math.cos(f), 60 - max(0, 5 * math.sin(f))) if corre else (24.4 if frente else 40.6, 60)
        a, b, m = (R, F, M) if frente else ((R[0], R[0], R[1]), (F[0], F[0], F[1]), (M[0], M[0], M[1]))
        z.placa(fita([z.p(31 if frente else 36, 41), (x, y - 11)], 8, 8), X, 1, 1, solto=True)
        z.placa([(x - 5, y - 13), (x + 5, y - 13), (x + 6, y - 4.4), (x - 6, y - 4.4)], a, 1.4, 2.6, solto=True); z.q.pinta(z.q.mascara([(x - 5.5, y - 10), (x + 5.4, y - 10), (x + 5.8, y - 7.4), (x - 5.8, y - 7.4)]), b[1]); z.placa([(x - 7, y - 4.4), (x + 7.4, y - 4.4), (x + 8.4, y), (x - 7, y)], m, 1.2, 1.6, solto=True)
    # tronco
    z.placa(curva(z.pp([(19, 30), (26, 26.4), (38, 26.4), (46.6, 30), (46, 38), (41, 44.6), (25, 44.6), (19.6, 38)])), R, 1.8, 3.2, solto=True)
    z.placa([(23.4, 40.4), (43, 40.4), (41, 46), (25.6, 46)], F, 1.2, 1.6)
    z.placa(disco(*z.p(34, 34.6), 7.4), M, 1.4, 1.8, solto=True); z.luz(34, 34.6, 5.2, 1 + .12 * o(0) + .5 * T)
    for a in range(8): x, y = z.p(34 + 6.4 * math.cos(a * TAU / 8 + .39), 34.6 + 6.4 * math.sin(a * TAU / 8 + .39)); z.q.pinta(z.q.mascara(disco(x, y, .7)), M[0])
    # cabeca dentro da sala da luz
    z.placa([(25.4, 9), (43.6, 9), (44.6, 27), (24.6, 27)], (LUZ[0], LUZ[0], LUZ[1]), 1, 0); z.cor([(27, 10), (31, 10), (29, 26), (26.4, 26)], 'FFB637')
    rosto(z); z.q.forma(z.pp([(30.6, 24), (28, 21), (28, 13), (33, 10), (43, 10), (43.4, 15.6), (40, 13.6), (37, 16.4), (34, 14.8), (32.6, 19)]), c['cabelo'], 1, 2)
    z.placa([(23, 25.4), (46.4, 25.4), (47.4, 30), (22, 30)], M, 1.2, 1.6)
    for x in (24.8, 45): z.placa([(x - 1, 10), (x + 1, 10), (x + 1, 26), (x - 1, 26)], M, .6, .6)
    z.placa([(21.4, 11), (27, 6), (34.6, 3.4), (42, 6), (48, 11)], F, 1.6, 2.6); z.placa([(21, 9.8), (48.4, 9.8), (48.4, 12.4), (21, 12.4)], M, .9, .9)
    torre(51, 24.6, 9.4, 9)
    # braco da frente, punho enorme com listra
    z.tubo([(18.6, 33), (13.4, 39), (13.6, 42)], 7.4, 7, X); z.placa(curva(z.pp([(5, 43), (10, 39), (17.6, 40), (20.6, 45), (19, 51.4), (12, 54), (5.6, 50.6)])), M, 1.8, 2.8, solto=True)
    for x in (9.4, 13.4): z.q.pinta(z.q.mascara(fita(z.pp([(x, 48), (x + .4, 53)]), .9, .9)), M[0])
    torre(14.6, 24.6, 11.6, 10.4)


def vagalume(z, corre):
    """traje leve de vidro e latao: capuz com antenas, visor aceso e a lanterna do vaga-lume na ponta das costas"""
    c = z.c; R, F, M, S, X = c['roupa'], c['forro'], c['metal'], c['pano'], c['escuro']; o, T, k = z.onda, z.tiro, z.k
    # abdomen de lanterna, em gomos
    for i, (x, y, r) in enumerate(((27, 41, 5), (22.6 - k * .4, 46 + o(.3) * .5, 5), (18 - k * .8, 50.6 + o(.6) * .8, 4.4), (14 - k * 1.2, 54.4 + o(.9), 3.2))):
        z.placa(disco(*z.p(x, y), r), F if i == 0 else (S[0], S[1], S[2]), 1, 1.6, solto=True)
        if i: z.q.pinta(z.q.mascara(disco(*z.p(x + .6, y - .4), r * .45)), 'FFFFE0')
    z.tubo([(41, 31.6), (46.6, 34.4), (50.4, 30.6 - 2 * T)], 4.6, 3.4, (R[0], R[0], R[1])); z.placa(z.pp([(47, 36), (53, 30 - 2 * T), (53.4, 33.6 - 2 * T), (49.4, 38)]), M, .8, 1, solto=True); z.placa(disco(*z.p(52.4, 28.8 - 2 * T), 2), X, .8, .8, solto=True)
    # pernas soltas no ar
    z.tubo([(33, 41), (31, 47), (27.4 - k * .4, 52.6)], 5, 2.8, (R[0], R[0], R[1])); z.tubo([(28.8, 51), (25.6 - k * .4, 57)], 4, 1.4, (M[0], M[0], M[1]))
    z.tubo([(37, 41), (41.6, 45.6), (39.6 - k * .4, 51.4)], 5.8, 3.4, R); z.tubo([(40.8, 48.6), (38 - k * .5, 57.4)], 4.8, 1.6, M); z.placa(disco(*z.p(41.4, 45.6), 2.2), M, .8, 1, solto=True)
    # tronco fino com couraca
    z.placa(curva(z.pp([(28, 28.6), (35, 27.4), (42, 29), (41.6, 34), (38.6, 39), (39.4, 42.6), (34, 44), (30, 42.4), (30.4, 38), (28, 33.6)])), R, 1.4, 2.2, solto=True)
    z.placa(curva(z.pp([(30.4, 30), (36, 29), (41, 30.4), (40, 35), (36.6, 38), (32.4, 35.4)])), M, 1.2, 1.8, solto=True); z.q.pinta(z.q.mascara(estrela(*z.p(36.2, 33), 3.8, .4)), 'FFFFE0')
    z.placa([(29.6, 39.4), (39.6, 39.2), (39.6, 41.8), (29.8, 42.2)], M, .8, .8)
    z.tubo([(28.4, 31.4), (23.4, 36), (26.6, 41)], 5, 3.8, R); z.placa(z.pp([(21.4, 35), (25, 35), (29, 41.6), (25.6, 43.4)]), M, .9, 1.2, solto=True); z.placa(disco(*z.p(28.4, 43), 2.1), X, .8, .8, solto=True)
    for p in ([(29.6, 28), (21, 27), (17.4, 31), (24, 33.4), (30, 32)], [(40, 28.6), (46, 27.6), (48.6, 30.6), (44, 32.4), (40.6, 31.6)]): z.placa(curva(z.pp(p)), M, 1.2, 1.6, solto=True)
    # cabeca: rosto a mostra, capuz com viseira levantada e antenas de luz
    rosto(z); s = o(.4) * .7
    for a, b, e in (((33, 9), (28, 2.4), (19.6 - k, 1.6 + s)), ((38, 8.4), (40.6, 1.8), (48.6 - k, .8 - s))): z.placa(fita(z.pp([a, b, e]), 2, 1.1), M, .5, .5, solto=True); z.placa(disco(*z.p(*e), 2.2), S, .8, .8, solto=True)
    z.placa(curva(z.pp([(31.4, 27.6), (27.4, 23.4), (26, 16.6), (28.6, 10), (34.6, 7), (41, 8.4), (44.6, 13), (41.6, 14.6), (36, 14.4), (33, 17), (32.6, 22)])), R, 1.5, 2.6, solto=True)
    z.placa(curva(z.pp([(31, 14.4), (37, 11), (44.6, 11.6), (45, 14.4), (38, 14.8), (32.4, 17.6)])), S, .9, 1.2, solto=True)
    z.placa([(29, 26.4), (35, 28.6), (41, 26.6), (41.4, 29.6), (35, 31.6), (29, 29.6)], F, .8, 1)


def arquiteto(z, corre):
    """manto de planta tecnica: linhas brancas no pano azul, cabelo de raio e um compasso de luz aberto na mao"""
    c = z.c; R, F, M, S, H = c['roupa'], c['forro'], c['metal'], c['pano'], c['cabelo']; o, T, k = z.onda, z.tiro, z.k
    z.placa(curva(z.pp([(25, 29), (42, 29), (46, 40), (47 - k, 52 + o(0)), (40 - k, 56 + o(.4)), (33 - 1.4 * k, 60 + o(.8) * 1.4), (24 - 2 * k, 57 + o(1.2) * 1.6), (17 - 2 * k, 59 + o(1.6) * 1.6), (17 - k, 48), (21, 37)])), F, 1.4, 0, solto=True)
    for x0, y0, dx, dy, g, f in ((29, 13, -15, 1, 6, .3), (28, 18, -17, 8, 5.4, 1), (30, 9, -11, -7, 5.4, 1.7)): z.placa(fita(z.pp([(x0 + 2, y0), (x0 + dx * .45, y0 + dy * .3 + o(f)), (x0 + dx - k, y0 + dy - o(f) * 1.5)]), g, .4, g), H, 1, 1.6, solto=True)
    z.tubo([(41, 32), (47, 36), (50.6, 31 - 2 * T)], 5.4, 5.8, (R[0], R[0], R[1])); z.placa(disco(*z.p(51.6, 28.6 - 2 * T), 2.2), PELE, .8, .8, solto=True)
    # tunica com barra e linhas de planta
    m = z.placa(curva(z.pp([(28, 29), (41, 29), (40.4, 37), (43 - k * .3, 46), (43 - k * .8, 54 + o(.2)), (37 - k, 57 + o(.6) * .8), (32 - k * 1.2, 54.6), (27 - k * 1.4, 57.6 + o(1) * .8), (24.6 - k, 47), (28.4, 38)])), R, 1.4, 2.4, solto=True)
    P = lambda l, w=1: z.q.pinta(m & z.q.mascara(fita(z.pp(l), w, w)), 'BFE4FF')
    P([(20, 51.4), (33 - k * .5, 52.6), (46, 50)]); P([(37, 41), (38.4 - k * .4, 47), (38 - k * .7, 58)]); P([(30, 41), (28 - k * .5, 48), (27.6 - k, 58)])
    z.placa([(28.4, 37), (40.6, 37), (40.4, 40.4), (28.6, 40.4)], M, .9, 1.1); z.placa([(33.4, 36), (37, 36), (37, 41.4), (33.4, 41.4)], S, .8, 1)
    z.cor([(32, 28), (39.6, 28), (36, 36)], 'EAF6FF'); z.cor([(32, 28), (39.6, 28), (38.6, 30.6), (33, 30.6)], 'A0BCE0')
    z.placa(curva(z.pp([(29, 30), (23.4, 34), (19.4, 41), (21.4, 47 + o(.4)), (26, 43), (30.6, 41), (32, 36)])), R, 1.3, 2.2, solto=True); z.q.pinta(z.q.mascara(fita(z.pp([(20.4, 43), (23, 45 + o(.4) * .6), (26.4, 41.4)]), 1.1, 1.1)), 'BFE4FF'); z.placa(disco(*z.p(24, 45.6 + o(.4) * .5), 2), PELE, .8, .8, solto=True)
    z.placa(z.pp([(32, 33.6), (22, 33), (15.4, 26), (24, 27.4), (32.4, 27.4)]), M, 1.2, 1.8, solto=True); z.placa(z.pp([(38.6, 32.4), (45, 32), (52, 25), (44, 27), (38.6, 27.6)]), M, 1, 1.4, solto=True)      # ombreiras em esquadro
    rosto(z); s = o(.5) * .5
    z.placa(z.pp([(30.6, 24), (27, 21), (26, 16), (22, 11 + s), (27.4, 10.6), (26.4, 4 + s), (31.6, 7), (35, .6 + s), (37.6, 5.4), (43.6, 1.6 + s), (42.6, 7.4), (48, 8 + s), (44, 11.4), (44, 15), (40, 12.6), (37.6, 16), (35.4, 13.4), (33.4, 18)]), H, 1.4, 2.2, solto=True)
    # compasso de luz na mao erguida
    x, y = z.p(52, 24 - 2 * T); a = .42 + .12 * o(0)
    for l in (-1, 1): z.placa(fita([(x, y - 14), (x + l * 11 * math.sin(a), y - 14 + 13 * math.cos(a))], 2.6, .8), S if l < 0 else M, .7, .8, solto=True)
    z.placa(disco(x, y - 14.6, 2.4), M, .8, .8, solto=True)


def olhos(z, v):
    c = z.c['linha']
    if v == 3:
        n = z.q.reduz().limpa(); x, y = (round(u) for u in z.q.ponto(*z.p(35, 19.4))); n.carimba(x - 1, y - 1, ['ss.ss', '.o..o', '.o..o'], {'s': '161A30', 'o': '3A1420'}); n.contorno(c); return n
    t = {'s': '161A30', 'e': ('3A1420', 'E8FF6A', '7CE8FF')[v], 'o': 'FFFFFF', 'b': PELE[0]}
    return z.fim([(33, 18, ['ss.. ss', '.eo..eo', '.ee..ee', '.......', '...bbb.'], t)])


def quadro(v, t, corre=False, tiro=0):
    z = Boneco(v, t, corre, tiro); (colosso, vagalume, arquiteto, ravi)[v](z, corre); m = olhos(z, v)
    if v == 3: return m.imagem()
    i = fundo(v, t).contorno(z.c['linha']).imagem() if v == 2 else fundo(v, t).imagem(); i.alpha_composite(m.imagem()); return i


def corpo(v):
    g = 64 if v < 3 else 40; s = Image.new('RGBA', (g * 6, g * 3))
    for k in range(4): s.paste(quadro(v, k / 4), (k * g, 0))
    for k in range(6): s.paste(quadro(v, k / 6, True), (k * g, g))
    s.paste(quadro(v, .25, tiro=1), (0, 2 * g)); n = 'hero' + ('' if v == 3 else f'-{v}'); confere(s.crop((0, 0, g, g)), n); s.save(D / (n + '.png'))


# ------------------------------------------------------------------ torretas e efeitos (fx.png: quadros de 96x96, 32 px = 1 metro)
N = 96
PLANTA = ('1B4F86', '3FA0E0', 'A8E4FF', 'FFFFFF')              # tinta da planta tecnica
ENERGIA = {-1: ('9A3F0C', 'FFB01F', 'FFE870', 'FFFFFF'), 0: ('8A1E12', 'FF6A1F', 'FFC23D', 'FFF6D0'), 1: ('2E6A12', '9ADE2A', 'E4FF7A', 'FFFFFF'), 2: ('1C2A9A', '3E8CFF', '9CECFF', 'FFFFFF')}
CHAO = 15                                                       # altura do chao no quadro (y para baixo)
def polar(r, z, x=0, y=0): return x + r * math.cos(z), y + r * math.sin(z)


class Fx(Tela):
    def __init__(s, linha='0C1220'): super().__init__(N, N, 1, N / 2, N / 2); s.linha = linha
    def p(s, pts, h): s.pinta(s.mascara(pts), h)
    def fio(s, pts, w, h, w1=None): s.p(fita(pts, w, w if w1 is None else w1), h)
    def peca(s, pts, tons, luz=1.2, sombra=1.8, w=8):
        m = s.mascara(pts); g = m.copy()
        for i in range(12): g |= desloca(m, round(w * math.sin(i * TAU / 12)), round(w * math.cos(i * TAU / 12)))
        s.pinta(g, s.linha); s.forma(pts, tons, luz, sombra); return m
    def arco(s, x, y, rx, ry, a, b, w, h): s.fio([(x + rx * math.cos(a + (b - a) * u / 12), y + ry * math.sin(a + (b - a) * u / 12)) for u in range(13)], w, h)
    def aro(s, r, w, h, x=0, y=0, k=1.0):
        if r > .5: s.pinta(s.mascara(disco(x, y, r, r * k)) & ~s.mascara(disco(x, y, max(.1, r - w), max(.1, (r - w) * k))), h)
    def astro(s, x, y, r, c, g=0.0):
        if r > 1: s.p(estrela(x, y, r, .32, 4, g), c[2]); s.p(estrela(x, y, r * .55, .4, 4, g), c[3])
    def fim(s): return np.array(s.reduz().limpa().imagem())


def planta(q, t, r=17, ate=1.0, cor=PLANTA):
    """desenho tecnico no chao: circulo, marcas de medida e cruz de centro; ate = quanto ja foi riscado"""
    q.arco(0, CHAO, r, r * .42, -math.pi / 2, -math.pi / 2 + TAU * ate, 1.5, cor[1])
    if ate >= 1:
        for i in range(8): z = i * TAU / 8 + t * TAU / 8; q.fio([(r * 1.02 * math.cos(z), CHAO + r * .43 * math.sin(z)), (r * 1.26 * math.cos(z), CHAO + r * .53 * math.sin(z))], 1.4, cor[2 if i % 2 else 1])


def materiais(v):
    c = RAVI[v if v >= 0 else 3]; corpo = {1: ('1F6448', '46A468', 'A4E488'), 2: ('2448B4', '4E86EC', 'A8D0FF')}.get(v, c['roupa'])      # peca pequena pede cor mais clara que a roupa
    return corpo, c['forro'], c['metal'], c['escuro'], c['linha']


def suporte(q, v, t, larg=1.0):
    """o que segura a torreta: tripe, base de farol, asas ou ima"""
    R, F, M, X, L = materiais(v)
    if v == -1:
        for a, tom in ((-1, (M[0], M[0], M[1])), (1, (M[0], M[0], M[1])), (0, M)):
            x = a * 11 * larg; y = CHAO + (3.6 if a == 0 else -1); q.peca(fita([(a * 2.4, 2), (x * .72, 7), (x, y)], 3.4, 2.4), tom, .7, .8); q.peca(disco(x, y, 2.6, 1.7), tom, .6, .6)
    elif v == 0:
        q.peca([(-13 * larg, 9), (13 * larg, 9), (15 * larg, CHAO + 4), (-15 * larg, CHAO + 4)], M, 1.4, 2); q.peca([(-10.6 * larg, 1), (10.6 * larg, 1), (12.4 * larg, 9), (-12.4 * larg, 9)], R, 1.4, 3); q.peca([(-11.4 * larg, 4), (11.4 * larg, 4), (11.8 * larg, 7), (-11.8 * larg, 7)], F, .8, 1.6, 0)
    elif v == 1:
        b = math.sin(t * TAU * 2)
        for l in (-1, 1):
            for a, C_, w in ((-.62 + .34 * b, 19, 5), (.12 - .3 * b, 14, 4)):
                P = lambda u, n: (l * (6 + u * C_ * math.cos(a) - n * math.sin(a)), -4 + u * C_ * math.sin(a) + n * math.cos(a))
                q.peca(curva([P(0, 0), P(.4, -w * .8), P(.85, -w), P(1, 0), P(.8, w * .8), P(.4, w * .6)]), ('B0902A',) * 3, 0, 0, 6); q.p(curva([P(.14, 0), P(.42, -w * .5), P(.82, -w * .62), P(.9, 0), P(.76, w * .5), P(.42, w * .34)]), 'C8EC6A'); q.p([P(.14, 0), P(.5, -w * .4), P(.5, w * .3)], '7CC850')
    else:
        q.peca([(-7 * larg, 3), (7 * larg, 3), (3, 9), (-3, 9)], M, 1, 1.4)
        for i in range(2): q.arco(0, CHAO - 4 + i * 5, 9 - 3 * i, 3 - i * .7, 0, TAU, 1.7, ENERGIA[2][1 + (i + int(t * 4)) % 2])


def agulheira(v, a, tiro, t):
    """esfera com dois canos finos que apontam para o alvo"""
    R, F, M, X, L = materiais(v); E = ENERGIA[v]; q = Fx(L); g = 1.28 if v == 0 else 1; y0 = -5 if v != 0 else -10
    if v != 1: planta(q, t, 20 if v == 0 else 17)
    suporte(q, v, t); dx, dy = math.cos(a), -math.sin(a); nx, ny = -dy, dx; rec = 3.4 * tiro
    def cano(n, tom):
        P = lambda u, w: (dx * u + nx * (n + w), y0 + dy * u + ny * (n + w))
        q.peca([P(4 * g - rec, -1.7 * g), P(17 * g - rec, -1.3 * g), P(17 * g - rec, 1.3 * g), P(4 * g - rec, 1.7 * g)], tom, .7, .8); q.peca([P(16 * g - rec, -2.1 * g), P(19 * g - rec, -2.1 * g), P(19 * g - rec, 2.1 * g), P(16 * g - rec, 2.1 * g)], (E[0], E[1], E[2]), .6, .6)
        if tiro: x, y = P(23 * g, 0); q.astro(x, y, 7 * tiro * g, E)
    if a > .2: cano(-3.2 * g, (X[0], X[1], X[2])); cano(3.2 * g, (X[0], X[1], X[2]))
    else: cano(-3.2 * g, (X[0], X[0], X[1]))
    q.peca(disco(-rec * .3 * dx, y0, 8.4 * g), R, 1.8, 3.2); q.peca(curva([(-8.6 * g, y0 - 1), (-6 * g, y0 - 7 * g), (0, y0 - 9.4 * g), (6 * g, y0 - 7 * g), (8.6 * g, y0 - 1), (0, y0 - 3.4 * g)]), F, 1.4, 1.8)
    if a <= .2: cano(3.2 * g, (X[0], X[1], X[2]))
    x, y = 3.4 * dx * g, y0 + 2.2 * g + 2.4 * dy * g; q.peca(disco(x, y, 3.2 * g), (E[0], E[1], E[2]), .8, .8, 6); q.p(disco(x + .5, y - .5, 1.3 * g), E[3])
    q.peca(disco(0, y0 - 9.6 * g, 1.8 * g), M, .7, .7); return q.fim()


def morteiro(v, fase, t):
    """panela larga com um cano curto e gordo virado para cima; fase: 0 parado, 1 a 4 atirando"""
    R, F, M, X, L = materiais(v); E = ENERGIA[v]; q = Fx(L); g = 1.28 if v == 0 else 1; y0 = 0 if v != 0 else -4; ap = (0, 3.4, 1.6, -.8, 0)[fase]
    if v != 1: planta(q, t, 21 if v == 0 else 18)
    suporte(q, v, t, 1.12); a = -1.12; dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx; P = lambda u, w: (dx * (u * g - ap) + nx * w * g, y0 + dy * (u * g - ap) + ny * w * g)
    q.peca([P(0, -6.4), P(16, -5.8), P(16, 5.8), P(0, 6.4)], (X[0], X[1], X[2]), 1.4, 3); q.peca([P(5, -6.8), P(8.4, -6.6), P(8.4, 6.6), P(5, 6.8)], M, 1, 1.4, 5)
    q.peca([P(14.6, -7.4), P(18.6, -7.4), P(18.6, 7.4), P(14.6, 7.4)], M, 1.2, 1.8); x, y = P(18.6, 0); q.p([P(18.8, -5), P(17.4, -2), P(17.4, 2), P(18.8, 5), P(20, 2), P(20, -2)], E[1] if fase in (1, 2) else '1A1018')
    q.peca(curva([(-13 * g, y0 - 2), (-7 * g, y0 - 5 * g), (7 * g, y0 - 5 * g), (13 * g, y0 - 2), (11 * g, y0 + 6 * g), (0, y0 + 8.4 * g), (-11 * g, y0 + 6 * g)]), R, 1.8, 3.4)
    q.peca([(-12.6 * g, y0 - 1), (12.6 * g, y0 - 1), (12 * g, y0 + 2.4 * g), (-12 * g, y0 + 2.4 * g)], F, .9, 1.2, 5)
    q.peca(disco(0, y0 + 1, 3.6 * g), M, .9, 1); q.p(disco(0, y0 + 1, 2 * g), E[1 + (fase > 0 or t % .5 < .25)])
    if fase in (1, 2):
        for i in range(6): z = a + (i - 2.5) * .36; r = 9 + 5 * fase; q.p(fita([(x + 4 * math.cos(z), y + 4 * math.sin(z)), (x + r * math.cos(z), y + r * math.sin(z))], 3.4 / fase, .5), E[2 if i % 2 else 1])
        q.astro(x + dx * 3, y + dy * 3, 10 - 3 * fase, E)
    elif fase: [q.p(disco(x + dx * 5 * fase + (i - 1) * 5, y - 4 * fase + i % 2 * 3, 4.6 - fase), 'B8B4C4' if i % 2 else '8C88A0') for i in range(3)]
    return q.fim()


def farol(v, z, t):
    """torre fina com a sala da luz em cima; z = para onde a luz aponta agora"""
    R, F, M, X, L = materiais(v); E = ENERGIA[v]; q = Fx(L); g = 1.2 if v == 0 else 1; y1 = 4; y0 = -15 * g
    if v != 1: planta(q, t, 20 if v == 0 else 17)
    suporte(q, v, t, .9); W = lambda y: (4 + 2.6 * (y - y0) / (y1 - y0)) * g
    q.peca([(-W(y0), y0), (W(y0), y0), (W(y1), y1), (-W(y1), y1)], R, 1.4, 2.6)
    for i in (0, 1): a, b = y0 + (y1 - y0) * (.2 + .42 * i), y0 + (y1 - y0) * (.42 + .42 * i); q.forma([(-W(a), a), (W(a), a), (W(b), b), (-W(b), b)], F, 1.2, 2)
    q.peca([(-7.6 * g, y0 - 2.4), (7.6 * g, y0 - 2.4), (6 * g, y0 + 1), (-6 * g, y0 + 1)], M, .9, 1.1)
    q.peca([(-5 * g, y0 - 11 * g), (5 * g, y0 - 11 * g), (5 * g, y0 - 2.4), (-5 * g, y0 - 2.4)], (E[0], E[1], E[1]), 0, 1.4)
    if math.sin(z) > -.5: q.p(disco(3 * math.cos(z) * g, y0 - 6.4 * g, (2.2 + 1.2 * max(0, math.sin(z))) * g, 3.6 * g), E[3])
    else: q.p(disco(3 * math.cos(z) * g, y0 - 6.4 * g, 1.6 * g, 3 * g), E[2])
    q.peca([(-7.4 * g, y0 - 10.4 * g), (0, y0 - 17.4 * g), (7.4 * g, y0 - 10.4 * g)], F, 1.4, 1.8); q.peca(disco(0, y0 - 17.6 * g, 1.7), M, .6, .6); return q.fim()


def ergue(im, v):
    """a torreta nasce da planta: o circulo se risca, as linhas sobem e o corpo se enche de baixo para cima"""
    a = im[..., 3] > 0; p = np.pad(a, 1); dentro = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]; cor = im[..., :3].astype(int); g = np.zeros_like(a)
    g[1:] |= np.abs(np.diff(cor, axis=0)).sum(2) > 130; g[:, 1:] |= np.abs(np.diff(cor, axis=1)).sum(2) > 130; borda = a & (~dentro | g)
    ys = np.nonzero(a)[0]; topo, chao = ys.min(), ys.max(); out = []; yy = np.arange(N)[:, None] * np.ones((1, N))
    for k in range(8):
        q = Fx(); planta(q, 0, 17, min(1, (k + 1) / 3)); r = q.fim(); l1 = chao - (chao - topo + 4) * min(1, max(0, (k - .5) / 3.2)); l2 = chao - (chao - topo + 4) * min(1, max(0, (k - 3) / 3.6))
        m = borda & (yy >= l1); r[m] = (*[int(PLANTA[1][i:i + 2], 16) for i in (0, 2, 4)], 255); m = a & (yy >= l2); r[m] = im[m]
        for l, h in ((l1, PLANTA[2]), (l2, PLANTA[3])):                      # linha de luz que vai subindo
            if topo < l < chao - 1: r[int(l), 48 - 15:48 + 15] = (*[int(h[i:i + 2], 16) for i in (0, 2, 4)], 255)
        out.append(r)
    return out


def desmonta(v):
    """volta a ser planta: engrenagens e tracos se soltam para cima"""
    R, F, M, X, L = materiais(v); E = ENERGIA[v]; out = []; rnd = np.random.default_rng(5); ps = [(rnd.uniform(-1, 1), rnd.uniform(.5, 1), rnd.uniform(0, 6)) for _ in range(9)]
    for k in range(6):
        q = Fx(L); t = k / 5; planta(q, t, 17 + 10 * t) if k < 4 else None
        for i, (a, d, z) in enumerate(ps):
            x = a * (8 + 24 * t) ; y = 6 - 46 * d * t + 34 * t * t; r = 5 * (1.1 - t)
            if i % 3 == 0: q.peca([polar(r * (1 if j % 2 else .7), z + j * TAU / 12, x, y) for j in range(12)], M, .8, 1, 6); q.p(disco(x, y, r * .3), L)
            elif i % 3 == 1: q.peca([polar(r, z + t * 3 + j * TAU / 4, x, y) for j in range(4)], R if i % 2 else F, .8, 1, 6)
            else: q.astro(x, y, r * 1.2, PLANTA)
        if k < 2: q.astro(0, -4, 20 - 8 * k, E)
        out.append(q.fim())
    return out


def rebite(v):
    """tiro do compasso: ponta de luz com cauda dupla"""
    E = ENERGIA[v]; out = []
    for k in range(4):
        q = Fx(); b = 2.4 * math.sin(k * TAU / 4)
        q.p(fita([(-26, 0), (-8, 0), (8, 0)], .5, 8), E[0]); q.p(fita([(-20, b), (-6, b * .4), (6, 0)], .5, 5), E[1]); q.p(fita([(-16, -b), (-4, -b * .4), (6, 0)], .5, 2.4), E[2])
        q.p([(4, -5.4), (15, 0), (4, 5.4), (7, 0)], E[0]); q.p([(3, -4), (13, 0), (3, 4), (1, 0)], E[2]); q.p([(4, -1.8), (11, 0), (4, 1.8)], E[3]); out.append(q.fim())
    return out


def capsula(v):
    """a planta enrolada: gira no ar e se abre onde cai"""
    R, F, M, X, L = materiais(v); out = []
    for k in range(8):
        q = Fx(L); z = k * TAU / 8; c, s = math.cos(z), math.sin(z); P = lambda x, y: (x * c - y * s, x * s + y * c)
        q.peca([P(-9, -3.6), P(9, -3.6), P(9, 3.6), P(-9, 3.6)], (PLANTA[0], PLANTA[1], PLANTA[2]), 1.2, 1.8)
        for x in (-9, 9): q.peca([P(x - 1.8, -4.8), P(x + 1.8, -4.8), P(x + 1.8, 4.8), P(x - 1.8, 4.8)], M, .9, 1)
        q.peca([P(-1.8, -4.2), P(1.8, -4.2), P(1.8, 4.2), P(-1.8, 4.2)], F, .8, .8, 5); out.append(q.fim())
    return out


def agulha(v):
    E = ENERGIA[v]; out = []
    for k in range(4): q = Fx(); L = 15 + 3 * (k % 2); q.p(fita([(-L, 0), (-2, 0), (11, 0)], .4, 1, 5.4), E[0]); q.p(fita([(-L * .7, 0), (0, 0), (10, 0)], .4, .8, 3.6), E[1]); q.p(fita([(-L * .3, 0), (3, 0), (9, 0)], .4, .6, 2.2), E[3]); out.append(q.fim())
    return out


def bomba(v):
    """bola de latao com pavio aceso"""
    R, F, M, X, L = materiais(v); E = ENERGIA[v]; out = []
    for k in range(4):
        q = Fx(L); z = k * TAU / 4; q.peca(disco(0, 0, 6.4), (X[0], X[1], X[2]), 1.8, 2.6); q.fio([(-5.8, 1.6 * math.cos(z)), (0, 3 * math.cos(z)), (5.8, 1.6 * math.cos(z))], 2, M[1]); q.p(disco(2, -2, 1.5), 'FFFFFF')
        x, y = polar(9, -2.2 + .3 * math.sin(z)); q.astro(x, y, 6 + 2 * (k % 2), E); out.append(q.fim())
    return out


def explosao(v):
    """clarao, coroa em pontas de compasso e fumaca que se abre"""
    E = ENERGIA[v]; out = []; rnd = np.random.default_rng(9); ps = [(i * TAU / 11 + rnd.uniform(-.2, .2), rnd.uniform(.7, 1.05), rnd.uniform(2.6, 5)) for i in range(11)]
    for k in range(8):
        q = Fx(); t = k / 7; e = 1 - (1 - t) ** 2.6; R = 12 + 33 * e
        if k > 2: [q.p(disco(*polar(R * d * .78, z), r * 2.3 * (1.15 - t)), ('4A4258', '6C647C')[i % 2]) for i, (z, d, r) in enumerate(ps)]
        if k < 6:
            n = 10; w = 1.25 - t
            for f, cor in ((1, E[0]), (.84, E[1]), (.64, E[2]), (.42, E[3])):
                f *= 1 if k < 3 else w; q.p([polar((R if i % 2 == 0 else R * .66) * f, i * TAU / (2 * n) + .15) for i in range(2 * n)], cor)
            if k > 2: q.a[q.mascara(disco(0, 0, R * (t - .2) * 1.1))] = 0
        q.aro(min(46, R * 1.06), 3.4 * (1.1 - t), E[2 if k < 4 else 1])
        for z, d, r in ps[::2]: q.astro(*polar(46 * d * min(1, e * 1.1), z), r * 1.7 * (1.1 - t), E)
        out.append(q.fim())
    return out


def feixe(v):
    """luz do farol: cone que abre para a direita, com faixas correndo por dentro"""
    E = ENERGIA[v]; out = []
    for k in range(4):
        q = Fx(); t = k / 4; W = lambda x, f: (1.6 + 8.4 * (x + 48) / 96) * f
        for f, cor in ((1, E[0]), (.72, E[1]), (.4, E[2]), (.16, E[3])): L = 47 - (1 - f) * 12; q.p([(-48, -W(-48, f)), (L - 20, -W(L - 20, f)), (L - 14, -W(L, f) * .5), (L - 8, -W(L, f) * .66), (L - 6, -W(L, f) * .2), (L, 0), (L - 6, W(L, f) * .2), (L - 8, W(L, f) * .66), (L - 14, W(L, f) * .5), (L - 20, W(L - 20, f)), (-48, W(-48, f))], cor)
        for i in range(3): x = -40 + 62 * ((i / 3 + t / 3) % 1); q.p([(x, -W(x, .86)), (x + 4, -W(x, .86)), (x + 8, 0), (x + 4, W(x, .86)), (x, W(x, .86)), (x + 4, 0)], E[2] if i % 2 == 0 else E[3])
        for i in range(4): x = -30 + 74 * ((i * .27 + t) % 1); q.astro(x, (12 if i % 2 else -12) * (.4 + .6 * (x + 48) / 96), 3.6, E)
        out.append(q.fim())
    return out


def raio(v):
    """descarga entre duas torretas: linha quebrada que muda a cada quadro"""
    E = ENERGIA[2 if v < 0 else v]; out = []
    for k in range(6):
        q = Fx(); rnd = np.random.default_rng(40 + k); w = (5, 7, 6, 5, 3.4, 2)[k]
        def linha(y1, n): return [(-48 + 96 * i / n, 0 if i in (0, n) else rnd.uniform(-1, 1) * y1) for i in range(n + 1)]
        ps = [linha(11, 7)] + ([linha(15, 5)] if k < 4 else [])
        for f, cor in ((1.7, E[0]), (1, E[1]), (.5, E[2] if k > 3 else E[3])):
            for j, p in enumerate(ps):
                for a, b in zip(p, p[1:]): q.p(fita([a, b], w * f * (.55 if j else 1), w * f * (.55 if j else 1)), cor)
        for p in ps[0][1:-1:2]: q.astro(*p, 5.6 - k * .6, E)
        out.append(q.fim())
    return out


def subida(v):
    """evolucao: a planta inteira se desenha no ar, trava e estoura em luz"""
    E = ENERGIA[v]; out = []
    for k in range(8):
        q = Fx(); t = k / 7; e = 1 - (1 - t) ** 2
        if k < 5:
            w = (4, 11, 17, 12, 5)[k]
            for f, cor in ((1, E[1]), (.66, E[2]), (.34, E[3])): q.p([(-w * f, 40), (-w * f * .7, -46), (w * f * .7, -46), (w * f, 40)], cor)
        r = 14 + 31 * e
        for rr, w, cor in ((r, 3.4 * (1.15 - t), E[1]), (r * .74, 2.4 * (1.15 - t), PLANTA[2])): q.aro(rr, w, cor)
        for i in range(12): z = i * TAU / 12 + t * .8; q.p(fita([polar(r * .8, z), polar(min(47, r * (1.16 if i % 3 == 0 else 1.04)), z)], 2.6 * (1.1 - t), .6), PLANTA[1] if i % 3 else E[2])
        for i in range(8): z = i * TAU / 8 - t * 1.4 + .2; q.astro(*polar(44 * e, z), 8 * (1.15 - t), E if i % 2 else PLANTA)
        out.append(q.fim())
    return out


def batida(v, r0, n=5):
    E = ENERGIA[v]; out = []
    for k in range(n):
        q = Fx(); t = k / (n - 1)
        if k < 3: q.astro(0, 0, r0 * (.8 + .3 * k) * (1 if k < 2 else .7), E, .4)
        for i in range(6): z = i * TAU / 6 + .3; a = r0 * (.3 + 1.1 * t); q.p(fita([polar(a, z), polar(a + r0 * .55 * (1.1 - t), z)], .5, .5, 3.4 * (1.1 - t)), E[1 + i % 2])
        out.append(q.fim())
    return out


def aura(v):
    """planta girando no chao, com luzes de lampiao subindo devagar"""
    E = ENERGIA[v]; out = []; larg = 15 if v < 0 else 24; y0 = 15 if v < 0 else 24
    for k in range(8):
        q = Fx(); t = k / 8; q.arco(0, y0, larg, larg * .36, 0, TAU, 1.4, PLANTA[1]); q.arco(0, y0, larg * .66, larg * .24, 0, TAU, 1.2, PLANTA[0])
        for i in range(12): z = (i + t) * TAU / 12; g = 1.24 if i % 3 == 0 else 1.12; q.fio([(larg * math.cos(z), y0 + larg * .36 * math.sin(z)), (larg * g * math.cos(z), y0 + larg * .36 * g * math.sin(z))], 1.4, PLANTA[2] if i % 3 == 0 else PLANTA[1])
        for i in range(4 if v < 0 else 7): u = (i * .37 + t) % 1; x = larg * 1.1 * math.cos(i * 2.4 + 1); q.astro(x, y0 - 34 * u * (1 if v < 0 else 1.5), 4.4 * math.sin(math.pi * u), E)
        out.append(q.fim())
    return out


def pegada(v):
    E = ENERGIA[v]; out = []
    for k in range(5): q = Fx(); t = k / 5; q.arco(0, 15, 5 + 7 * t, 2 + 3 * t, 0, TAU, 1.4 * (1.1 - t), PLANTA[1]); [q.astro((i - 1) * 6 * (1 + t), 13 - 9 * t - i % 2 * 3, 3.6 * (1 - t * .8), E if i % 2 else PLANTA) for i in range(3)]; out.append(q.fim())
    return out


def icones():
    out = []
    for v in range(3):
        q = Fx(); E = ENERGIA[v]; R, F, M, X, L = materiais(v)
        q.p(disco(0, 0, 47), M[0]); q.p(disco(0, 0, 45), M[1]); q.p(disco(0, 0, 40), L); q.arco(0, 0, 34, 34, 0, TAU, 1.2, X[1])
        for i in range(24): z = i * TAU / 24; q.p(fita([polar(33, z), polar(38 if i % 2 else 40, z)], 1.2, 1.2), X[1])
        im = q.fim(); t = farol(v, 1.2, 0) if v == 0 else agulheira(v, 0, 0, .1) if v == 1 else raio(2)[1]; b = Image.fromarray(im)
        if v == 2:
            for z in (0, TAU / 3, 2 * TAU / 3): b.alpha_composite(Image.fromarray(t).resize((62, 62), 0).rotate(math.degrees(z), 0), (17 + round(13 * math.cos(z + 1.57)), 17 - round(13 * math.sin(z + 1.57))))
        else:
            t = Image.fromarray(t); t = t.crop(t.getbbox()); k = 1 + v % 2; b.alpha_composite(t.resize((t.width * k, t.height * k), 0), (48 - t.width * k // 2, 48 - t.height * k // 2))
        out.append(np.array(b))
    return out


def folha(v):
    dirs = [math.pi / 2 - i * math.pi / 4 for i in range(5)]; ag = [agulheira(v, a, s, t) for a in dirs for s, t in ((0, 0), (0, .5), (1, .25))]
    mo = [morteiro(v, 0, k / 4) for k in range(4)] + [morteiro(v, k, k / 4) for k in range(1, 5)]; fa = [farol(v, -k * TAU / 8, k / 8) for k in range(8)]
    linhas = [rebite(v), capsula(v), ag[:8], ag[8:], mo, fa, ergue(ag[6], v), ergue(mo[0], v), ergue(fa[6], v), desmonta(v), agulha(v), bomba(v), explosao(v), feixe(v), raio(v), subida(v), batida(v, 13), batida(v, 10), aura(v), pegada(v), icones() if v < 0 else []]
    s = np.zeros((N * len(linhas), N * 8, 4), np.uint8)
    for y, l in enumerate(linhas):
        for x, q in enumerate(l): s[y * N:y * N + N, x * N:x * N + N] = q
    Image.fromarray(s).save(D / ('fx.png' if v < 0 else f'fx-{v}.png'), optimize=True)


# ------------------------------------------------------------------ a arma: um compasso de desenho do tamanho do braco
def compasso(v=-1):
    R, F, M, X, L = materiais(v); E = ENERGIA[v]; q = Fx(L); g = (1, 1.15, 1, 1.1)[v + 1]
    for s, tom in ((-1, (M[0], M[0], M[1])), (1, M)):
        q.peca(fita([(-12, 0), (2, s * 6.6 * g), (15 * g, s * 4.4 * g)], 4.6 * g, 3 * g), tom, .9, 1.2); q.peca([(14 * g, s * 4.4 * g - 2), (25 * g, s * 2.2 * g), (14 * g, s * 4.4 * g + 2)], (E[0], E[1], E[2]) if s > 0 else X, .8, .8)
    q.arco(-12, 0, 17 * g, 17 * g, -.42, .42, 2, F[1]); q.peca(disco(-12, 0, 5.4 * g), F, 1.2, 1.8); q.p(disco(-12, 0, 2.6 * g), E[2]); q.peca([(-24, -1.8), (-17, -2.4), (-17, 2.4), (-24, 1.8)], X, .8, .8)
    if v == 0: q.peca([(-3, -11), (3, -11), (4, -5.6), (-4, -5.6)], (LUZ[0], LUZ[1], LUZ[2]), 1, 1); q.peca([(-5, -10.4), (0, -15), (5, -10.4)], F, 1, 1.2)
    if v == 1: [q.peca(curva([(-12, 0), (-20, s * 8), (-10, s * 13), (-4, s * 8)]), ('7CC850', 'C8EC6A', 'F8FFB0'), 1, 2) for s in (-1, 1)]; q.peca(disco(-12, 0, 4.6), M, 1, 1.4)
    if v == 2: q.astro(20, 0, 9, E); [q.fio([(17, 5), (21, 1.6), (19, -1.6), (23, -5)], 1.4, E[3])]
    i = Image.fromarray(q.fim()); i.crop(i.getbbox()).save(D / ('gun.png' if v < 0 else f'gun-{v}.png'))


# ------------------------------------------------------------------ habilidade: um aviao dobrado com papel de planta
def aviao():
    out = []
    for k in range(8):
        q = Fx(RAVI[3]['linha']); f = math.sin(k * TAU / 8); w = 17 + 2.4 * f
        for i in range(4): u = (i / 4 + k / 8) % 1; q.astro(-18 - 26 * u, 7 * math.sin(i * 2.4), 4.6 * (1 - u), PLANTA)
        q.peca([(29, 0), (-15, -w), (-9, -4)], ('2C6CB0', '3FA0E0', '7CC8F4'), 1.6, 2.4); q.peca([(29, 0), (-15, w), (-9, 4)], (PLANTA[0], '2C7CC4', '3FA0E0'), 1.2, 2.4); q.peca([(29, 0), (-13, -4.4), (-7, 0), (-13, 4.4)], ('A8D4F0', 'E4F6FF', 'FFFFFF'), 1, 1.6)
        for s in (-1, 1): q.fio([(17, s * 3.4), (-9, s * w * .66)], 1.1, 'E4F6FF'); q.fio([(-1, s * w * .3), (-4, s * w * .56)], 1.1, 'E4F6FF')
        out.append(q.fim())
    return out


def habilidade():
    s = np.zeros((N, N * 8, 4), np.uint8)
    for x, q in enumerate(aviao()): s[:, x * N:x * N + N] = q
    Image.fromarray(s).save(D / 'hab.png', optimize=True)


# ------------------------------------------------------------------ retrato da tela de selecao
def retrato():
    """busto em 135x157 com pixel dobrado: jovem de topete azul-noite, cachecol de lampiao, lanterna acesa atras e o compasso no ombro"""
    q = Tela(135, 157); L = '0E1426'; PE = ('6E3428', 'A85E3E', 'D48A5A', 'F4B884'); CA = ('161C36', '2C3862', '5A70AC'); RO = ('17465A', '2A7C92', '62BCC4'); OU = ('8A5220', 'D9962E', 'FFDE7E'); TE = ('6A2A1C', 'A8482A', 'DC7A44'); PA = ('C2701A', 'F7B030', 'FFE48C')
    def linha(p, w=1.2, h=L): q.pinta(q.mascara(fita(p, .4, .4, w)), h)
    def peca(p, tons, luz=2, sombra=3, w=9):
        m = q.mascara(p); g = m.copy()
        for d in range(0, 360, 30): g |= desloca(m, round(w * math.sin(math.radians(d))), round(w * math.cos(math.radians(d))))
        q.pinta(g, L); return q.forma(p, tons, luz, sombra)
    # planta tecnica ao fundo: circulos e linhas de medida
    for r in (62, 47): q.pinta(q.mascara(disco(72, 70, r)) & ~q.mascara(disco(72, 70, r - 1.3)), '23507E')
    for i in range(24): z = i * TAU / 24; q.pinta(q.mascara(fita([(72 + 62 * math.cos(z), 70 + 62 * math.sin(z)), (72 + (56 if i % 3 else 51) * math.cos(z), 70 + (56 if i % 3 else 51) * math.sin(z))], 1.3, 1.3)), '3FA0E0' if i % 3 == 0 else '23507E')
    # lanterna de farol nas costas
    peca([(4, 66), (42, 66), (42, 116), (4, 116)], (LUZ[0], LUZ[1], LUZ[1]), 0, 7); q.pinta(q.mascara([(13, 69), (29, 69), (29, 113), (13, 113)]), LUZ[2])
    for x in (22.5,): q.pinta(q.mascara([(x - 1.2, 66), (x + 1.2, 66), (x + 1.2, 116), (x - 1.2, 116)]), OU[0])
    peca([(-2, 68), (6, 50), (21, 37), (37, 50), (47, 68)], TE, 3, 6); peca([(-3, 65), (48, 65), (48, 71), (-3, 71)], OU, 1.4, 1.8); peca(disco(21, 35, 4), OU, 1.4, 1.6)
    # compasso apoiado no outro ombro
    for a, b, tom in (((112, 58), (131, 134), OU), ((112, 58), (103, 134), (OU[0], OU[0], OU[1]))): peca(fita([a, b], 8, 5), tom, 1.4, 2)
    peca(disco(112, 53, 8), TE, 2, 3); q.pinta(q.mascara(disco(113, 52, 3.4)), LUZ[1]); peca([(109, 34), (115, 34), (114.4, 46), (109.6, 46)], OU, 1, 1.6)
    # pescoco, casaco
    peca([(55, 88), (84, 88), (87, 122), (51, 122)], (PE[0], PE[1], PE[2]), 1, 0); q.pinta(q.mascara([(54, 88), (85, 88), (84, 103), (70, 113), (55, 104)]), PE[0])
    m = peca(curva([(2, 158), (7, 138), (24, 126), (46, 119), (70, 128), (92, 119), (113, 126), (129, 138), (133, 158)]), RO, 3, 0)
    q.pinta(m & q.mascara([(0, 158), (0, 132), (26, 122), (36, 158)]), RO[0]); linha([(106, 130), (101, 143), (102, 157)], 2.2, RO[0])
    for x in (18, 119): peca(fita([(x - 10, 135), (x, 129), (x + 10, 135)], 7, 7), TE, 1.4, 2); q.pinta(q.mascara(disco(x, 131, 1.8)), OU[2])
    peca([(44, 121), (58, 130), (66, 157), (46, 157)], RO, 2, 4); peca([(96, 121), (84, 130), (77, 157), (97, 157)], RO, 2, 3); q.pinta(q.mascara([(59, 132), (83, 132), (76, 158), (67, 158)]), 'EADFC8'); q.pinta(q.mascara([(59, 132), (83, 132), (81, 139), (62, 139)]), 'B8A48C')
    # orelhas e rosto
    peca(curva([(43, 66), (37, 65), (39, 77), (45, 82)]), (PE[0], PE[0], PE[1]), 1, 0); peca(curva([(96, 66), (101, 65), (100, 77), (94, 82)]), (PE[1], PE[2], PE[3]), 1, 2)
    r = peca(curva([(42, 52), (56, 40), (84, 40), (97, 52), (96, 74), (88, 91), (71, 103), (56, 94), (44, 76)]), (PE[1], PE[2], PE[3]), 2.4, 0)
    q.pinta(r & q.mascara([(38, 40), (54, 40), (50, 62), (54, 82), (68, 104), (48, 98), (36, 76)]), PE[1]); q.pinta(r & q.mascara([(38, 46), (45, 46), (46, 70), (54, 88), (66, 104), (46, 96), (34, 76)]), PE[0])
    q.pinta(r & q.mascara([(38, 38), (100, 38), (97, 57), (84, 50), (70, 55), (54, 52), (44, 60)]), PE[0])
    for s in (-1, 1):
        X = lambda v: 70.5 + s * v
        q.pinta(q.mascara([(X(7), 73), (X(11), 68), (X(22), 66.4), (X(23), 73), (X(18), 78), (X(10), 77)]), 'FBF4E8' if s > 0 else 'CDBFC4')
        q.pinta(q.mascara([(X(10.5), 67), (X(19.5), 66), (X(20), 74), (X(16), 78.4), (X(11.5), 77)]), '8A4A12'); q.pinta(q.mascara([(X(11.6), 71.4), (X(19), 71.4), (X(18.6), 74.6), (X(15.6), 77.6), (X(12.4), 76)]), 'F2A32A'); q.pinta(q.mascara([(X(13), 75), (X(17.6), 75), (X(15.6), 77.6)]), 'FFE070')
        q.pinta(q.mascara([(X(14), 67), (X(16.8), 67), (X(16.8), 74), (X(14), 74)]), '2A1008'); x = 82 if s > 0 else 53; q.pinta(q.mascara([(x, 68.4), (x + 3, 68.4), (x + 3, 71.4), (x, 71.4)]), 'FFFFFF')
        q.pinta(q.mascara([(X(5.6), 73), (X(9), 67.6), (X(17), 64.6), (X(26.6), 64), (X(24), 68), (X(17), 68), (X(10), 70.4)]), L)
        q.pinta(q.mascara([(X(5), 62.6), (X(9), 58.4), (X(20), 56), (X(27), 58.4), (X(20), 60), (X(9), 63)]), CA[1 if s > 0 else 0])
    q.pinta(q.mascara([(71, 77), (75, 86.4), (70, 89), (67, 86.4)]), PE[1]); q.pinta(q.mascara([(73, 80), (75.4, 86.4), (73, 86.4)]), PE[3])
    linha([(61, 94), (70, 95.4), (80, 92.6), (82.4, 91)], 2, L); q.pinta(q.mascara([(67, 98), (75, 98), (71, 99.8)]), PE[1])                                  # meio sorriso de quem ja resolveu
    # cabelo: lados curtos e a onda do topete
    peca(curva([(40, 62), (36, 48), (42, 32), (52, 30), (52, 44), (46, 54), (45, 68)]), CA, 2, 3); peca([(97, 42), (102, 52), (100, 66), (96, 66), (94, 52)], CA, 1.6, 2)
    peca(curva([(42, 50), (38, 32), (48, 15), (68, 7), (92, 9), (108, 20), (110, 32), (103, 28), (106, 42), (97, 38), (95, 52), (87, 43), (78, 47), (66, 44), (56, 51), (52, 45)], n=5), CA, 3.4, 5)
    for p, w, h in (([(48, 38), (58, 22), (78, 15), (98, 21)], 5, CA[2]), ([(56, 42), (66, 30), (82, 25), (99, 32)], 4, CA[2]), ([(44, 44), (50, 26), (66, 14), (84, 12)], 2.6, CA[0]), ([(52, 44), (62, 28), (80, 20), (102, 27)], 2.4, CA[0]), ([(64, 43), (74, 34), (88, 32), (98, 37)], 2.4, CA[0])): linha(p, w, h)
    # cachecol
    peca(curva([(44, 104), (56, 108), (72, 113), (88, 107), (98, 103), (102, 114), (92, 125), (72, 131), (50, 126), (40, 115)]), PA, 2.4, 4); linha([(46, 113), (60, 121), (78, 122), (96, 112)], 2.6, PA[0]); linha([(54, 110), (70, 116), (88, 111)], 1.8, PA[0])
    peca([(80, 118), (94, 116), (99, 150), (88, 146), (84, 153)], PA, 2, 3.4); linha([(88, 122), (91, 143)], 1.8, PA[0])
    for x, y, r in ((58, 10, 5), (124, 24, 7), (10, 28, 5), (128, 100, 4), (50, 144, 0)): q.pinta(q.mascara(estrela(x, y, max(.1, r), .32)), LUZ[1])
    i = q.reduz().limpa().contorno(L).imagem(); i.resize((270, 314), 0).crop((0, 0, 270, 313)).save(D / 'portrait.png')


if __name__ == '__main__':
    q = sys.argv[1] if len(sys.argv) > 1 else ''
    with Pool() as p:
        if q in ('', 'corpo'): p.map(corpo, range(4))
        if q in ('', 'efeitos'): p.map(folha, range(-1, 3)); p.map(compasso, range(-1, 3)); habilidade()
    if q in ('', 'retrato'): retrato()
