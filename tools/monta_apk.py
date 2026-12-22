#!/usr/bin/env python3
"""Coloca o Mod Leve no APK do jogo (so arm64). So usa a biblioteca padrao (Python 3.6+).

  python monta_apk.py jogo.apk jogo-mod.apk      -> APK pronto para ASSINAR
  python monta_apk.py jogo.apk mod.apk --separado -> idem, como outro app (fica ao lado do original)
  python monta_apk.py libil2cpp.so saida.so      -> so a biblioteca do jogo, ja ligada ao mod

A mudanca no libil2cpp.so e de poucos bytes: uma entrada informativa da tabela dinamica
(DT_RELACOUNT, que o Android ignora) passa a dizer "carregue tambem libmodleve.so".
"""
import os, struct, sys, zipfile

ALVO = 'lib/arm64-v8a/libil2cpp.so'
MOD = 'lib/arm64-v8a/libmodleve.so'
NOME = b'libmodleve.so\0'
NEEDED, STRTAB, SYMTAB, STRSZ, RELACOUNT = 1, 5, 6, 10, 0x6ffffff9


def liga(dados):
    b = bytearray(dados)
    if b[:5] != b'\x7fELF\x02':
        raise SystemExit('Este arquivo nao e um libil2cpp.so arm64.')
    phoff, = struct.unpack_from('<Q', b, 32)
    phsz, phn = struct.unpack_from('<HH', b, 54)
    seg = [struct.unpack_from('<IIQQQQQQ', b, phoff + i * phsz) for i in range(phn)]

    def off(v):
        for t, _, o, va, _, fs, _, _ in seg:
            if t == 1 and va <= v < va + fs:
                return v - va + o
        raise SystemExit('ELF inesperado.')
    dyn = next(s for s in seg if s[0] == 2)
    tags = {}
    for p in range(dyn[2], dyn[2] + dyn[5], 16):
        t, v = struct.unpack_from('<QQ', b, p)
        if t == 0:
            break
        tags.setdefault(t, (p, v))
        if t == NEEDED:
            tags.setdefault('libs', []).append(v)
    st, tam = off(tags[STRTAB][1]), tags[STRSZ][1]
    for v in tags['libs']:
        if b[st + v:st + v + len(NOME)] == NOME:
            return bytes(b)                      # ja estava ligado
    if RELACOUNT not in tags:
        raise SystemExit('Sem espaco na tabela dinamica (versao diferente do jogo?).')
    # nomes "mono_*" sao apelidos que o jogo nao usa: um deles vira o nome da nossa biblioteca
    sym, usados, i = off(tags[SYMTAB][1]), set(), 0
    while True:                                  # le ate a tabela de nomes deixar de fazer sentido
        if sym + i * 24 + 24 > len(b):
            break
        n = struct.unpack_from('<I', b, sym + i * 24)[0]
        if n >= tam:
            break
        usados.add(n)
        i += 1
    p = st
    while True:
        p = b.find(b'\0mono_', p, st + tam)
        if p < 0:
            raise SystemExit('Nao achei espaco para o nome da biblioteca.')
        a, f = p + 1 - st, b.index(b'\0', p + 1) - st
        if f - a >= len(NOME) and not any(a < u <= f for u in usados):
            break
        p += 1
    b[st + a:st + a + len(NOME)] = NOME
    struct.pack_into('<QQ', b, tags[RELACOUNT][0], NEEDED, a)
    return bytes(b)


# O nome novo tem o mesmo tamanho do antigo, entao da para trocar sem refazer as tabelas do Android.
PACOTE = 'com.Flanne.MinutesTillDawn.roguelike.shooting.gp', 'com.Flanne.MinutesTillDawn.roguelike.shooting.ml'
TITULO = b'\x14\x1420 Minutes Till Dawn\0', b'\x14\x14MOD 20 Min Till Dawn\0'


def separa(nome, d):
    a, b = (x.encode('utf-16le') for x in PACOTE)
    if nome == 'AndroidManifest.xml':
        if a not in d:
            raise SystemExit('Pacote do jogo diferente do esperado.')
        return d.replace(a, b)
    if nome == 'resources.arsc':
        if d.count(a) != 1 or d.count(TITULO[0]) != 1:
            raise SystemExit('Recursos do jogo diferentes do esperado.')
        return d.replace(a, b).replace(*TITULO)
    return d


def main():
    separado = '--separado' in sys.argv
    args = [x for x in sys.argv[1:] if x != '--separado']
    if len(args) != 2:
        raise SystemExit(__doc__)
    ent, sai = args
    if os.path.abspath(ent) == os.path.abspath(sai):
        raise SystemExit('Use um nome de saida diferente do original.')
    if not zipfile.is_zipfile(ent):
        with open(ent, 'rb') as f:
            novo = liga(f.read())
        with open(sai, 'wb') as f:
            f.write(novo)
        return print('Pronto:', sai)
    aqui = os.path.dirname(os.path.abspath(__file__))
    mod = next((c for c in (os.path.join(aqui, 'libmodleve.so'), os.path.join(aqui, '..', 'out', 'libmodleve.so')) if os.path.exists(c)), None)
    if not mod:
        raise SystemExit('Coloque o libmodleve.so na mesma pasta deste script.')
    with zipfile.ZipFile(ent) as z, zipfile.ZipFile(sai, 'w') as o:
        if ALVO not in z.namelist():
            raise SystemExit('Este APK nao tem ' + ALVO)
        for i in z.infolist():
            nome = i.filename.upper()
            if i.filename == MOD or (nome.startswith('META-INF/') and nome.endswith(('.RSA', '.DSA', '.EC', '.SF', 'MANIFEST.MF'))):
                continue                         # a assinatura antiga nao vale mais
            d = z.read(i)
            if separado:
                d = separa(i.filename, d)
            o.writestr(i, liga(d) if i.filename == ALVO else d, i.compress_type)
        with open(mod, 'rb') as f:
            o.writestr(MOD, f.read(), zipfile.ZIP_DEFLATED)
    print('Pronto:', sai, '- agora assine o APK.')


main()
