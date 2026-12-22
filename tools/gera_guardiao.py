#!/usr/bin/env python3
"""Akin, Guardiao da Florada: heroi (normal e transformado), retrato, leques, efeitos (normal e 3 evolucoes) e o jardim que cobre a tela.
Uso: python3 tools/gera_guardiao.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from gera_efeitos import *
import gera_herois as H
import gera_deuses, gera_efeitos
from pixel import Tela, curva, fita, desloca

# Neste heroi a energia e feita de blocos lisos: nada de borda pontilhada, e o que se desfaz quebra em lascas inteiras
BAY[...] = .06 + .88 * np.abs(((TH / TAU * 14 + RR * .035) % 1) * 2 - 1)


def tinta(q, v, cor, corte=0.0, granula=0.0):
    for i, c in enumerate(cor): q[v > corte + (1 - corte) * (0, .2, .46, .76)[i]] = rgb(c)
    return q


gera_efeitos.tinta = tinta


def tela(): return Tela(N, N, 1, C + .5, C + .5)              # desenha em volta do meio do quadro; aqui o y cresce para baixo


def solta(t): return np.array(t.reduz().limpa().imagem())


def varre(q, menor=4):
    """apaga as ilhas com menos de `menor` pixels e troca o pixel perdido pela cor em volta"""
    m = q[..., 3] > 0; visto = ~m
    for y, x in zip(*np.nonzero(m)):
        if visto[y, x]: continue
        visto[y, x] = True; ilha = [(y, x)]
        for a, b in ilha:
            for c in range(max(0, a - 1), min(N, a + 2)):
                for d in range(max(0, b - 1), min(N, b + 2)):
                    if not visto[c, d]: visto[c, d] = True; ilha.append((c, d))
        if len(ilha) < menor:
            for a, b in ilha: q[a, b] = 0
    return q

D = P / 'guardiao'; D.mkdir(exist_ok=True)
FLOR = ['6A1E9A', 'F2509F', 'FFA6DA', 'FFFFFF']             # rosa de nebulosa: borda violeta, miolo branco
POLEN = ['9A3F0C', 'FFB01F', 'FFE870', 'FFFFFF']
SOL = ['7A2A06', 'FF8A1F', 'FFD23D', 'FFFBE0']             # evolucao 0
CIPO = ['3B1AA0', 'E0219A', 'FF7AD0', 'FFF0FF']            # evolucao 1
IMORTAL = ['8A5A1E', 'F2B8C8', 'FFE9C2', 'FFFFFF']         # evolucao 2: rosa-claro e ouro
FOLHA = ['0E3B2E', '1F7A54', '6FCF8E', 'E6FFE0']
GALHO = ['3A1F1A', '6B3B2A', '9C6242']
PALETA = {-1: (FLOR, POLEN), 0: (FLOR, SOL), 1: (CIPO, POLEN), 2: (IMORTAL, POLEN)}
CORES = dict(d='4E2C20', D='80502F', e='A66C44', h='AEB6D2', H='FFFFFF', r='FF2A3C', a='14101C', A='2A2438', j='4A4162', y='D9921E', Y='FFE07A', p='F0609A', P='FFB3D1', q='8A1C55', b='1C1726', B='3A3250')
H.COR.update(CORES)


def bez(a, b, c, n=16): return [tuple((1 - u) ** 2 * a[m] + 2 * u * (1 - u) * b[m] + u * u * c[m] for m in (0, 1)) for u in np.linspace(0, 1, n)]


def petala_sakura(q, x, y, a, t, cor, vira=1.0):
    """petala com o entalhe na ponta; vira (0..1) achata, como se girasse no ar"""
    v = max(.18, abs(vira)); forma = [(-1, 0), (-.55, -.36), (.1, -.58), (.72, -.46), (1, -.2), (.74, 0), (1, .2), (.72, .46), (.1, .58), (-.55, .36)]
    for e, c in ((1, cor[1]), (.72, cor[2])): poli(q, gira([(u * t * e + (1 - e) * t * .12, w * t * e * v) for u, w in forma], a, x, y), c)
    if t > 4: risco(q, *gira([(-t * .9, 0)], a, x, y)[0], *gira([(t * .3, 0)], a, x, y)[0], .8, [cor[1]] * 4)


def sakura(q, x, y, a, r, cor, meio=POLEN, n=5):
    for i in range(n): z = a + i * TAU / n; petala_sakura(q, x + r * .56 * math.cos(z), y + r * .56 * math.sin(z), z, r * .54, cor)
    if r > 5:
        for i in range(n): z = a + (i + .5) * TAU / n; ponto(q, x + r * .3 * math.cos(z), y + r * .3 * math.sin(z), max(.5, r * .06), meio[2])
    ponto(q, x, y, r * .15, meio[1])


# ------------------------------------------------------------------ retrato (o corpo fica em gera_deuses.py)
def retrato():
    """busto em 135x157 com pixel dobrado: mago jovem e serio, cabelo branco jogado para tras, manto preto e a energia rosa e amarela na mao"""
    q = Tela(135, 157); L = '1A1428'; PE = ('4A2430', '80452F', 'B4703F', 'DB9A5C'); CA = ('8C88B8', 'D2D4EC', 'FFFFFF'); RO = ('1C1829', '332E48', '5D5680'); RS = ('A8326C', 'F06AA8', 'FFC4DC'); OU = ('A85E18', 'F2A92A', 'FFE98A')
    def linha(p, w=1.2, h=L): q.pinta(q.mascara(fita(p, .4, .4, w)), h)
    def peca(p, tons, luz=2, sombra=3, dentro=None):                       # forma com contorno proprio
        m = q.mascara(p); g = m.copy()
        for d in range(0, 360, 30): g |= desloca(m, round(9 * math.sin(math.radians(d))), round(9 * math.cos(math.radians(d))))
        q.pinta(g, L); return q.forma(p, tons, luz, sombra, dentro=dentro)
    def mecha(a, b, c, w):
        """mecha pontuda: tres fios que nascem juntos e abrem na ponta, com um risco de sombra entre eles"""
        dx, dy = c[0] - a[0], c[1] - a[1]; l = math.hypot(dx, dy); nx, ny = -dy / l, dx / l; P = lambda p, n, u=0: (p[0] + nx * n + dx * u, p[1] + ny * n + dy * u)
        for n, corta, g in ((-.34, -.2, .62), (.36, -.3, .58), (0, 0, .8)): peca(fita([P(a, n * w * .55), P(b, n * w * .8), P(c, n * w * 1.25, corta)], w * g, .3, w * g * .66), CA, w * .1, w * .24)
        for n in (-.16, .16): linha([P(a, n * w, .12), P(b, n * w * .9), P(c, n * w * .5, -.3)], 1.5, CA[0])
    # cabelo de tras, jogado para a esquerda pelo vento
    for a, b, c, w in (((52, 60), (28, 82), (8, 118), 17), ((48, 50), (22, 62), (0, 88), 18), ((50, 40), (24, 42), (3, 54), 18), ((56, 30), (34, 20), (14, 20), 17), ((90, 58), (104, 78), (104, 104), 13)): mecha(a, b, c, w)
    # pescoco e manto preto
    peca([(55, 88), (84, 88), (87, 122), (70, 134), (51, 122)], (PE[0], PE[1], PE[2]), 1, 0); q.pinta(q.mascara([(54, 88), (85, 88), (84, 103), (70, 113), (55, 104)]), PE[0])
    corpo = peca(curva([(0, 158), (4, 136), (22, 122), (46, 114), (70, 150), (90, 114), (112, 122), (130, 136), (136, 158)]), RO, 3, 0)
    q.pinta(corpo & q.mascara([(0, 158), (0, 130), (24, 118), (34, 158)]), RO[0]); [linha(p, 2, RO[0]) for p in (((104, 124), (98, 140), (100, 157)), ((118, 130), (112, 146), (113, 157)))]
    peca([(46, 113), (53, 107), (72, 141), (67, 151)], RS, 1.4, 2); peca([(92, 113), (85, 106), (70, 137), (74, 151)], RS, 1.4, 2); peca([(38, 117), (47, 111), (73, 157), (50, 157)], RO, 1.6, 4); peca([(101, 117), (92, 111), (72, 157), (92, 157)], RO, 1.6, 3)
    m = peca(gera_deuses.disco(72, 149, 5), OU, 1.2, 1.6); q.pinta(m & q.mascara(gera_deuses.disco(73, 148, 2)), RS[1])
    # orelhas e rosto
    peca(curva([(43, 66), (37, 65), (39, 77), (45, 82)]), (PE[0], PE[0], PE[1]), 1, 0); peca(curva([(96, 66), (101, 65), (100, 77), (94, 82)]), (PE[1], PE[2], PE[3]), 1, 2)
    r = peca(curva([(42, 52), (56, 40), (84, 40), (97, 52), (96, 74), (88, 91), (73, 105), (67, 105), (52, 92), (43, 75)]), (None, PE[1], None), 0, 0)
    q.pinta(r & q.mascara([(70, 36), (100, 36), (100, 80), (76, 108), (70, 100), (76, 88), (71, 74)]), PE[2])               # metade iluminada
    q.pinta(r & q.mascara([(88, 74), (99, 66), (97, 80), (86, 94), (82, 90)]), PE[3]); q.pinta(r & q.mascara([(40, 36), (100, 36), (98, 58), (84, 55), (70, 61), (56, 56), (42, 63)]), PE[0])       # face acesa; sombra da franja
    q.pinta(r & q.mascara([(40, 60), (47, 74), (55, 92), (66, 107), (50, 96), (38, 76)]), PE[0])
    # olhos: iris grande acesa, palpebra pesada e sobrancelha baixa
    for s in (-1, 1):
        X = lambda v: 69.5 + s * v
        q.pinta(q.mascara([(X(7), 72), (X(11), 67), (X(23), 65), (X(23.5), 72), (X(18), 77), (X(10), 76)]), 'F4ECF4' if s > 0 else 'C4B4D0')
        q.pinta(q.mascara([(X(10.5), 66), (X(19.5), 65), (X(20), 73), (X(16), 77.5), (X(11.5), 76)]), '9E1022'); q.pinta(q.mascara([(X(11.6), 70), (X(19), 70), (X(18.6), 73.4), (X(15.6), 76.6), (X(12.4), 75)]), 'FF2A3C'); q.pinta(q.mascara([(X(13), 74), (X(17.6), 74), (X(15.6), 76.6)]), 'FF9A7A')
        q.pinta(q.mascara([(X(14.2), 66), (X(16.6), 66), (X(16.6), 73), (X(14.2), 73)]), '2A0610'); q.pinta(q.mascara([(80.4 if s > 0 else 51.4, 67.4), (83.4 if s > 0 else 54.4, 67.4), (83.4 if s > 0 else 54.4, 70.4), (80.4 if s > 0 else 51.4, 70.4)]), 'FFFFFF')
        q.pinta(q.mascara([(X(5), 72), (X(9), 66), (X(17), 63), (X(28), 59.5), (X(24.5), 66), (X(17), 66.6), (X(10), 69)]), L); linha([(X(12), 78), (X(17), 79), (X(22.5), 75)], 1.3, PE[0])
        q.pinta(q.mascara([(X(4), 64.5), (X(7), 60), (X(26), 53), (X(25), 57), (X(8), 64)]), CA[2 if s > 0 else 0])
    q.pinta(q.mascara([(70, 76), (74, 86), (69, 88.6), (66, 86)]), PE[0]); q.pinta(q.mascara([(72, 80), (74.4, 86), (72, 86)]), PE[3])
    linha([(62, 95), (70, 93.6), (78, 95.6)], 2, L); q.pinta(q.mascara([(66, 98.4), (74, 98.4), (70, 100.4)]), PE[0])
    # topo e franja
    for a, b, c, w in (((62, 34), (50, 12), (38, 2), 19), ((74, 34), (72, 12), (66, 0), 19), ((86, 36), (94, 16), (96, 2), 18), ((92, 44), (110, 32), (122, 22), 17), ((94, 54), (110, 50), (120, 52), 14)): mecha(a, b, c, w)
    peca(curva([(40, 56), (42, 38), (56, 24), (76, 21), (92, 30), (99, 44), (98, 56), (84, 44), (68, 42), (52, 46)]), CA, 3, 4)
    for a, b, c, w in (((50, 36), (38, 56), (42, 84), 12), ((90, 36), (101, 54), (97, 82), 11), ((58, 32), (50, 48), (56, 64), 13), ((82, 32), (86, 46), (82, 60), 13), ((70, 30), (66, 48), (71, 68), 14)): mecha(a, b, c, w)
    for (x, y) in ((40, 70), (98.6, 68)): peca([(x - 4, y - 2), (x + 4, y - 3), (x + 4, y + 2), (x - 4, y + 3)], OU, .8, 1)
    # mao de energia: galaxia amarela cercada por fita de cometa
    x, y = 112, 128
    q.pinta(q.mascara(fita([(x - 26, y + 6), (x - 6, y + 17), (x + 20, y + 4), (x + 13, y - 17)], .6, 2, 7)), 'A0208C'); q.pinta(q.mascara(fita([(x - 24, y + 7), (x - 6, y + 16.4), (x + 19, y + 4), (x + 13, y - 15)], .4, 1.4, 4)), 'FF6CC0')
    q.pinta(q.mascara(gera_deuses.disco(x, y, 13)), '4A1A3A')
    for f, cor in ((1, 'B8501A'), (.72, 'FFB01F'), (.45, 'FFF0A8')):
        for i in range(5): z = i * TAU / 5 + .3; q.pinta(q.mascara(fita([(x + d * f * math.cos(z + d * .075), y + d * f * math.sin(z + d * .075)) for d in (2, 7, 12, 17)], 8 * f, .6)), cor)
    q.pinta(q.mascara(gera_deuses.estrela(x, y, 10, .4)), 'FFFFFF'); q.pinta(q.mascara(fita([(x - 20, y - 6), (x - 4, y - 14), (x + 13, y - 15)], .4, 2, 4)), 'FF6CC0')
    q.pinta(q.mascara(gera_deuses.estrela(x + 13, y - 17, 7)), 'FFFFFF')
    for x, y, a, r_ in ((12, 34, .5, 6), (122, 78, 2.2, 6), (16, 134, 1.1, 5), (114, 12, -.6, 5)):
        g = lambda u, v: (x + r_ * (u * math.cos(a) - v * math.sin(a)), y + r_ * (u * math.sin(a) + v * math.cos(a))); peca([g(-1, 0), g(0, -.6), g(1, -.35), g(.7, 0), g(1, .35), g(0, .6)], RS, .8, 1.4)
    i = q.reduz().limpa().contorno(L).imagem(); i.resize((270, 314), 0).crop((0, 0, 270, 313)).save(D / 'portrait.png')


# ------------------------------------------------------------------ leque de galho
def leque(v=-1):
    c, ouro = PALETA[v]; q = novo(); n = (5, 7, 5, 7)[v + 1]; ab = (.95, 1.12, .85, 1.2)[v + 1]; R = (22, 24, 23, 25)[v + 1]; base = ouro if v == 0 else c
    for i in range(n):
        a = -ab + 2 * ab * i / (n - 1); w = 1.35 * ab / (n - 1); p = [(6 * math.cos(a - w), 6 * math.sin(a - w)), (R * .86 * math.cos(a - w), R * .86 * math.sin(a - w)), (R * math.cos(a - w * .45), R * math.sin(a - w * .45)), (R * .88 * math.cos(a), R * .88 * math.sin(a)), (R * math.cos(a + w * .45), R * math.sin(a + w * .45)), (R * .86 * math.cos(a + w), R * .86 * math.sin(a + w)), (6 * math.cos(a + w), 6 * math.sin(a + w))]
        poli(q, [(x - 6, y) for x, y in p], base[1 + i % 2]); risco(q, 0, 0, R * .8 * math.cos(a) - 6, R * .8 * math.sin(a), 1, [base[0]] * 4)
    m = (np.hypot(X + 6, Y) > R * .62) & (np.hypot(X + 6, Y) < R * .72) & (q[..., 3] > 0); q[m] = rgb(base[3])
    for (x0, y0), (x1, y1), w in (((-24, -3), (-13, 1), 2.2), ((-13, 1), (2, 0), 2)): l = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / l * w, (x1 - x0) / l * w; poli(q, [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], GALHO[1]); poli(q, [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1, y1), (x0, y0)], GALHO[2])
    risco(q, -18, -1, -22, 7, 1.4, GALHO + GALHO[2:]); sakura(q, -21, 7, .3, 5.4, c); sakura(q, -4, 0, .9, 5.8, c if v != 0 else FLOR)
    if v == 1: [petala_sakura(q, -26 - 3 * i, -5 - 3 * i, 2.5, 3.6, c) for i in range(3)]
    if v == 2: poli(q, [(-30, -5), (-24, -6), (-23, -1), (-28, 0)], POLEN[1]); ponto(q, 15, 0, 2.2, POLEN[2])
    return q


# ------------------------------------------------------------------ golpes
def astro(q, x, y, r, c, a=0.0):
    """estrela de quatro pontas, fina"""
    if r < 2: return
    for k in range(4): z = a + k * TAU / 4; L = r * (1 if k % 2 == 0 else .7); poli(q, [(x + r * .2 * math.cos(z - 1.57), y + r * .2 * math.sin(z - 1.57)), (x + L * math.cos(z), y + L * math.sin(z)), (x + r * .2 * math.cos(z + 1.57), y + r * .2 * math.sin(z + 1.57))], c[1 + (r < 4)])
    ponto(q, x, y, max(.5, r * .24), c[3])


def flor_de_luz(q, R, a, c, cheio=1.0, oco=0.0):
    """energia em forma de sakura: brilho que vai do branco no miolo a borda violeta, sem contorno"""
    z = mod((TH - a) * 5) / 5; borda = R * (.62 + .38 * np.cos(z * 2.5) ** .8) * np.where(np.abs(z) < .09, .9, 1)
    v = np.clip(1.12 - RR / np.maximum(borda, .1), 0, 1); v = np.where((RR < R * oco) | (BAY > cheio), 0, v); return tinta(q, v, c, 0, .16)


def rajada(c, v):
    """leque abanado: meia-lua larga de vento que enche, abre e se desfaz em petalas"""
    out = []; rnd = np.random.default_rng(21); ps = [(rnd.uniform(-1.15, 1.15), rnd.uniform(.55, 1.05), rnd.uniform(0, TAU)) for _ in range(11)]
    for k in range(6):
        q = novo(); t = k / 5; r = 26 + 17 * min(1, t * 1.6); g = (9, 17, 19, 13, 8, 4)[k]; ab = (.6, 1.1, 1.3, 1.35, 1.35, 1.3)[k]
        for s in (1, -1): corte(q, r, s * -ab * .15, s * ab, g, c, s, max(0, t - .35) * 1.2) if k > 2 else corte(q, r, -ab, ab, g, c, 1, 0)
        for i in range(4): y = (-22, -8, 9, 24)[i]; risco(q, -34 + 24 * t + i % 2 * 7, y * (.7 + .3 * t), 4 + 26 * t, y, 1.4 * (1.1 - t), c)
        for a, d, z in ps: R = (12 + 33 * t) * d; k and (astro(q, R * math.cos(a), R * math.sin(a), 5 * (1.1 - t * .6), POLEN if z > 5 else c, z) if z > 2.4 else petala_sakura(q, R * math.cos(a), R * math.sin(a), z + t * 5, 5.6 * (1.1 - t * .55), c, math.cos(z + t * 6)))
        out.append(q)
    return out


def polen(o, c, v):
    """galaxia: bracos inteiros que afinam na ponta, giram e engolem estrelas; puxa tudo para o meio"""
    out = []; n = 6 if v == 0 else 5; e = lambda r, z: (r * math.cos(z), r * math.sin(z))
    for k in range(8):
        q = tela(); t = k / 8; g = t * TAU / n
        for cor, w, r1, dz in ((o[0], 13, 46, 0), (o[1], 9, 44, .03), (c[1], 3, 40, -.42), (o[2], 4.4, 38, .1), (o[3], 1.8, 30, .13)):       # do escuro para o claro
            for j in range(n):
                z = g + j * TAU / n + dz; p = [e(6 + (r1 - 6) * u, z - 2.1 * u ** .8) for u in (0, .2, .4, .6, .8, 1)]; q.pinta(q.mascara(fita(p, w, .5, w * .8)), cor)
        for j in range(n):                                                      # uma estrela por braco cai para o centro
            for f0, tam in ((0, 5), (.5, 3.6)): u = (t + f0) % 1; x, y = e(46 * (1 - u) + 8, g + j * TAU / n + .62 - 2.1 * (1 - u) ** .8); q.pinta(q.mascara(gera_deuses.estrela(x, y, tam * (.55 + .45 * math.sin(u * math.pi)))), o[3] if f0 else c[2])
        R = 12.5 + math.sin(t * TAU) * .8
        for r, cor in ((R + 1.6, o[0]), (R, o[1]), (R * .72, o[2])): q.pinta(q.mascara(gera_deuses.disco(0, 0, r)), cor)
        q.pinta(q.mascara(gera_deuses.estrela(0, 0, 10.5, .4)), o[3]); out.append(solta(q))
    return out


def chicote(c, v):
    """cometa: a cabeca dispara para a direita, duas fitas de energia se trancam atras dela e recolhem"""
    out = []; dour = POLEN if v != 0 else SOL
    for k in range(8):
        q = tela(); L = (.35, .78, 1, 1, .84, .6, .36, .15)[k]; amp = (12, 10, 8, 9, 11, 12, 9, 5)[k]; fase = k * 1.25; x1 = -46 + 80 * L; fio = []
        for j in (1, -1): fio.append([(-46 + 80 * L * i / 14, j * amp * math.sin(i / 14 * 6.6 * max(.5, L) + fase) * math.sin(min(1, i / 14 * 1.1) * math.pi * .92)) for i in range(15)])
        for w, cor in ((7.4, 0), (4.4, 1), (1.9, 2)):
            for p, par in zip(fio, (c, dour if v != 1 else c)): q.pinta(q.mascara(fita(p, .6, w)), c[0] if cor == 0 else par[cor])
        gota = lambda r, d: curva([(x1 + r, 0), (x1 + r * .55, -r * .82), (x1 - r * .5, -r * .9), (x1 - r * d, 0), (x1 - r * .5, r * .9), (x1 + r * .55, r * .82)])
        r = 11.5 if k < 6 else 8
        for f, cor in ((1, 0), (.8, 1), (.52, 2)): q.pinta(q.mascara(gota(r * f, 2.4)), c[cor])
        q.pinta(q.mascara(gera_deuses.estrela(x1, 0, 8.5 if k in (2, 3) else 6, .42)), 'FFFFFF')
        for i in range(5): u = (i * .618 + k * .13) % 1; q.pinta(q.mascara(gera_deuses.estrela(-44 + 74 * L * u, (15 + i % 2 * 4) * (1 if i % 2 else -1) * (.4 + .6 * u), 3.4 + i % 2)), (dour if i % 2 else c)[2])
        if v == 1: [q.pinta(q.mascara(fita([(x1 - 24, s_ * 15), (x1 - 10, s_ * 12), (x1 + 3, s_ * 3)], .5, 3)), c[2]) for s_ in (1, -1)]
        out.append(solta(q))
    return out


def florada(c, o, seed=4):
    """sakura de luz: acende no centro, abre inteira e se desfaz em estrelas"""
    out = []; rnd = np.random.default_rng(seed); ps = [(i * TAU / 16 + rnd.uniform(-.2, .2), rnd.uniform(.6, 1.05), rnd.uniform(0, 6)) for i in range(16)]
    for k in range(8):
        q = novo(); t = k / 7
        if k < 5: flor_de_luz(q, (14, 33, 45, 47, 47)[k], .31 + k * .06, c, (1, 1, 1, .75, .35)[k], (0, 0, 0, .28, .55)[k])
        if 0 < k < 4: flor_de_luz(q, (0, 15, 18, 13)[k], .31 + math.pi / 5 + k * .06, o)
        if k < 4: astro(q, 0, 0, (20, 24, 17, 9)[k], o, .2 * k)
        if k > 1: anel(q, 22 + 24 * min(1, t * 1.2), 4.5 * (1.1 - t), [c[0], c[1], o[2]], max(0, t * 1.3 - .4))
        if k > 1:
            for a, d, z in ps: d_ = 45 * d * (.4 + .6 * min(1, (t - .15) * 1.7)); x, y = d_ * math.cos(a + t * .5), d_ * math.sin(a + t * .5); astro(q, x, y, 5.5 * (1.15 - t), o if int(z * 7) % 3 == 0 else c, z) if int(z * 5) % 3 else petala_sakura(q, x, y, z + t * 4, 6.5 * (1.15 - t), c, math.cos(z + t * 7))
        out.append(q)
    return out


def constelacao(c, o):
    """amarelo e rosa juntos: as estrelas se ligam uma a uma, desenham uma sakura no chao e ela floresce"""
    out = []; pts = []
    for i in range(5): z = math.pi / 2 + i * TAU / 5; pts += [(16 * math.cos(z - TAU / 10), 16 * math.sin(z - TAU / 10)), (43 * math.cos(z - .3), 43 * math.sin(z - .3)), (36 * math.cos(z), 36 * math.sin(z)), (43 * math.cos(z + .3), 43 * math.sin(z + .3))]
    for k in range(8):
        q = novo(); t = k / 7; ate = min(20, (4, 11, 20, 20, 20, 20, 20, 20)[k])
        if 2 <= k <= 5: flor_de_luz(q, (30, 45, 47, 47)[k - 2], math.pi / 2, c, (.35, .8, .7, .3)[k - 2], (.0, .0, .2, .5)[k - 2])
        if 2 < k < 6: flor_de_luz(q, (22, 24, 14)[k - 3], math.pi / 2 + math.pi / 5, o, (1, .9, .5)[k - 3])
        if k < 7:
            for i in range(ate):
                p0, p1 = pts[i], pts[(i + 1) % 20]; e = 1 + max(0, k - 4) * .04; risco(q, p0[0] * e, p0[1] * e, p1[0] * e, p1[1] * e, 1.6 if k < 5 else .9, [(o if i % 4 in (1, 2) else c)[1 + (k > 1)]] * 4)
        for i in range(ate): x, y = pts[i]; e = 1 + max(0, k - 4) * .04; astro(q, x * e, y * e, (6.5 if i == ate - 1 and k < 3 else 4.6) * (1 if k < 5 else 1.5 - t), o if i % 4 in (1, 3) else c, k * .3)
        if k in (3, 4): astro(q, 0, 0, 26 - 8 * (k - 3), o, 0)
        if k > 4: anel(q, 30 + 15 * (t - .5) * 2, 3 * (1.2 - t), [c[0], c[1], o[2]], t - .4)
        out.append(q)
    return out


def redemoinho(c, o):
    """tornado visto de lado: aneis achatados, escuros atras e claros na frente, com o brilho correndo"""
    out = []
    for k in range(8):
        q = tela(); t = k / 8; an = []
        for i in range(6): an.append((3.5 * math.sin(t * TAU + i * .9), 38 - i * 14.5, 6 + i * 7.2))
        arco = lambda i, a, b: [(an[i][0] + an[i][2] * math.cos(a + (b - a) * u / 8), an[i][1] + an[i][2] * .3 * math.sin(a + (b - a) * u / 8)) for u in range(9)]
        for i in range(6): q.pinta(q.mascara(fita(arco(i, math.pi, TAU), 2, 2, 3 + i * .5)), c[0])
        for i in range(6):
            w = 3.4 + i * .9; q.pinta(q.mascara(fita(arco(i, -.25, math.pi + .25), 1, 1, w + 2)), c[0]); q.pinta(q.mascara(fita(arco(i, -.1, math.pi + .1), .6, .6, w)), c[1])
            z = ((t * 2 + i * .23) % 1) * math.pi; q.pinta(q.mascara(fita(arco(i, max(0, z - .8), min(math.pi, z + .8)), .5, .5, w * .62)), c[2]); q.pinta(q.mascara(fita(arco(i, max(0, z - .35), min(math.pi, z + .35)), .5, .5, w * .4)), c[3])
        for i in range(5): u = (i / 5 + t) % 1; z = t * TAU + i * 2.4; w = 8 + u * 36; q.pinta(q.mascara(gera_deuses.estrela(w * math.cos(z), 40 - 76 * u, 4.4)), (o if i % 2 else c)[2])
        out.append(solta(q))
    return out


def explosao(c, o):
    """transformacao: coluna de luz, coroa de petalas e onda dourada"""
    out = []; rnd = np.random.default_rng(12); ps = [(i * TAU / 20 + rnd.uniform(-.1, .1), rnd.uniform(.7, 1.05), rnd.uniform(0, 6)) for i in range(20)]
    for k in range(8):
        q = novo(); t = k / 7; w = (3, 10, 15, 12, 8, 4, 0, 0)[k]
        if k < 2:
            for i in range(12): z = i * TAU / 12; r = 46 - 18 * k; risco(q, r * math.cos(z), r * math.sin(z), (r - 16) * math.cos(z), (r - 16) * math.sin(z), 2.4, o)
        else: anel(q, 10 + 36 * min(1, t * 1.15), 7 * (1.1 - t), o, max(0, t * 1.4 - .6)); anel(q, 4 + 32 * min(1, t * 1.1), 4 * (1.1 - t), c[:3], max(0, t * 1.4 - .5))
        if w: tinta(q, np.where(Y > -16, np.clip(1 - np.abs(X) / w, 0, 1) * np.clip(1.4 - (Y + 16) / 70, 0, 1) * (BAY < (50 - Y) / 28) * (np.hypot(X, Y + 6) > 0), 0), [o[1], o[2], o[3], 'FFFFFF'])
        for a, d, z in ps if k > 1 else (): r = 46 * d * (1 - (1 - t) ** 2); petala_sakura(q, r * math.cos(a), r * math.sin(a), a + t * 3, 7.5 * (1.15 - t), o if int(z * 9) % 3 == 0 else c, math.cos(z + t * 6))
        out.append(q)
    return out


def aura(c, o, larg, alt, estrelas, dupla):
    """chamas em linguas inteiras subindo por tras do corpo, e estrelas em orbita"""
    out = []
    for k in range(8):
        q = tela(); t = k / 8
        def linguas(L, A, cor, f):
            for i in range(5):
                x = (i - 2) * L * .42; h = A * (1 - abs(i - 2) * .2) * (.86 + .14 * math.sin(t * TAU + i * 2.1 + f)); b_ = 2.6 * math.sin(t * TAU + i * 1.7 + f)
                q.pinta(q.mascara(curva([(x - L * .32, 16), (x - L * .36, 16 - h * .35), (x + b_, 16 - h), (x + L * .36, 16 - h * .32), (x + L * .32, 16), (x, 19)])), cor)
        linguas(larg, alt, c[0], 0); linguas(larg * .8, alt * .76, c[1], .5)
        if dupla: linguas(larg * .62, alt * .52, o[1], 1.1); linguas(larg * .45, alt * .34, o[2], 1.6)
        q.a[q.mascara([(10.5 * math.cos(a), 2 + 15 * math.sin(a)) for a in np.arange(0, TAU, .1)])] = 0      # o corpo fica livre
        for i in range(estrelas): z = (i + t) * TAU / estrelas; x, y = larg * 1.15 * math.cos(z), 11 + larg * .34 * math.sin(z); q.pinta(q.mascara(gera_deuses.estrela(x, y, 4.6 if math.sin(z) > -.3 else 3)), (o if i % 2 else c)[2])
        out.append(solta(q))
    return out


def aura_flora(c, o): return aura(c, o, 24, 58, 6, True)
def aura_calma(c, o): return aura(c, o, 15, 34, 3, False)


def caindo(c):
    """uma petala perto da camera, balancando enquanto cai"""
    out = []
    for k in range(8): t = k / 7; q = novo(); x, y = 13 * math.sin(t * 5.2), 40 - 80 * t; petala_sakura(q, x, y, 1.1 * math.cos(t * 5.2) - .6, 9 * min(1, 5 * min(t + .08, 1.08 - t)), c, .35 + .65 * abs(math.cos(t * 4.6))); out.append(q)
    return out


def medidor(c, o):
    """flor no chao: acende uma petala a cada quinto da carga"""
    out = []
    for n in range(6):
        q = novo()
        for i in range(5):
            z = math.pi / 2 - i * TAU / 5; x, y = 11 * math.cos(z), -15 + 4.6 * math.sin(z); acesa = i < n
            petala_sakura(q, x, y, math.atan2(math.sin(z) * .45, math.cos(z)), 5.4, c if acesa else [c[0], c[0], '4A1838', c[0]], .6)
        if n == 5: ponto(q, 0, -15, 2, o[2])
        out.append(q)
    return out


def folha(v):
    c, o = PALETA[v]; a = rajada(c, v); voa = []
    for k in range(6):
        q = novo(); w_ = o if v == 0 else c; risco(q, -24, 2 * math.sin(k * TAU / 6), 0, 0, 3, w_); risco(q, -16, -2 * math.sin(k * TAU / 6), 0, 0, 1.6, [w_[2]] * 4)
        flor_de_luz(q, 7.5, k * TAU / 30, w_); astro(q, 0, 0, 8.5 if k % 2 else 6.5, w_, k * TAU / 24)
        voa.append(q)
    fimp = estouro(6, 34, o, 8, 9); rnd = np.random.default_rng(2)
    for k, q in enumerate(fimp):
        for i in range(9): z = i * TAU / 9 + .2; r = (8 + 6.4 * k); astro(q, r * math.cos(z), r * math.sin(z), 8 - k, c if i % 3 == 0 else o, k * .3)
    hit = brilho(16, c, 4)
    for k, q in enumerate(hit): [astro(q, (5 + 5 * k) * math.cos(z), (5 + 5 * k) * math.sin(z), 5 - k * .8, c if i % 2 else o, z) for i, z in enumerate(np.arange(5) * TAU / 5 + .3)]
    tiro = brilho(13, c, 3)
    for k, q in enumerate(tiro): [petala_sakura(q, (4 + 6 * k) * math.cos(z), (4 + 6 * k) * math.sin(z), z, 5 - k * .8, c) for z in (-.7, 0, .7)]
    au = aura_calma(c, o); ras = []
    for k in range(5): q = novo(); t = k / 5; [petala_sakura(q, (i - 1.5) * 6 * (1 + t * .5), -14 + (i % 3) * 3 * t, i + t * 3, 3.6 * (1 - t), (c, o, FOLHA)[i % 3]) for i in range(4)]; ras.append(q)
    ic = [novo()]
    if v < 0:
        i1 = polen(SOL, FLOR, 0)[2]; i2 = novo()
        for j in range(4):                                                  # quatro cometas em cruz
            z = j * TAU / 4 + .5; dx, dy = math.cos(z), math.sin(z); risco(i2, 2 * dx, 2 * dy, 36 * dx, 36 * dy, 6, CIPO); risco(i2, 6 * dx - 5 * dy, 6 * dy + 5 * dx, 32 * dx, 32 * dy, 2.4, CIPO); astro(i2, 32 * dx, 32 * dy, 9, CIPO, z)
        flor_de_luz(i2, 14, .3, CIPO); i3 = constelacao(IMORTAL, POLEN)[3]; ic = [moldura('3A1406', 'FFD23D', i1), moldura('2A0520', 'FF8AC0', i2), moldura('3A2030', 'FFE9C2', i3)]
    return [a, espelha(a), polen(o, c, v), chicote(c, v), voa, florada(c, o), redemoinho(c, o), fimp, hit, tiro, au, aura_flora(c, o), ras, ic, explosao(c, o), caindo(c), medidor(c, o), constelacao(c, o)]


# ------------------------------------------------------------------ o jardim: cobre a tela toda
def jardim():
    """8 quadros de 480x270 em ciclo: nebulosa rosa translucida, estrelas que piscam, galaxias ao longe, galhos nos cantos e petalas caindo"""
    W, A = 480, 270; col = lambda h, a: tuple(rgb(h)[:3]) + (a,); rnd = np.random.default_rng(77); b4 = np.tile(B, (A // 4 + 1, W // 4))[:A, :W]
    y, x = np.mgrid[0:A, 0:W]; borda = np.clip(np.hypot((x - W / 2) / (W / 2), (y - A / 2) / (A / 2)), 0, 1.4)      # mais forte nas bordas, claro no meio
    fundo = np.zeros((A, W, 4), np.uint8); nivel = np.clip((borda * 4.2 + b4).astype(int), 0, 5)
    def ruido(sem, passo):                                                  # nuvem suave
        g = np.random.default_rng(sem).random((A // passo + 3, W // passo + 3)); u, v = x / passo, y / passo; i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        return (g[j, i] * (1 - a) + g[j, i + 1] * a) * (1 - b) + (g[j + 1, i] * (1 - a) + g[j + 1, i + 1] * a) * b
    nuv = .5 * ruido(1, 90) + .3 * ruido(2, 42) + .2 * ruido(3, 20); nuv = np.clip((nuv - .28) / .44, 0, 1); nivel = np.clip((nuv * 4.4 + borda * .7 + b4 * .9 + .35).astype(int), 0, 6)
    for i, (h, a) in enumerate((('7A22B0', 128), ('A52CB0', 126), ('D93AA4', 126), ('FA50A2', 128), ('FF6CB4', 132), ('FF8CC8', 138), ('FFAEDC', 144))): fundo[nivel == i] = col(h, a)
    perto = np.hypot(x - W / 2, y - A / 2) + b4 * 10                       # clareira: o heroi e quem encosta nele ficam nitidos
    for r_, a in ((40, 82), (31, 68), (22, 56)): fundo[perto < r_, 3] = a
    for gx, gy, gr, inc, cor in ((112, 196, 34, .5, ('FFB01F', 'FFE870')), (372, 178, 26, .42, ('FFA6DA', 'FFFFFF')), (250, 40, 20, .38, ('FFB01F', 'FFFFFF'))):       # galaxias ao longe
        dx, dy = x - gx, (y - gy) / inc; dr = np.hypot(dx, dy); br = np.cos(2 * np.arctan2(dy, dx) + np.log(np.maximum(dr, 1)) * 5) * .5 + .5; v = np.clip(1 - dr / gr, 0, 1) * (.35 + .8 * br) + np.clip(1 - dr / (gr * .25), 0, 1)
        fundo[v > .28 + b4 * .5] = col(cor[0], 170); fundo[v > .62 + b4 * .5] = col(cor[1], 215)
    base = Image.fromarray(fundo); d = ImageDraw.Draw(base)
    def forma(d, x, y, a, t, h, al, vira): d.polygon([(x + u * math.cos(a) - w * vira * math.sin(a), y + u * math.sin(a) + w * vira * math.cos(a)) for u, w in ((-t, 0), (-.4 * t, -.45 * t), (.4 * t, -.55 * t), (t, -.22 * t), (.7 * t, 0), (t, .22 * t), (.4 * t, .55 * t), (-.4 * t, .45 * t))], fill=col(h, al))
    def flor_(x, y, r, g, al=205):
        for i in range(5): z = g + i * TAU / 5; forma(d, x + r * .6 * math.cos(z), y + r * .6 * math.sin(z), z, r * .55, ('FFB3D1', 'FFD3E4')[i % 2], al, 1)
        d.rectangle((x - 1, y - 1, x, y), fill=col('FFE07A', 255))
    def ramo(x, y, a, L, w):
        if L < 9: flor_(x, y, 6 + rnd.uniform(0, 3), rnd.uniform(0, 6)); return
        x2, y2 = x + L * math.cos(a), y + L * math.sin(a); d.line((x, y, x2, y2), fill=col('5A2440', 235), width=max(1, round(w)))
        if w > 2: d.line((x, y - w * .3, x2, y2 - w * .3), fill=col('8A3E5E', 235), width=1)
        for s in (-1, 1): ramo(x2, y2, a + s * rnd.uniform(.22, .6), L * rnd.uniform(.62, .8), w * .66)
        if L < 26: flor_(x2, y2, 5 + rnd.uniform(0, 3), rnd.uniform(0, 6))
    ramo(-6, 5, .26, 43, 9); ramo(W + 6, 3, math.pi - .28, 45, 9); ramo(-6, 96, -.5, 20, 4); ramo(W + 6, 104, math.pi + .45, 20, 4)
    for i in range(170): u = rnd.uniform(0, 1) ** 2.4; forma(d, rnd.uniform(0, W), A - 2 - 40 * u, rnd.uniform(0, 6), rnd.uniform(2, 4.4), ('F0609A', 'FFB3D1', 'FFD3E4', 'C93A7C')[rnd.integers(4)], 215, .6)         # tapete
    camadas = [(rnd.uniform(0, W), rnd.uniform(0, A), rnd.uniform(0, TAU), n, t, al) for n, t, al, q in ((1, 2.4, 150, 30), (1, 3.8, 205, 34), (2, 6, 235, 14)) for _ in range(q)]
    ceu = [(rnd.uniform(0, W), rnd.uniform(0, A), rnd.uniform(0, TAU), rnd.choice([0, 1, 1, 2, 4])) for _ in range(150)]
    s = Image.new('RGBA', (W * 2, A * 4)); quadros = []
    for k in range(8):
        im = base.copy(); d2 = ImageDraw.Draw(im); T = A + 30
        for i, (ex, ey, ef, et) in enumerate(ceu):                            # estrelas piscando
            b = .5 + .5 * math.sin(TAU * k / 8 + ef); c_ = col(('FFFFFF', 'FFE870', 'FFD3F0')[i % 3], int(90 + 165 * b)); L = round(et * b)
            d2.line((ex - L, ey, ex + L, ey), fill=c_); d2.line((ex, ey - L, ex, ey + L), fill=c_)
        for i, (ex, ey, k0) in enumerate(((60, 30, 0), (300, 60, 3), (420, 20, 5))):        # estrelas cadentes
            u = (k - k0) % 8
            if u < 3: px_, py_ = ex + 34 * u, ey + 15 * u; d2.line((px_ - 30, py_ - 13, px_, py_), fill=col('FFD3F0', 150), width=1); d2.line((px_ - 12, py_ - 5, px_, py_), fill=col('FFFFFF', 245), width=2)
        for x0, y0, f, n, t, al in camadas:                                   # cada petala anda um numero inteiro de telas/8: o ciclo fecha sem pulo
            u = k / 8; passo = T / 8 * n; irmas = [((y0 + passo * (u + j)) % T - 15, j) for j in range(8 // n)] if t < 3 else [((y0 + T / 2 * (u + j)) % T - 15, j) for j in range(2)]
            for yy, j in irmas[:2]:
                fase = f + TAU * u; forma(d2, (x0 + yy * .35 + 9 * math.sin(fase)) % (W + 20) - 10, yy, f + .9 * math.sin(fase), t, 'FFD3E4' if al < 200 else ('FFB3D1', 'FF8FBC', 'FFF0F6')[int(f * 3) % 3], al, .35 + .65 * abs(math.cos(fase / 2 + f)))
        s.paste(im, (k % 2 * W, k // 2 * A)); quadros.append(im)
    s.quantize(255, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(D / 'jardim.png', optimize=True)


# ------------------------------------------------------------------ dash
def vulto():
    """o que fica no lugar dele: o proprio corpo feito de petalas"""
    im = Image.open(D / 'hero.png').convert('RGBA'); out = []
    for k in range(8):
        f = np.array(im.crop((k % 4 * 40, 0, k % 4 * 40 + 40, 40))); luz = f[..., :3].astype(float) @ [.3, .59, .11]; q = novo(); c = np.zeros((40, 40, 4), np.uint8)
        for i, h in enumerate(FLOR): c[luz > (0, 60, 120, 200)[i]] = rgb(h)
        c[f[..., 3] == 0] = 0; q[28:68, 28:68] = c
        for i in range(7): u = (i / 7 + k / 8) % 1; petala_sakura(q, 17 * math.cos(i * 2.4 + u * 3), -15 + 36 * u, i + u * 6, 4.6 * math.sin(u * math.pi) + .5, FLOR, math.cos(i + u * 7))
        out.append(q)
    return out


def arranque():
    out = []
    for k in range(6):
        q = novo(); t = k / 5
        for i, y in enumerate((-12, -5, 2, 9)): risco(q, -10 - 30 * t - i % 2 * 5, y, 16 - 34 * t, y, 3 * (1 - t) + .6, FLOR)
        for i in range(10): z = math.pi + (i - 4.5) * .2; r = (8 + 36 * t) * (.7 + .3 * (i % 3) / 2); petala_sakura(q, r * math.cos(z), r * math.sin(z), z + t * 4 + i, 6.5 * (1.1 - t), POLEN if i % 4 == 0 else FLOR, math.cos(i + t * 5))
        out.append(q)
    return out


def pista():
    out = []
    for k in range(6): q = novo(); t = k / 5; [petala_sakura(q, 13 * math.cos(i * 2.4) * (.6 + .5 * t), -8 + 9 * math.sin(i * 2.4) - 5 * t, i + 3 * t, 5.6 * (1.05 - t), POLEN if i == 2 else FLOR, math.cos(i + 4 * t)) for i in range(6)]; out.append(q)
    return out


def icone_dash():
    q = novo(); q[RR < 47] = rgb(FLOR[2]); q[RR < 43] = rgb('3A0A28')
    for y, L in ((14, 26), (0, 36), (-14, 26)): risco(q, -36, y, -36 + L, y, 3.4, FLOR)
    sakura(q, 12, 0, .3, 22, FLOR); return q


def folha_dash():
    linhas = [vulto(), estouro(6, 30, FLOR, 9, 8), arranque(), pista(), [icone_dash()]]; s = np.zeros((N * len(linhas), N * 8, 4), np.uint8)
    for y, l in enumerate(linhas):
        for x, q in enumerate(l): s[y * N:y * N + N, x * N:x * N + N] = varre(q)
    Image.fromarray(s).save(D / 'hab.png', optimize=True)


if __name__ == '__main__':
    [gera_deuses.folha(v) for v in range(4)]; retrato(); jardim(); folha_dash()
    for v in range(-1, 3):
        g = Image.fromarray(leque(v)); g.crop(g.getbbox()).save(D / ('gun.png' if v < 0 else f'gun-{v}.png')); linhas = folha(v); s = np.zeros((N * len(linhas), N * 8, 4), np.uint8)
        for y, l in enumerate(linhas):
            for x, q in enumerate(l): s[y * N:y * N + N, x * N:x * N + N] = varre(q)
        Image.fromarray(s).save(D / ('fx.png' if v < 0 else f'fx-{v}.png'), optimize=True)
