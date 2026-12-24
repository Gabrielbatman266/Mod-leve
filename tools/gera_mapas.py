#!/usr/bin/env python3
"""Monta os desenhos dos mapas (mapas/<id>/chao.png e coisas.png) e a lista de recortes no mapa.txt.
Uso: python3 tools/gera_mapas.py <pasta do Ninja Adventure Asset Pack> [id do mapa]

Os desenhos vem do Ninja Adventure Asset Pack, de Pixel-Boy e AAA (CC0): https://pixel-boy.itch.io/ninja-adventure-asset-pack
Aqui eles so sao recortados, recoloridos e juntados. Luzes, particulas, fogo e seta sao desenhados por este script.
Veja mapas/README.md.
"""
import math, pathlib, random, sys
import numpy as np
from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parent.parent / 'mapas'
T, LADO, COLS, LINS = 16, 256, 8, 4                # tile do pacote; pedaco de chao em pixels (16 unidades do jogo)
FONTES = {
    'nat': 'Backgrounds/Tilesets/TilesetNature.png', 'chao': 'Backgrounds/Tilesets/TilesetFloor.png', 'agua': 'Backgrounds/Tilesets/TilesetWater.png',
    'casa': 'Backgrounds/Tilesets/TilesetHouse.png', 'elem': 'Backgrounds/Tilesets/TilesetElement.png', 'ruina': 'Backgrounds/Tilesets/TilesetVillageAbandoned.png',
    'det': 'Backgrounds/Tilesets/TilesetFloorDetail.png', 'des': 'Backgrounds/Tilesets/TilesetDesert.png', 'camp': 'Backgrounds/Tilesets/tileset_camp.png',
    'bau': 'Items/Treasure/LittleTreasureChest.png', 'bauzao': 'Items/Treasure/BigTreasureChest.png',
}
folhas = {}


def folha(n):
    if n not in folhas: folhas[n] = np.asarray(Image.open(PACOTE / FONTES[n]).convert('RGBA')).copy()
    return folhas[n]


def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.uint8)


def tinge(a, mul, cinza=0.0, soma=(0, 0, 0)):
    """recolore: tira parte da cor (cinza) e multiplica pelo tom da area"""
    c = a[..., :3].astype(np.float32); l = (c @ np.array([.3, .59, .11], np.float32))[..., None]
    c = (c * (1 - cinza) + l * cinza) * np.array(mul, np.float32) + np.array(soma, np.float32)
    r = a.copy(); r[..., :3] = np.clip(c, 0, 255).astype(np.uint8); return r


def dobra(a):
    """Scale2x (EPX): dobra o desenho arredondando as diagonais, para o pixel ficar do tamanho do pixel do heroi"""
    v = a.view(np.uint32)[..., 0]; p = np.pad(v, 1, mode='edge'); c, l, d, b = p[:-2, 1:-1], p[1:-1, :-2], p[1:-1, 2:], p[2:, 1:-1]
    r = np.empty((v.shape[0] * 2, v.shape[1] * 2), np.uint32); ok = (c != b) & (l != d)
    r[0::2, 0::2] = np.where(ok & (l == c), l, v); r[0::2, 1::2] = np.where(ok & (c == d), d, v)
    r[1::2, 0::2] = np.where(ok & (l == b), l, v); r[1::2, 1::2] = np.where(ok & (b == d), d, v)
    return r.view(np.uint8).reshape(r.shape + (4,)).copy()


# ---------------------------------------------------------------- chao
def ruido(semente, freqs):
    """ruido que se repete a cada pedaco: assim todos os pedacos encaixam"""
    r = random.Random(semente); y, x = np.mgrid[0:LADO, 0:LADO] * (2 * math.pi / LADO); n = np.zeros((LADO, LADO))
    for f in freqs:
        for _ in range(3):
            a, b = r.randint(-f, f), r.randint(-f, f)
            if not a and not b: a = f
            n += np.sin(a * x + b * y + r.uniform(0, 6.28)) / (len(freqs) * 3)
    return n


def serra(semente, passo=4):
    """dentes da borda, em blocos de 2 pixels de altura"""
    r = np.random.default_rng(semente); return np.kron(r.uniform(-1, 1, (LADO // 2, LADO // passo)), np.ones((2, passo)))


class Pedaco:
    """um quadrado de chao; cantos = (cima-esq, cima-dir, baixo-esq, baixo-dir), 1 = area sombria"""
    def __init__(s, m, cantos, semente):
        s.m, s.r = m, random.Random(semente)
        t = (np.arange(LADO) + .5) / LADO; u, v = np.meshgrid(t, t); a, b, c, d = cantos
        f = (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v
        s.f = f + .1 * m['n1'] + .012 * m['serra'] if 0 < sum(cantos) < 4 else f
        s.somb = s.f > .5
        s.luz = np.where((m['n2'] > .2)[..., None], rgb(m['luz2']), rgb(m['luz'])); s.esc = np.where((m['n2'] > .2)[..., None], rgb(m['esc2']), rgb(m['esc']))
        s.a = np.where(s.somb[..., None], s.esc, s.luz).astype(np.uint8)
        s.a[(s.f > .478) & ~s.somb] = rgb(m['borda_luz']); s.a[(s.f >= .5) & (s.f < .516)] = rgb(m['borda_esc'])
        s.livre = np.ones((LADO // T, LADO // T), bool)
    def carimba(s, t, x, y, fundo, sombrio):
        """cola um tile sem a cor de fundo dele"""
        if sombrio: t = s.m['tom_esc'](t)
        else: t = s.m['tom_luz'](t)
        h, w = t.shape[:2]; f = (s.m['tom_esc'] if sombrio else s.m['tom_luz'])(np.append(rgb(fundo), 255).reshape(1, 1, 4).astype(np.uint8))[0, 0, :3]
        m = (t[..., 3] > 0) & (t[..., :3] != f).any(2); s.a[y:y + h, x:x + w][m] = t[..., :3][m]
    def mancha(s, elipses, faixas, dentro):
        """area irregular feita de elipses (x, y, rx, ry em tiles); faixas = (ate quantos pixels da borda, cor), de fora para dentro"""
        y, x = np.mgrid[0:LADO, 0:LADO]; d = np.full((LADO, LADO), -99.0)
        for cx, cy, rx, ry in elipses: d = np.maximum(d, (1 - np.hypot((x - cx * T) / (rx * T), (y - cy * T) / (ry * T))) * min(rx, ry) * T)
        d += s.m['n1'] * 16 + s.m['serra'] * .9; cor = dentro[y % dentro.shape[0], x % dentro.shape[1], :3]
        for ate, h in reversed(faixas): cor = np.where((d < ate)[..., None], rgb(h), cor)
        m = d > faixas[0][0] - 2; s.a[m] = cor[m]
        for j in range(LADO // T):
            for i in range(LADO // T): s.livre[j, i] &= not (d[j * T:j * T + T, i * T:i * T + T] > -8).any()
    def tufos(s, n):
        for _ in range(n * 6):
            x, y = s.r.randrange(0, LADO // T), s.r.randrange(0, LADO // T)
            if not s.livre[y, x] or n <= 0: continue
            z = s.somb[y * T:y * T + T, x * T:x * T + T]; f = s.f[y * T:y * T + T, x * T:x * T + T]
            if f.min() < .6 and f.max() > .4: continue
            s.livre[y, x] = False; n -= 1; e = bool(z.any()); ox, oy, fundo = s.m['tufo_esc' if e else 'tufo_luz']; k = s.r.randint(1, 4)
            s.carimba(folha('chao')[oy * T:oy * T + T, (ox + k) * T:(ox + k) * T + T], x * T, y * T, fundo, e)


def faz_chao(m):
    """32 pedacos: 0 a 13 = bordas entre as areas (combinacoes 1 a 14), depois os claros e os sombrios"""
    r = [Pedaco(m, (k & 1, k >> 1 & 1, k >> 2 & 1, k >> 3 & 1), 100 + k) for k in range(1, 15)]
    for i, f in enumerate(m['claros']): p = Pedaco(m, (0, 0, 0, 0), 200 + i); f(p); r.append(p)
    for i, f in enumerate(m['sombrios']): p = Pedaco(m, (1, 1, 1, 1), 300 + i); f(p); r.append(p)
    assert len(r) == COLS * LINS, len(r)
    a = np.zeros((LINS * LADO, COLS * LADO, 3), np.uint8)
    for i, p in enumerate(r): p.tufos(13); a[i // COLS * LADO:(i // COLS + 1) * LADO, i % COLS * LADO:(i % COLS + 1) * LADO] = p.a
    return Image.fromarray(a)


# ---------------------------------------------------------------- coisas
def corta(f, x, y, w, h, tom=None, px=False):
    k = 1 if px else T; a = folha(f)[int(y * k):int((y + h) * k), int(x * k):int((x + w) * k)].copy(); a[a[..., 3] == 0] = 0
    if tom: a = tom(a); a[a[..., 3] == 0] = 0
    ys, xs = np.nonzero(a[..., 3]); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def limpo(w, h): return np.zeros((h, w, 4), np.uint8)


def halo(d, cor, forca):
    """luz redonda em degraus, no estilo pixel art"""
    y, x = np.mgrid[0:d, 0:d] - (d - 1) / 2; r = np.hypot(x, y) / (d / 2); a = limpo(d, d); a[..., :3] = rgb(cor)
    a[..., 3] = np.select([r < .3, r < .55, r < .78, r < 1], [forca, forca * .62, forca * .34, forca * .14], 0).astype(np.uint8); a[a[..., 3] == 0] = 0; return a


def sombra(w, h):
    y, x = np.mgrid[0:h, 0:w]; r = np.hypot((x - (w - 1) / 2) / (w / 2), (y - (h - 1) / 2) / (h / 2)); a = limpo(w, h); a[..., :3] = rgb('1A1030'); a[..., 3] = np.where(r < 1, 90, 0); a[a[..., 3] == 0] = 0; return a


def desenha(linhas, cores):
    a = limpo(max(map(len, linhas)), len(linhas))
    for y, l in enumerate(linhas):
        for x, c in enumerate(l):
            if c in cores: a[y, x] = np.append(rgb(cores[c][:6]), int(cores[c][6:] or 'FF', 16))
    return a


FOGO = [["....o....", "...oo....", "...oyo...", "..ooyo.o.", "..oyyooo.", ".ooywyoo.", ".oywwwyo.", ".ooywyoo.", "..ooooo.."],
        [".....o...", "....oo...", "...ooyo..", ".o.oyyo..", ".oooyyoo.", ".ooywyyo.", ".oywwwyo.", ".ooywyoo.", "..ooooo.."],
        ["...o.....", "...oo....", "..oyo.o..", "..oyyoo..", ".oooyyoo.", ".oyywyoo.", ".oywwwyo.", ".ooywyoo.", "..ooooo.."]]
SETA = ["kk.......", "kykk.....", ".kyykk...", ".kyyyykk.", "..kywyyyk", ".kyyyykk.", ".kyykk...", "kykk.....", "kk......."]
PETALA = [["pp.", "pPp", ".pp"], [".p.", "pPp", ".p."], [".pp", "pP.", "p.."]]


def coisas_comuns(m):
    e = m['tom_esc']; ouro = {'k': '4A2430', 'y': 'FFC93C', 'w': 'FFF6C8'}; fogo = {'o': 'E8562A', 'y': 'FFB938', 'w': 'FFF3B0'}
    roxo = lambda a: tinge(a, (.72, .5, 1.12), .55, (14, 0, 34)); b, z = folha('bau'), folha('bauzao')
    return {
        'bau': [b[:, :16], b[:, 16:]], 'bau_sombrio': [roxo(b[:, :16]), roxo(b[:, 16:])], 'bau_ouro': [z[:, :16], z[:, 16:]],
        'fogo': [desenha(f, fogo) for f in FOGO], '!seta': [desenha(SETA, ouro)], '!sombra': [sombra(48, 18)],
        '!luz_quente': [halo(96, 'FFC36B', 120)], '!luz_area': [halo(96, m['luz_area'], 130)], '!nevoa': [m['nevoa']()],
        '!p0': [desenha(q, m['part_luz']) for q in m['part_forma']], '!p1': [desenha(q, m['part_esc']) for q in m['part_forma2']],
        '!faisca': [desenha(q, {'w': 'FFFFFF', 'y': 'FFE27A'}) for q in (["..y..", "..w..", "ywwwy", "..w..", "..y.."], [".....", "..y..", ".ywy.", "..y..", "....."], ["y...y", ".....", "..w..", ".....", "y...y"])],
        '!escuro': [np.full((8, 8, 4), 255, np.uint8)], '!cantos': [cantos(64, 32)],
    }


def cantos(w, h):
    """branco que so aparece perto das bordas; o mod pinta e estica ate o tamanho da tela"""
    y, x = np.mgrid[0:h, 0:w]; d = np.hypot((x + .5) / w * 2 - 1, (y + .5) / h * 2 - 1)
    a = np.full((h, w, 4), 255, np.uint8); a[..., 3] = 255 * np.clip((d - .6) / .8, 0, 1) ** 1.5; return a


def nevoa(cor):
    def f():
        w, h = 160, 56; y, x = np.mgrid[0:h, 0:w]; v = np.zeros((h, w))
        for cx, cy, rx, ry in ((44, 32, 42, 17), (84, 25, 40, 20), (118, 33, 40, 15), (70, 37, 60, 13)): v = np.maximum(v, 1 - np.hypot((x - cx) / rx, (y - cy) / ry))
        a = limpo(w, h); a[..., :3] = rgb(cor); a[..., 3] = np.select([v > .5, v > .28, v > 0], [70, 46, 22], 0); a[a[..., 3] == 0] = 0; return a
    return f


def junta(m):
    """poe todos os recortes em uma folha so: menos trocas de textura, mais leve no celular"""
    itens = []
    for n, qs in m['coisas'].items():
        for i, q in enumerate(qs if isinstance(qs, list) else [qs]):
            fixo = n.startswith('!'); itens.append((n.lstrip('!'), i, len(qs) if isinstance(qs, list) else 1, q if fixo else dobra(np.ascontiguousarray(q))))
    itens.sort(key=lambda t: (-t[3].shape[0], t[0], t[1])); W = 1024; x = y = 2; alto = 0; pos = {}
    for n, i, k, q in itens:
        h, w = q.shape[:2]
        if x + w + 2 > W: x, y, alto = 2, y + alto + 2, 0
        pos[n, i] = (x, y, w, h, k, q); x += w + 2; alto = max(alto, h)
    H = 256
    while H < y + alto + 2: H += 128
    a = limpo(W, H)
    for x, y, w, h, k, q in pos.values(): a[y:y + h, x:x + w] = q
    return Image.fromarray(a), [f'coisa={n};{"|".join(",".join(map(str, pos[n, i][:4])) for i in range(pos[n, 0][4]))}' for n, i in sorted(pos) if i == 0]


# ---------------------------------------------------------------- os dois mapas
def nada(p): pass
def pat(m, **k): m.update(k); return m


def cerejeiras():
    G, S = 'ADBC3A', 'B3957F'; luz = lambda a: tinge(a, (.80, .93, .86), 0, (0, 4, 6)); esc = lambda a: tinge(a, (.50, .44, .72), .45, (0, 0, 10)); lua = lambda a: tinge(a, (.80, .72, 1.08), .4, (8, 2, 22))
    c = lambda h, f: '%02X%02X%02X' % tuple(f(np.append(rgb(h), 255).reshape(1, 1, 4).astype(np.uint8))[0, 0, :3])
    e = lua; r = corta; folhagem = lambda a: tinge(a, (.62, .88, .95), 0, (0, 6, 4)); liso = lambda h: rgb(h).reshape(1, 1, 3); piso = lambda x, y, f: f(folha('chao')[y * T:y * T + T, x * T:x * T + T])
    agua = lambda *q: lambda p: p.mancha(q, ((1.5, c('74A334', luz)), (4, c('965340', luz)), (6, 'F4FBFF'), (11, c('5BB9D6', luz)), (15, c('66CCE4', luz))), liso(c('71DDEE', luz)))
    lama = lambda *q: lambda p: p.mancha(q, ((2, c('6E6066', esc)), (4, '9C86D8'), (10, '43307A')), liso('523B94'))
    trilha = lambda *q: lambda p: p.mancha(q, ((2, c('8FA52E', luz)), (4, c('BD7959', luz))), piso(1, 8, luz))
    cova = lambda *q: lambda p: p.mancha(q, ((2, c('8E7C73', esc)),), piso(12, 15, esc))
    return dict(luz=c(G, luz), luz2=c('A3B63A', luz), esc=c(S, esc), esc2=c('A78A78', esc), borda_luz=c('74A334', luz), borda_esc=c('8E7C73', lambda a: tinge(esc(a), (.8,) * 3)),
        tom_luz=luz, tom_esc=esc, tufo_luz=(0, 12, G), tufo_esc=(11, 19, S), luz_area='B58CFF', nevoa=nevoa('B9A6E8'),
        part_forma=PETALA, part_luz={'p': 'FFC2D4', 'P': 'FF8FB4'}, part_forma2=[["g"], ["gg", "gg"], ["g"]], part_esc={'g': 'C9FF7A'},
        claros=[nada, nada, nada, nada, trilha((8, 8.4, 6.6, 3.6), (8, 5, 2.4, 3)), agua((8, 7.6, 4.6, 3.2), (10, 9, 3.6, 2.6)), agua((4.5, 11, 2.8, 1.9)), trilha((8, 8, 3.6, 3.2)), trilha((5.5, 8, 3, 2.2), (10.5, 5, 2.6, 2)), trilha((8, 4, 2, 3.4), (7.4, 8, 1.8, 3.6), (8.4, 12, 2, 3.2)), trilha((8, 8, 5.4, 4.8))],
        sombrios=[nada, nada, lama((7.6, 8, 4.4, 2.9), (10, 7, 2.8, 2.2)), cova((8, 8, 6.4, 4.2)), cova((8, 8, 4.4, 5.2)), nada, lama((11.5, 11, 2.6, 1.9))],
        coisas={
            'cerejeira': r('nat', 0, 18, 3, 3), 'cerejeira2': r('nat', 14, 0, 2, 2), 'cerejeiras': r('nat', 12, 2, 4, 3), 'arvore': r('nat', 3, 18, 3, 3), 'outono': r('nat', 9, 18, 3, 3),
            'redonda': r('nat', 0, 0, 2, 2), 'pinheiro': r('nat', 2, 0, 2, 2), 'mata': r('nat', 4, 2, 4, 3), 'branca': r('nat', 6, 18, 3, 3),
            'moita': r('nat', 0, 10, 1, 1, folhagem), 'moita2': r('nat', 3, 10, 1, 1, folhagem), 'girassol': r('nat', 1, 11, 1, 1), 'tulipa': r('nat', 3, 11, 1, 1), 'margarida': r('nat', 6, 11, 1, 1), 'flores': r('det', 5, 2, 1, 1),
            'pedra': r('nat', 15, 14, 2, 2), 'pedrona': r('nat', 17, 14, 4, 3), 'pedrinha': r('nat', 17, 17, 1, 1), 'toco': r('nat', 2, 8, 2, 2), 'tronco': r('nat', 12, 14, 1, 2),
            'casa': r('casa', 0, 0, 4, 3), 'casa2': r('casa', 12, 0, 4, 3), 'loja': r('casa', 16, 0, 3, 3), 'torii': r('casa', 0, 5, 3, 2), 'poco': r('elem', 6, 2, 1, 1), 'carroca': r('elem', 2, 3, 2, 2),
            'barril': r('casa', 18, 14.5, 1, 1.5), 'caixote': r('casa', 19, 14, 1, 1), 'placa': r('elem', 6, 3, 1, 2), 'bandeira': r('casa', 23, 20, 1, 2), 'raposa': r('elem', 0, 1, 1, 1), 'lampiao': r('camp', 6, 5, 1, 2),
            'barraca': r('camp', 4, 0, 3, 3), 'fogueira': r('camp', 12, 5, 2, 2), 'banco': r('camp', 7, 7, 2, 1), 'barris': r('camp', 4, 6, 2, 2),
            'morta': r('nat', 4, 0, 2, 2, e), 'mortas': r('nat', 0, 5, 4, 3, e), 'lapide': r('elem', 4, 2, 1, 1, e), 'lapide2': r('elem', 5, 2, 1, 1, e), 'cruz': r('elem', 3, 2, 1, 1, e), 'tumulo': r('elem', 0, 5, 1, 2, e),
            'ruina': r('ruina', 0, 0, 4, 3, e), 'ruina2': r('ruina', 12, 6, 4, 5, e), 'coluna': r('ruina', 2, 3, 1, 3, e), 'coluna2': r('ruina', 3, 3, 1, 3, e), 'grade': r('casa', 150, 160, 70, 50, e, True), 'arco': r('casa', 29, 20, 3, 3, e),
            'rocha_s': r('nat', 21, 14, 2, 3, e), 'toco_s': r('nat', 0, 8, 2, 2, e), 'cristal': r('nat', 2, 14, 1, 1), 'cristais': r('nat', 7, 16, 2, 2), 'mato_s': r('nat', 4, 10, 1, 1, e),
        })


def oasis():
    G, S = 'FFAD5D', 'B3957F'; luz = lambda a: tinge(a, (.93, .90, .92), .06, (0, 2, 6)); esc = lambda a: tinge(a, (.34, .48, .74), .5, (0, 4, 14)); lua = lambda a: tinge(a, (.60, .82, 1.12), .5, (4, 8, 24))
    c = lambda h, f: '%02X%02X%02X' % tuple(f(np.append(rgb(h), 255).reshape(1, 1, 4).astype(np.uint8))[0, 0, :3])
    e = lua; r = corta; folhagem = lambda a: tinge(a, (.62, .88, .95), 0, (0, 6, 4)); liso = lambda h: rgb(h).reshape(1, 1, 3); piso = lambda x, y, f: f(folha('chao')[y * T:y * T + T, x * T:x * T + T])
    agua = lambda *q: lambda p: p.mancha(q, ((2, c('EF914F', luz)), (4, c('B8693F', luz)), (6, 'FFFDF2'), (11, c('5BB9D6', luz)), (15, c('66CCE4', luz))), liso(c('71DDEE', luz)))
    lama = lambda *q: lambda p: p.mancha(q, ((2, c('6E6066', esc)), (4, '5FC9E8'), (10, '1F4E86')), liso('2A66A6'))
    praca = lambda *q: lambda p: p.mancha(q, ((2, c('EF914F', luz)), (4, c('FFBC75', luz))), liso(c('FFCB8D', luz)))
    cova = lambda *q: lambda p: p.mancha(q, ((2, c('8E7C73', esc)),), piso(12, 15, esc))
    gelo = lambda a: tinge(a, (.55, 1.0, 1.15), .7, (0, 10, 30))
    return dict(luz=c(G, luz), luz2=c('F9A555', luz), esc=c(S, esc), esc2=c('A78A78', esc), borda_luz=c('EF914F', luz), borda_esc=c('8E7C73', lambda a: tinge(esc(a), (.8,) * 3)),
        tom_luz=luz, tom_esc=esc, tufo_luz=(0, 5, G), tufo_esc=(11, 19, S), luz_area='5FE3FF', nevoa=nevoa('8FC7E8'),
        part_forma=[["pp"], ["p"], ["pPp"]], part_luz={'p': 'FFE3A8', 'P': 'FFFFFF'}, part_forma2=[[".g.", "gGg", ".g."], [".g.", "gGg", ".g."], ["g"]], part_esc={'g': '5FE3FF', 'G': 'E8FFFF'},
        claros=[nada, nada, nada, nada, praca((8, 8.4, 6.6, 3.6), (8, 5, 2.4, 3)), agua((8, 7.6, 4.6, 3.2), (10, 9, 3.6, 2.6)), agua((4.5, 11, 2.8, 1.9)), praca((8, 8, 3.6, 3.2)), praca((5.5, 8, 3, 2.2), (10.5, 5, 2.6, 2)), praca((8, 4, 2, 3.4), (7.4, 8, 1.8, 3.6), (8.4, 12, 2, 3.2)), praca((8, 8, 5.4, 4.8))],
        sombrios=[nada, nada, lama((7.6, 8, 4.4, 2.9), (10, 7, 2.8, 2.2)), cova((8, 8, 6.4, 4.2)), cova((8, 8, 4.4, 5.2)), nada, lama((11.5, 11, 2.6, 1.9))],
        coisas={
            'palmeira': r('des', 10, 10, 2, 2), 'palmeira2': r('des', 12, 10, 2, 2), 'palmeiras': r('des', 10, 4, 4, 3), 'palmeiras2': r('des', 10, 7, 4, 3), 'planta': r('des', 8, 10, 2, 2), 'cacto': r('nat', 10, 8, 1, 1), 'broto': r('des', 14, 10, 1, 1),
            'samambaia': r('nat', 5, 11, 1, 1), 'tulipa': r('nat', 3, 11, 1, 1), 'margarida': r('nat', 6, 11, 1, 1), 'ossinho': r('des', 19, 11, 1, 1),
            'pedra': r('nat', 15, 10, 2, 2), 'pedrona': r('nat', 17, 10, 4, 3), 'pedrao': r('nat', 21, 10, 2, 3), 'pedrinha': r('nat', 17, 13, 1, 1),
            'cupula': r('des', 0, 0, 3, 3), 'torre': r('des', 3, 0, 3, 5), 'casa': r('des', 6, 0, 4, 3), 'casarao': r('des', 6, 3, 4, 4), 'fonte': r('des', 8, 7, 2, 2), 'tenda': r('des', 2, 10, 2, 2), 'tenda2': r('des', 4, 10, 2, 2),
            'cesto': r('des', 6, 11, 1, 1), 'cesto2': r('des', 7, 11, 1, 1), 'arco': r('casa', 29, 20, 3, 3), 'placa': r('elem', 6, 3, 1, 2), 'poco': r('elem', 6, 1, 1, 1), 'bandeira': r('casa', 24, 20, 1, 2), 'pilar': r('casa', 0, 15, 1, 3),
            'barraca': r('camp', 4, 0, 3, 3), 'fogueira': r('camp', 12, 5, 2, 2), 'banco': r('camp', 7, 7, 2, 1), 'barris': r('camp', 4, 6, 2, 2),
            'cristal': r('nat', 1, 14, 1, 1, gelo), 'cristal2': r('nat', 2, 14, 1, 1), 'cristais': r('nat', 7, 16, 2, 2), 'cristais2': r('nat', 9, 14, 2, 2, gelo), 'caveira': r('des', 18, 11, 1, 1, e), 'chifres': r('des', 16, 10, 1, 1, e), 'costelas': r('des', 17, 11, 1, 1, e),
            'morta': r('nat', 4, 0, 2, 2, e), 'mortas': r('nat', 0, 5, 4, 3, e), 'rocha_s': r('nat', 21, 14, 2, 3, e), 'rochas_s': r('nat', 17, 14, 4, 3, e), 'coluna': r('ruina', 2, 3, 1, 3, e), 'coluna2': r('ruina', 3, 3, 1, 3, e), 'pilar_s': r('casa', 0, 19, 1, 3, e),
            'torre_s': r('des', 14, 4, 3, 6, e), 'muro_s': r('des', 17, 4, 3, 3, e), 'arco_s': r('casa', 29, 20, 3, 3, e), 'ruina': r('ruina', 0, 0, 4, 3, e),
        })


MAPAS = {'cerejeiras': cerejeiras, 'oasis': oasis}


def main():
    for nome in sys.argv[2:] or MAPAS:
        m = MAPAS[nome](); d = RAIZ / nome; d.mkdir(parents=True, exist_ok=True)
        m.update(n1=ruido(nome + 'a', (2, 3, 5)), n2=ruido(nome + 'b', (3, 5, 7)), serra=serra(7))
        m['coisas'] = {**coisas_comuns(m), **m['coisas']}
        faz_chao(m).quantize(128, dither=0).save(d / 'chao.png', optimize=True)
        im, linhas = junta(m); im.save(d / 'coisas.png', optimize=True)
        txt = d / 'mapa.txt'; velho = txt.read_text(encoding='utf-8') if txt.exists() else ''
        fica = velho.split('# recortes')[0].rstrip('\n')
        txt.write_text(fica + ('\n\n' if fica else '') + '# recortes de coisas.png (x,y,largura,altura de cada quadro), escritos por tools/gera_mapas.py\n' + '\n'.join(linhas) + '\n', encoding='utf-8')
        print(nome, im.size, [(f.name, f.stat().st_size) for f in d.iterdir()])


if __name__ == '__main__': PACOTE = pathlib.Path(sys.argv[1]); main()
