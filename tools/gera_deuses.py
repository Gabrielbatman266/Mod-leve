"""Corpo do Akin, desenhado com tools/pixel.py: hero.png (40x40) e as formas de deus, hero-0 a hero-2.png (64x64)."""
import math, pathlib
from PIL import Image
from pixel import Tela, curva, fita, confere, desloca

D = pathlib.Path(__file__).parent.parent / 'packs/guardiao'; TAU = math.tau
PELE = ('5B2C33', '8A4B35', 'BC7A4A')
# roupa, pano (capa por dentro), metal, cabelo: (sombra, base, luz)
DEUS = [
    dict(roupa=('B9855A', 'F3DDB0', 'FFFBE8'), calca=('5E2418', '8C3B1E', 'B85A24'), capa=('7A1E1E', 'B8341E', 'E8602A'), metal=('B8641A', 'F2A92A', 'FFE98A'), cabelo=('C79A86', 'F6E6D2', 'FFFFFF'), fundo=('6E2412', 'C8581A', 'F29A2A'), olho=('FFD23D', 'FFFFFF'), linha='3A1018', brilho='FFD23D'),
    dict(roupa=('14103C', '2A2268', '5148B0'), calca=('0E0A2A', '1C164A', '342C80'), capa=('3C1068', '7A1E98', 'C038B0'), metal=('6C7AC8', 'B8C8F8', 'FFFFFF'), cabelo=('9088D0', 'DAD8FA', 'FFFFFF'), fundo=('4A1890', 'B024A0', 'FF6CC8'), olho=('FF5CC8', 'FFFFFF'), linha='0A0620', brilho='FF8ADC'),
    dict(roupa=('9C86CC', 'E2D6F8', 'FFFFFF'), calca=('7A62B4', 'B8A4E4', 'E2D6F8'), capa=('8A2C80', 'D0509C', 'FF8CC0'), metal=('B87A28', 'F2BE48', 'FFF2A8'), cabelo=('C88CC0', 'F8DCEE', 'FFFFFF'), fundo=('B070AC', 'E4A4CC', 'FFD6E8'), olho=('FF3B7A', 'FFFFFF'), linha='3A1450', brilho='FFE0F0'),
    dict(roupa=('1E1B2B', '3A3650', '6E6890'), calca=('171422', '2A2639', '4E4868'), capa=('1A1626', '302B42', '565070'), metal=('A8326C', 'F06AA8', 'FFC4DC'), cabelo=('9C9CC0', 'E4E6F4', 'FFFFFF'), olho=('FF2A3C', 'FF2A3C'), linha='0A0810', brilho='FF8AC4'),      # 3 = antes de evoluir
]


def estrela(cx, cy, r, f=.28, k=4, g=0):
    return [(cx + (r if i % 2 == 0 else r * f) * math.sin(g + i * math.pi / k), cy - (r if i % 2 == 0 else r * f) * math.cos(g + i * math.pi / k)) for i in range(2 * k)]


def disco(cx, cy, r, ry=None): return [(cx + r * math.cos(i * TAU / 60), cy + (ry or r) * math.sin(i * TAU / 60)) for i in range(60)]


def fundo(v, t, forte):
    """o que brilha atras: mais escuro e mais simples que o corpo, para nao disputar com ele"""
    q = Tela(64, 64); c = DEUS[v]['fundo']; s = math.sin(t * TAU); cx, cy = 32, 21
    if v == 0:
        cy = 25; R = 21 if forte else 19
        for i in range(16):                        # raios parados que crescem e encolhem: girar criaria serrilhado
            z = i * TAU / 16; L = R + ((11 + s) if i % 4 == 0 else (8 - s) if i % 2 == 0 else (4.5 + s)) * (1 if forte else .85); w = .16 if i % 2 == 0 else .13
            q.pinta(q.mascara([(cx + R * math.cos(z - w), cy + R * math.sin(z - w)), (cx + L * math.cos(z), cy + L * math.sin(z)), (cx + R * math.cos(z + w), cy + R * math.sin(z + w))]), c[2] if i % 2 == 0 else c[1])
        q.forma(disco(cx, cy, R), (c[1], c[2], 'FFE070'), 1.2, 1.2); q.pinta(q.mascara(disco(cx, cy, R - 2.6)), c[0]); q.pinta(q.mascara(disco(cx, cy, R - 4)), '4A1414')
    elif v == 1:
        for l in (-1, 1):
            for i, (a, L, w) in enumerate(((-1.12, 25, 4.2), (-.55, 28, 4.6), (.02, 26, 4), (.5, 19, 3.2))):
                a += s * .05 * (i + 1); L *= .96 if forte else .86; ox, oy = 32 + l * 3, 32; ex, ey = ox + l * L * math.cos(a), oy + L * math.sin(a)
                p = [(ox, oy), (ox + l * L * .42 * math.cos(a + .55), oy + L * .42 * math.sin(a + .55)), (ox + l * L * .8 * math.cos(a + .22), oy + L * .8 * math.sin(a + .22)), (ex, ey)]
                q.pinta(q.mascara(fita(p, 1, w)), c[0]); q.pinta(q.mascara(fita(p[1:], .4, w * .62)), c[1]); q.pinta(q.mascara(fita(p[2:], .4, w * .4)), c[2])
                q.pinta(q.mascara(estrela(ex, ey, 4.6 if forte else 3.8)), 'FFFFFF')
    else:
        for l in (-1, 1):
            for i, (a, L, w) in enumerate(((.66, 20, 4.6), (.02, 29, 5.6), (-.62, 32, 6.4))):
                a += s * .06 * (1.6 - i * .4); L *= .96 if forte else .88; ox, oy = 32 + l * 2, 32; ca, sa = math.cos(a), math.sin(a)
                P = lambda u, n: (ox + l * (u * L * ca - n * sa), oy + u * L * sa + n * ca)
                q.pinta(q.mascara(curva([P(0, 0), P(.35, -w * .8 - 1), P(.75, -w - 1), P(1.02, -w * .5), P(.94, 0), P(1.02, w * .5), P(.75, w + 1), P(.35, w * .8 + 1)])), DEUS[v]['linha'])
                m = q.forma(curva([P(0, 0), P(.35, -w * .8), P(.75, -w), P(.98, -w * .45), P(.9, 0), P(.98, w * .45), P(.75, w), P(.35, w * .8)]), (c[0], c[1], c[2]), 1.8, 2)
                q.pinta(m & q.mascara(fita([P(.1, 0), P(.45, w * .1), P(.78, 0)], 1.1, .8)), c[0])
        r = 23 if forte else 21; m = q.mascara(disco(32, 13, r, 8)) & ~q.mascara(disco(32, 13, r - 1.6, 6.6)); q.pinta(m, 'F2BE48')
        for i in range(3): z = -math.pi / 2 + (i - 1) * 1.05 + s * .1; q.pinta(q.mascara(estrela(32 + r * math.cos(z), 13 + 8 * math.sin(z), 3.6)), 'FFF2A8')
    return q.reduz().limpa()


def corpo(v, t, corre, tiro, forte):
    """o Akin de antes de evoluir: anda no chao e, transformado, flutua"""
    q = Tela(40, 40, .62, .2, -.8); c = DEUS[v]; w = t * TAU; k = 3 if corre else 0; chao = not forte; L = 0 if not corre else .35 if chao else 1
    onda = lambda f: math.sin(w - f)
    b = (-abs(math.sin(w)) * 1.6 if chao and corre else 0 if corre else math.sin(w) * .8) + (0 if chao else 1)
    P = lambda x, y: (x + (40 - y) * .16 * L - (y > 40) * (y - 40) * .45 * L, y + b)
    PP = lambda l: [P(*p) for p in l]
    R, C, K, M, H = c['roupa'], c['calca'], c['capa'], c['metal'], c['cabelo']
    # capa: um pano so, com duas dobras grandes
    f1, f2 = onda(0) * 1.6, onda(1.2) * 2.2
    m = q.forma(curva(PP([(27, 28), (39, 28), (41, 37), (38, 46), (33 - k, 53 + f1), (27 - 2 * k, 51 + f2), (20 - 2 * k, 55 + f2), (15 - 2 * k, 50 + f1), (20 - k, 41), (24, 33)])), K, 1.4, 0)
    for x, f in ((31, .4), (25, 1.4)): q.pinta(m & q.mascara(fita(PP([(x + 1, 33), (x - 3 - k * .6, 43), (x - 5 - 2 * k + onda(f), 56)]), .8, 4.4)), K[0])
    # cabelo comprido atras
    for x0, y0, dx, dy, g, f in ((27, 20, -14, 13, 5.5, .3), (26, 17, -16, 6, 4.6, 1), (28, 23, -9, 17, 4.6, 1.8)):
        if forte: dy -= 9; dx *= 1.02
        o = onda(f) * 1.6; q.forma(fita(PP([(x0 + 3, y0), (x0 + dx * .45 - k * .4, y0 + dy * .35 + o * .5), (x0 + dx - k, y0 + dy - k * .8 - o)]), g, .5, g * .95), H, 1, 1.5)
    # braco de tras, estendido e aberto
    q.forma(fita(PP([(40, 31.5), (45, 35), (48.5, 33 - 2 * tiro)]), 4.6, 3.6), (R[0], R[0], R[1]), 1, 0); q.forma(disco(*P(49.8, 32 - 2 * tiro), 2), PELE, .8, .8); q.forma(fita(PP([(45.6, 35), (48, 33.6 - 2 * tiro)]), 4.4, 4.4), M, 1, 1)
    # pernas
    if chao:                                       # no chao: passo de verdade, pe de tras no escuro
        for f, tom in ((w + math.pi, (C[0], C[0], C[1])), (w, C)):
            x, y = (33 + 7 * math.cos(f), 56.5 - max(0, 5 * math.sin(f))) if corre else (29.5 if tom is C else 38, 56.5)
            q.forma(fita([P(33, 41), ((33 + x) / 2 + 2.5, 48.5 + b * .5), (x, y)], 6, 4), tom, 1.2, 0); q.forma([(x - 2.4, y - 4), (x + 1.6, y - 4), (x + 4.4, y), (x - 2.4, y)], (c['linha'], C[1], C[2]), 1, 0)
    else:
        q.forma(fita(PP([(31, 41), (29.5, 47), (28, 54)]), 5.4, 2.6), (C[0], C[0], C[1]), .8, 0); q.forma(fita(PP([(28.8, 50), (27.6, 57)]), 3.8, 1.4), M, .8, 1)
        q.forma(fita(PP([(36, 41), (40, 46), (37, 52)]), 6.2, 3.2, 5), C, 1.2, 1.6); q.forma(fita(PP([(38.4, 48.4), (36.4, 55)]), 4.6, 1.6), M, 1, 1.2)
    # tronco e saiote aberto na frente
    q.forma(curva(PP([(27, 29), (33, 28), (41, 29), (40.5, 34), (38, 39), (40, 43), (36, 41.5), (34.5, 46 + onda(.6)), (31, 42), (26, 49 + onda(.9)), (24.5, 45), (29, 38), (27, 34)])), R, 1.3, 2)
    q.pinta(q.mascara(PP([(33.5, 28), (38, 28), (36, 34.5)])), PELE[1]); q.pinta(q.mascara(PP([(33.5, 28), (38, 28), (37.6, 30.4), (33.8, 30.4)])), PELE[0])       # peito aberto e sombra do queixo
    q.forma(PP([(28.4, 37.4), (39.4, 37), (39.2, 39.6), (28.6, 40)]), M, .8, .8)
    # braco da frente: mao na cintura
    q.forma(fita(PP([(27, 31.5), (22.5, 36.5), (27.5, 40)]), 5.2, 3.6), R, 1, 1.4); q.forma(fita(PP([(23.4, 37.6), (27, 39.8)]), 4.2, 4.2), M, 1, 1); q.forma(disco(*P(28.8, 40.4), 1.9), PELE, .8, .8)
    # ombreiras
    a = [(22.6, 33.4), (24, 29), (28, 27.4), (33, 29), (29, 33)]; e = [(38.8, 29.4), (42, 28.4), (43.6, 32), (40.6, 32.4)]; M = R
    q.forma(PP(a), M, 1.2, 1.6); q.forma(PP(e), M, 1, 1.4)
    # cabeca
    m = q.forma(curva(PP([(28.6, 15), (35, 13), (41.2, 15.4), (41.6, 21), (39.6, 25.4), (36.6, 27.6), (32.4, 25.8), (29, 21.6)])), PELE, 0, 0); q.pinta(m & q.mascara(PP([(27, 12), (31.4, 12), (32.4, 22), (36, 28.4), (27, 29)])), PELE[0])
    q.pinta(m & q.mascara(PP([(38.6, 21.4), (43, 20), (43, 25), (39.4, 24.6)])), PELE[2])
    s = onda(.5) * .5; e = 3.4 if forte else 0                                 # mechas grandes, todas para tras
    q.forma(PP([(30.4, 25), (27.4, 22.6), (22.4, 24 + s), (24.6, 19.6), (19.6, 17 + s - e * .3), (24.8, 14.6), (22.6, 8.6 - e + s), (28.6, 9.8), (30.6, 3.6 - e + s), (34.6, 8), (40, 4.4 - e + s), (40.4, 9.4), (45.4, 10 - e * .4 + s), (42.6, 13.8), (43, 18.4), (40.2, 15.4), (38.4, 18), (36.6, 14.8), (33.4, 18.8), (32.4, 15.6), (30.4, 19)]), H, 1.5, 2.2)
    n = q.reduz().limpa()
    x, y = (round(z) for z in q.ponto(*P(35, 19.4))); n.carimba(x - 1, y - 1, ['sss.ss', '.o..o.', '.o..o.'], {'s': '2A1020', 'o': c['olho'][0]})      # um olho sao dois pixels
    n.contorno(c['linha']); return n.contorno(c['brilho'], cantos=True) if forte else n


class Pose:
    """onde cada parte fica no quadro: respira parado; correndo, inclina e o que e solto vai para tras"""
    def __init__(s, v, t, corre, tiro, forte):
        s.q = Tela(64, 64); s.c = DEUS[v]; s.w = t * TAU; s.k = 3 if corre else 0; s.L = 1 if corre else 0; s.tiro, s.forte = tiro, forte; s.b = 1 + (0 if corre else math.sin(s.w) * .8)
    def onda(s, f): return math.sin(s.w - f)
    def p(s, x, y): return x + (40 - y) * .16 * s.L - (y > 40) * (y - 40) * .45 * s.L, y + s.b
    def pp(s, l): return [s.p(*a) for a in l]
    def placa(s, pts, tons, luz=1.2, sombra=1.6, solto=False):
        """peca com linha escura em volta: separa uma placa da outra"""
        p = pts if solto else s.pp(pts); m = s.q.mascara(p); g = m.copy()
        for i in range(8): g |= desloca(m, round(6 * math.sin(i * TAU / 8)), round(6 * math.cos(i * TAU / 8)))
        s.q.pinta(g, s.c['linha']); return s.q.forma(p, tons, luz, sombra)
    def tubo(s, pts, w0, w1, tons, meio=None, **a): return s.placa(fita(s.pp(pts), w0, w1, meio), tons, solto=True, **a)
    def cor(s, pts, h, dentro=None): m = s.q.mascara(s.pp(pts)); s.q.pinta(m if dentro is None else m & dentro, h)
    def fim(s, carimbos=()):
        n = s.q.reduz().limpa()
        for x, y, l, t in carimbos: x, y = s.p(x, y); n.carimba(round(x), round(y), l, t)
        n.contorno(s.c['linha']); return n.contorno(s.c['brilho'], cantos=True) if s.forte else n


def rosto(z):
    m = z.q.forma(curva(z.pp([(28.6, 15), (35, 13), (41.2, 15.4), (41.6, 21), (39.6, 25.4), (36.6, 27.6), (32.4, 25.8), (29, 21.6)])), PELE, 0, 0)
    z.cor([(27, 12), (31.4, 12), (32.4, 22), (36, 28.4), (27, 29)], PELE[0], m); z.cor([(38.6, 21.4), (43, 20), (43, 25), (39.4, 24.6)], PELE[2], m)


def sol(z):
    """armadura robusta: ombreiras em camadas, peito com o sol gravado, manoplas e grevas pesadas"""
    c = z.c; M, K, C, H = c['metal'], c['capa'], c['calca'], c['cabelo']; k, o = z.k, z.onda; T = z.tiro
    z.placa(curva(z.pp([(25, 29), (42, 29), (45, 40), (42 - k, 50 + o(0)), (33 - k, 53 + o(.6) * 1.5), (22 - 2 * k, 54 + o(1.2) * 1.6), (16 - 2 * k, 49 + o(.4)), (20 - k, 39)])), K, 1.4, 0, solto=True)
    for x in (24, 40): z.q.pinta(z.q.mascara(fita(z.pp([(x, 38), (x - 2 - k, 45), (x - 3 - 2 * k, 51)]), .6, 3.4)), K[0])
    e = 7 if z.forte else 0
    for x0, y0, dx, dy, g, f in ((27, 20, -13, 9 - e, 5.6, .3), (26, 16, -15, 2 - e, 5, 1)): z.q.forma(fita(z.pp([(x0 + 3, y0), (x0 + dx * .45, y0 + dy * .3 + o(f)), (x0 + dx - k, y0 + dy - k * .8 - o(f) * 1.4)]), g, .5, g), H, 1, 1.5)
    z.tubo([(42, 33), (48, 37), (50, 33 - 2 * T)], 6, 5, (C[0], C[1], C[1])); z.tubo([(48.6, 38.4), (51.4, 31 - 2 * T)], 6.6, 7.6, M); z.placa(disco(*z.p(52, 28.4 - 2 * T), 2.7), (M[0], M[0], M[1]), solto=True)      # braco de tras: punho erguido
    z.tubo([(30, 42), (27.6, 47), (27, 52)], 7, 5, (C[0], C[0], C[1])); z.tubo([(27.4, 47.6), (26.6, 56.4)], 7.4, 5.4, M); z.placa([(22.6, 58.6), (24, 54.8), (29.4, 54.8), (31.4, 58.6)], M)          # pernas afastadas
    z.tubo([(38, 42), (41, 47), (40.4, 52)], 7.4, 5, C); z.tubo([(41, 47.4), (40, 56.4)], 8, 5.6, M); z.placa([(36.6, 58.6), (37.4, 54.8), (43, 54.8), (46, 58.6)], M); z.placa(disco(*z.p(41, 47.4), 2.4), M, solto=True)
    z.placa([(25.4, 28.4), (43.4, 28.4), (44, 34), (40.6, 40), (27.6, 40), (24.6, 34)], M, 1.4, 2.6)                                                              # peitoral
    z.cor([(33.4, 40), (35, 34.6), (36.6, 40)], M[0]); z.q.pinta(z.q.mascara(estrela(*z.p(34.6, 34.4), 5.6, .42)), K[1]); z.q.pinta(z.q.mascara(estrela(*z.p(34.6, 34.4), 3.8, .45)), 'FFFBE8')
    z.placa([(24.6, 40), (31.4, 40), (30.4, 47), (23.4, 46)], M, 1, 1.6); z.placa([(38.6, 40), (44.6, 40), (46, 46), (39.8, 47)], M, 1, 1.4); z.placa([(31, 40), (39, 40), (37.6, 48.4), (35, 50), (32.4, 48.4)], c['roupa'], 1, 1.8); z.placa([(25, 38.6), (44, 38.6), (43.6, 41.4), (25.4, 41.4)], (K[0], K[1], K[2]), .8, .8)
    z.tubo([(24, 33), (19.4, 39), (21.4, 43)], 6.6, 5.6, (C[0], C[1], C[1])); z.tubo([(18.8, 38.4), (21.8, 45)], 7.4, 8, M); z.placa(disco(*z.p(22.6, 47.4), 2.8), (M[0], M[1], M[1]), solto=True)                      # braco da frente
    for x, y, a, b_, tom in ((20.6, 36.6, 5.4, 3.4, M), (20.4, 33.6, 6.8, 4, K), (21.6, 29.4, 7.4, 4.8, M)): z.placa(disco(*z.p(x, y), a, b_), tom, 1.2, 2, solto=True)                                                                                 # tres placas por ombro
    for x, y, a, b_, tom in ((47, 35, 4.6, 3, M), (47, 32, 5.6, 3.6, K), (45.8, 28.6, 6, 4.2, M)): z.placa(disco(*z.p(x, y), a, b_), tom, 1.2, 1.8, solto=True)
    z.placa([(29.4, 29.6), (28.4, 25.4), (34, 27.6), (41.4, 25.4), (41, 29.6), (35.4, 31.6)], M, 1, 1)                                                       # gola
    rosto(z); s = o(.5) * .4; e = .8 if z.forte else 0
    z.q.forma(z.pp([(30, 20), (24.6, 19), (20.4, 13.4 - e * .4 + s), (25.6, 13.4), (22.4, 7.4 - e + s), (27.4, 8.4), (28.4, 2.6 - e + s), (33, 6), (37, 2.6 - e + s), (39.4, 6.6), (45, 4.6 - e + s), (43.6, 10.4), (44, 15), (36, 14.6)]), H, 1.4, 2)
    z.placa([(28, 18), (29, 12.6), (35.6, 14.6), (42.4, 12.6), (43, 17.4), (36, 18.6)], M, 1, 1.2); z.placa([(28, 17), (31.4, 18), (32, 24), (34.6, 27.4), (30.4, 25.4), (27.8, 21)], M, .8, 1.2)              # testeira e protecao do rosto
    for x, h in ((30.4, 3.4), (35.6, 5.6), (41, 3.4)): z.placa([(x - 1.7, 13.8), (x + (x - 35.6) * .25, 13.8 - h), (x + 1.7, 13.8)], M, .6, 1)
    return z.fim([(33, 18, ['ss.. ss', '.eo..eo', '.ee..ee', '.......', '....b..'], {'s': '2A1020', 'e': c['olho'][0], 'o': 'FFFFFF', 'b': PELE[0]}), (35, 14, ['jj', 'jj'], {'j': 'FF5A2A'})])


def cometa(z):
    """cavaleiro: capacete fechado com mascara, crista em lamina de cometa, um chifre so e capa rasgada"""
    c = z.c; A, M, K, H = c['roupa'], c['metal'], c['capa'], c['cabelo']; k, o = z.k, z.onda; T = z.tiro; X = (c['calca'][0], c['calca'][1], c['calca'][2]); G = c['fundo'][2]
    z.placa(z.pp([(26, 28), (41, 28), (43, 38), (41 - k, 47), (42 - 2 * k, 54 + o(0)), (37 - k, 50), (35 - 2 * k, 59 + o(.5)), (30 - k, 51), (24 - 2 * k, 60 + o(1)), (22 - 2 * k, 51), (13 - 3 * k, 56 + o(1.4) * 1.5), (18 - 2 * k, 44), (22, 34)]), K, 1.2, 0, solto=True)
    for x in (23, 31, 38): z.q.pinta(z.q.mascara(fita(z.pp([(x + 2, 34), (x - 1 - k, 44), (x - 3 - 2 * k, 54)]), .6, 3)), K[0])
    e = 8 if z.forte else 0
    for x0, y0, dx, dy, g, f in ((28, 22, -13, 16 - e, 5, .3), (28, 19, -18, 8 - e, 5.4, 1)): z.q.forma(fita(z.pp([(x0 + 2, y0), (x0 + dx * .45, y0 + dy * .3 + o(f)), (x0 + dx - k, y0 + dy - k * .8 - o(f) * 1.5)]), g, .4, g), H, 1, 1.5)
    z.tubo([(41, 32), (46, 36), (49, 32 - 2 * T)], 4.6, 4, X); z.tubo([(46.4, 36.4), (49.4, 31 - 2 * T)], 5, 5.4, A); z.placa(z.pp([(45, 36), (43.4, 41.6), (48.6, 37)]), M, .6, .8, solto=True); z.placa(disco(*z.p(50.4, 29.4 - 2 * T), 2.2), (A[0], A[1], A[2]), solto=True)
    z.tubo([(31, 41), (29.6, 47), (28, 53)], 5.4, 3.4, (X[0], X[0], X[1])); z.tubo([(29.4, 47), (27, 56)], 4.8, 3, (A[0], A[0], A[1])); z.placa([(25.4, 55), (28.6, 55), (26, 61)], (M[0], M[0], M[1]), .6, .6)
    z.tubo([(36.6, 41), (40.6, 46), (38, 52)], 6, 3.8, X); z.tubo([(40, 47), (37.4, 55)], 5.4, 3.4, A); z.placa([(35.6, 54), (39.4, 54), (37, 61)], M, .6, .8); z.placa([(38.4, 47), (41, 42.4), (43, 47), (40.6, 50)], M, .8, 1)          # joelho em ponta
    z.placa([(27, 28), (42, 28), (42.4, 33), (39, 39.6), (35, 41), (30, 39.6), (26.6, 33)], A, 1.4, 2.2); z.cor([(35.4, 28), (37, 28), (36, 41), (34.4, 41)], A[2])
    for p in ([(27.6, 38), (32, 39), (30, 46), (25, 47)], [(37, 39), (41, 38), (43.4, 45), (38.6, 46)], [(31.6, 39.4), (37.4, 39.4), (34.6, 48)]): z.placa(p, A, 1, 1.4)
    z.placa([(27.6, 36.8), (41.4, 36.8), (40.4, 39.4), (28.6, 39.4)], M, .7, .8); z.q.pinta(z.q.mascara(estrela(*z.p(35.8, 33), 4.6, .34)), G); z.q.pinta(z.q.mascara(disco(*z.p(35.8, 33), 1.2)), 'FFFFFF')      # estrela no peito
    z.tubo([(25.6, 32), (21.4, 38), (23, 43)], 4.8, 4, X); z.tubo([(21, 37.6), (23.4, 44.4)], 5.4, 5.6, A); z.placa([(20.6, 41), (15.6, 36.4), (20.4, 35.6)], M, .6, .8); z.placa(disco(*z.p(24, 46.4), 2.3), (A[0], A[1], A[2]), solto=True)
    z.placa([(27, 35), (19.6, 35.4), (13.6, 30.4), (21, 30.6), (29, 31)], A, 1, 1.4); z.placa([(30, 32.6), (22.4, 32.6), (14, 23.6), (23.4, 26), (31.4, 28)], M, 1.2, 1.8)                                                            # ombreiras em lamina
    z.placa([(40, 33.6), (45.6, 34), (50, 30), (45, 30)], A, .8, 1.2); z.placa([(39, 31.4), (44.6, 31.4), (52, 23.4), (44, 26), (39.4, 28)], M, 1, 1.4)
    s = o(.5) * .5; e = 2 if z.forte else 0                                       # capacete
    z.placa(fita(z.pp([(34, 15), (25, 10 - e), (12 - k * .6, 12.4 - e + s)]), 6.6, .4, 5), A, 1, 1.4, solto=True); z.placa(fita(z.pp([(39, 13.4), (30, 6 - e * .5), (17 - k * .6, 5 - e * .5 + s)]), 7, .4, 5.4), M, 1.2, 1.8, solto=True)
    z.placa(curva(z.pp([(28, 17), (31, 11), (37, 9.4), (42.6, 12.4), (44, 18), (42.6, 24), (38, 29), (32, 27.4), (28.4, 23)])), A, 1.4, 2.4, solto=True)
    z.placa([(32.6, 15), (38.8, 17), (44.8, 14.4), (45, 21), (42.6, 25.4), (39.2, 29.4), (35, 26), (32.6, 21)], M, 1, 1.8)                                      # mascara lisa que termina em ponta
    z.placa(fita(z.pp([(41.6, 13.6), (48, 11.4), (50.4, 5 - e * .5)]), 4.4, .4, 3.4), M, .8, 1.2, solto=True)                                                         # um chifre so, na frente
    b = [(33, 17, ['kk.......kk', 'kggk...kggk', 'kgwgk.kgwgk', '.kkgk.kgkk.', '...kk.kk...', '...........', '....k.k....', '....k.k....'], {'g': G, 'w': 'FFFFFF', 'k': c['linha']})]
    if z.forte: b.append((27, 16, ['gg.....', '.gggg..', '...gggg'], {'g': G}))         # o olhar deixa rastro
    return z.fim(b + [(37, 13, ['.w.', 'wgw', '.w.'], {'w': 'FFFFFF', 'g': G})])


def nebulosa(z):
    """sereno: olhos fechados, cabelo liso, tunica branca comprida e as maos juntas guardando uma luz"""
    c = z.c; R, K, M, H = c['roupa'], c['capa'], c['metal'], c['cabelo']; k, o = z.k, z.onda
    e = 5 if z.forte else 0
    for x0, dx, dy, g, f in ((29, -11, 30 - e, 8, .3), (28, -14, 22 - e * 1.6, 6, 1)): z.q.forma(fita(z.pp([(x0 + 2, 14), (x0 - 4, 24), (x0 + dx * .8 + o(f) * .6, 14 + dy * .75), (x0 + dx - k * 1.4 + o(f) * 1.4, 14 + dy - k)]), g, .5, g), H, 1.2, 2)       # cabelo liso, caindo
    for x0, f in ((25, 0), (42, .8)): z.q.pinta(z.q.mascara(fita(z.pp([(x0, 36), (x0 + (x0 - 34) * .55 - k, 45 + o(f)), (x0 + (x0 - 34) * .4 - 2 * k, 57 + o(f + .8) * 1.5)]), 1.6, 1.4, 2.4)), K[1])                      # fitas
    m = z.placa(curva(z.pp([(28, 29), (41, 29), (40, 38), (43 - k * .3, 48), (45 - k + o(.2), 57), (38 - k, 59 + o(.6) * .8), (32 - k, 62 + o(.9)), (25 - k * 1.3, 58 + o(1.2) * .8), (24 - k, 47), (28.6, 38)])), R, 1.4, 2.4, solto=True)      # tunica ate embaixo
    for x, d, w in ((31, -3, 2.6), (37.4, 1, 2.2)): z.q.pinta(m & z.q.mascara(fita(z.pp([(x, 40), (x + d * .5 - k * .4, 49), (x + d - k, 60)]), .5, w)), R[0])
    z.q.pinta(m & z.q.mascara(fita(z.pp([(23 - k, 56), (33 - k, 59.6), (46 - k, 55.6)]), 1.4, 1.4)), K[2])                                                       # barra rosa
    z.placa([(28.6, 36.4), (40.4, 36.4), (40, 39), (28.8, 39)], (K[0], K[1], K[2]), .7, .8)
    z.placa(curva(z.pp([(39.6, 30), (45, 34), (46.6, 41), (43.6, 47 + o(.5)), (40.4, 42), (37, 40.4), (37.4, 36)])), R, 1, 2, solto=True); z.placa(curva(z.pp([(29.4, 30), (24, 34), (21.6, 42), (24.6, 50 + o(.3)), (29.6, 44), (34.6, 41), (34, 36.6)])), R, 1.2, 2.2, solto=True)      # mangas largas
    z.q.forma(curva(z.pp([(33.4, 37), (36, 35.4), (38.6, 37), (38, 40.6), (34, 40.6)])), PELE, .8, 1)                                                          # maos juntas
    z.placa(curva(z.pp([(22.6, 34.6), (25, 30), (31, 28), (41, 28), (46, 30.4), (47.4, 34.4), (41, 34), (36, 36), (29, 34.6)])), R, 1.2, 1.6, solto=True)     # manto curto nos ombros
    z.cor([(31.6, 27), (40.4, 27), (36, 35.4)], K[1]); z.cor([(32.8, 26), (39.2, 26), (36, 33.6)], PELE[1]); z.cor([(32.8, 26), (39.2, 26), (38, 29.6), (34, 29.6)], PELE[0])
    z.q.pinta(z.q.mascara(disco(*z.p(36, 37.4), 4 if z.forte else 3.2)), K[2]); z.q.pinta(z.q.mascara(estrela(*z.p(36, 37.4), 5 if z.forte else 3.8, .36)), 'FFFFFF')
    rosto(z); s = o(.4) * .4
    z.placa(z.pp([(29.4, 25.6), (26, 22.4), (22.6, 23.4 + s), (24.4, 18), (21.6, 14.6 + s), (26, 12), (26.6, 7.4 + s), (31, 8), (34.6, 4 + s), (37, 7), (42, 5.6 + s), (42.6, 9.6), (45.8, 12.6 + s), (44, 16), (44.4, 21.4 + s), (41.8, 17.6), (40.6, 13.8), (39, 16.8), (36.6, 13.4), (33.6, 17), (32.2, 15.6), (30.6, 20)]), H, 1.4, 1.8, solto=True)
    for l in ([(35, 7.6), (30.6, 10.6), (27.6, 18)], [(39, 8), (41.6, 10.6), (43, 15)]): z.q.pinta(z.q.mascara(fita(z.pp(l), .5, 1.3)), H[0])
    olho_ = ['.........', 'l..l.l..l', '.ll...ll.'] if not z.forte else ['.........', 'eeel.leee', '.ll...ll.']
    return z.fim([(32, 18, olho_ + ['.........', '.........', '....bb...'], {'l': '3A1428', 'e': 'FFD0E8', 'b': PELE[0]}), (31, 10, ['m.........m', '.mm.ljl.mm.', '...mmjmm...'], {'d': M[0], 'm': M[1], 'l': M[2], 'j': 'FF5C9C'})])


def quadro(v, t, corre=False, tiro=0, forte=False):
    if v == 3: return corpo(v, t, corre, tiro, forte).imagem()
    i = fundo(v, t, forte).contorno(DEUS[v]['linha']).imagem(); i.alpha_composite((sol, cometa, nebulosa)[v](Pose(v, t, corre, tiro, forte)).imagem()); return i


def folha(v):
    g = 64 if v < 3 else 40; s = Image.new('RGBA', (g * 6, g * 6))
    for l in (0, 1):
        for k in range(4): s.paste(quadro(v, k / 4, forte=l), (k * g, l * 3 * g))
        for k in range(6): s.paste(quadro(v, k / 6, True, forte=l), (k * g, (l * 3 + 1) * g))
        s.paste(quadro(v, .25, tiro=1, forte=l), (0, (l * 3 + 2) * g))
    n = 'hero' + ('' if v == 3 else f'-{v}')
    for l in (0, 1): confere(s.crop((0, l * 3 * g, g, (l * 3 + 1) * g)), n + ' transformado' * l)
    s.save(D / (n + '.png'))


if __name__ == '__main__': [folha(v) for v in range(4)]
