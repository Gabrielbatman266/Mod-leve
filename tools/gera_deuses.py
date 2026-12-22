"""Corpo do Akin, desenhado com tools/pixel.py: hero.png (40x40) e as formas de deus, hero-0 a hero-2.png (64x64)."""
import math, pathlib
from PIL import Image
from pixel import Tela, curva, fita, confere

D = pathlib.Path(__file__).parent.parent / 'packs/guardiao'; TAU = math.tau
PELE = ('5B2C33', '8A4B35', 'BC7A4A')
# roupa, pano (capa por dentro), metal, cabelo: (sombra, base, luz)
DEUS = [
    dict(roupa=('B9855A', 'F3DDB0', 'FFFBE8'), calca=('5E2418', '8C3B1E', 'B85A24'), capa=('7A1E1E', 'B8341E', 'E8602A'), metal=('B8641A', 'F2A92A', 'FFE98A'), cabelo=('C79A86', 'F6E6D2', 'FFFFFF'), fundo=('6E2412', 'C8581A', 'F29A2A'), olho=('FFD23D', 'FFFFFF'), linha='3A1018', brilho='FFD23D'),
    dict(roupa=('14103C', '2A2268', '5148B0'), calca=('0E0A2A', '1C164A', '342C80'), capa=('3C1068', '7A1E98', 'C038B0'), metal=('6C7AC8', 'B8C8F8', 'FFFFFF'), cabelo=('9088D0', 'DAD8FA', 'FFFFFF'), fundo=('4A1890', 'B024A0', 'FF6CC8'), olho=('FF5CC8', 'FFFFFF'), linha='0A0620', brilho='FF8ADC'),
    dict(roupa=('9C86CC', 'E2D6F8', 'FFFFFF'), calca=('7A62B4', 'B8A4E4', 'E2D6F8'), capa=('8A2C80', 'D0509C', 'FF8CC0'), metal=('B87A28', 'F2BE48', 'FFF2A8'), cabelo=('C88CC0', 'F8DCEE', 'FFFFFF'), fundo=('A03C98', 'E070B0', 'FFB4D8'), olho=('FF3B7A', 'FFFFFF'), linha='3A1450', brilho='FFE0F0'),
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
    """deus flutuando: uma perna dobrada, a outra esticada, peito aberto; correndo, inclina e o pano voa"""
    q = Tela(64, 64) if v < 3 else Tela(40, 40, .62, .2, -.8); c = DEUS[v]; w = t * TAU; k = 3 if corre else 0; chao = v == 3 and not forte; L = 0 if not corre else .35 if chao else 1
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
    if v == 3: a = [(22.6, 33.4), (24, 29), (28, 27.4), (33, 29), (29, 33)]; e = [(38.8, 29.4), (42, 28.4), (43.6, 32), (40.6, 32.4)]; M = R
    elif v == 1: a = [(21.5, 33), (18, 25.5), (24, 28), (31, 28.6), (29.5, 33.4)]; e = [(38.4, 29), (42, 28), (47, 25.4), (44, 32.6), (40, 33)]
    elif v == 0: a = [(21, 33.6), (21.4, 28.6), (26, 26.8), (31, 28.8), (30, 33.2)]; e = [(38.6, 29), (42, 27.6), (45, 29.6), (44, 33), (40, 33)]
    else: a = [(20.4, 32.4), (23, 28), (28, 27), (31.4, 29.4), (27.6, 34), (24, 32)]; e = [(38.6, 29), (43, 27.4), (46, 31.4), (43, 31.6), (41, 33.6)]
    q.forma(PP(a), M, 1.2, 1.6); q.forma(PP(e), M, 1, 1.4)
    # cabeca
    m = q.forma(curva(PP([(28.6, 15), (35, 13), (41.2, 15.4), (41.6, 21), (39.6, 25.4), (36.6, 27.6), (32.4, 25.8), (29, 21.6)])), PELE, 0, 0); q.pinta(m & q.mascara(PP([(27, 12), (31.4, 12), (32.4, 22), (36, 28.4), (27, 29)])), PELE[0])
    q.pinta(m & q.mascara(PP([(38.6, 21.4), (43, 20), (43, 25), (39.4, 24.6)])), PELE[2])
    s = onda(.5) * .5; e = 3.4 if forte else 0                                 # mechas grandes, todas para tras
    q.forma(PP([(30.4, 25), (27.4, 22.6), (22.4, 24 + s), (24.6, 19.6), (19.6, 17 + s - e * .3), (24.8, 14.6), (22.6, 8.6 - e + s), (28.6, 9.8), (30.6, 3.6 - e + s), (34.6, 8), (40, 4.4 - e + s), (40.4, 9.4), (45.4, 10 - e * .4 + s), (42.6, 13.8), (43, 18.4), (40.2, 15.4), (38.4, 18), (36.6, 14.8), (33.4, 18.8), (32.4, 15.6), (30.4, 19)]), H, 1.5, 2.2)
    n = q.reduz().limpa()
    if v == 3:                                     # cabeca pequena: um olho sao dois pixels
        x, y = (round(z) for z in q.ponto(*P(35, 19.4))); n.carimba(x - 1, y - 1, ['sss.ss', '.o..o.', '.o..o.'], {'s': '2A1020', 'o': c['olho'][0]})
        n.contorno(c['linha']); return n.contorno(c['brilho'], cantos=True) if forte else n
    # rosto pixel por pixel: sobrancelha brava, dois olhos acesos, boca curta
    x, y = (round(z) for z in P(34, 19)); z = c['olho']
    n.carimba(x - 1, y - 1, ['ss.. ss', '.eo..eo', '.ee..ee', '.......', '....b..'], {'s': '2A1020', 'e': z[0], 'o': z[1], 'b': PELE[0]})
    # coroa
    x, y = (round(z) for z in P(30, 9)); t_ = {'d': M[0], 'm': M[1], 'l': M[2], 'j': c['capa'][2]} if v != 1 else {'d': '4A48B0', 'm': '7A86E0', 'l': 'FFF2A8', 'j': 'FF5CC8'}
    n.carimba(x, y - (2 if forte else 0), [['.....l.....', 'l...lml...l', 'ml..mjm..lm', 'mmlmmjmmlmm', '.dmmmdmmmd.'], ['l.........l', 'ml...l...lm', 'dml.lml.lmd', '.dmlmjmlmd.', '...dmmmd...'], ['...........', '.....l.....', '..l.lml.l..', '.lmlmjmlml.', '..d.dmd.d..']][v], t_)
    n.contorno(c['linha'])
    if forte: n.contorno(c['brilho'], cantos=True)
    return n


def quadro(v, t, corre=False, tiro=0, forte=False):
    if v == 3: return corpo(v, t, corre, tiro, forte).imagem()
    i = fundo(v, t, forte).contorno(DEUS[v]['linha']).imagem(); i.alpha_composite(corpo(v, t, corre, tiro, forte).imagem()); return i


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
