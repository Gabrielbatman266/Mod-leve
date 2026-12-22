#!/usr/bin/env python3
"""Confere se tudo que o main.cpp procura existe no dump do Cpp2IL (--output-as=diffable-cs).
Uso: python3 tools/verifica_dump.py <pasta DiffableCs>"""
import re, sys, pathlib
src = (pathlib.Path(__file__).parent.parent / 'jni/main.cpp').read_text(encoding='utf-8')
asm = dict(re.findall(r'#define (\w+) "([\w.-]+)\.dll"', src))
root, bad, n = pathlib.Path(sys.argv[1]), 0, 0
code = {}
for v, a, ns, name in re.findall(r'\bC\((\w+), (\w+), "([\w.]*)", "(\w+)"\)', src):
    f = root / asm[a] / ns.replace('.', '/') / (name + '.cs')
    n += 1
    if f.exists(): code[v] = f.read_text(encoding='utf-8')
    else: print('classe ausente:', f); bad += 1
for c, m, argc, t in re.findall(r'\bF\((\w+), (\w+), (\d), "([\w,]*)"\)', src):
    n += 1
    ok = False
    for args in re.findall(r'[ .]' + m + r'\(([^)]*)\) \{', code.get(c, '')):
        p = [x.strip().split(' ')[0] for x in args.split(',')] if args.strip() else []
        p = [{'int': 'Int32', 'float': 'Single', 'bool': 'Boolean', 'object': 'Object', 'string': 'String', 'byte[]': 'Byte[]'}.get(x, x) for x in p]
        ok |= len(p) == int(argc) and (not t or p[:t.count(',') + 1] == t.split(','))
    if not ok: print('metodo ausente:', c, m, argc, t); bad += 1
for c, f in re.findall(r'\bD\((\w{2,}), (\w+)\)', src):
    n += 1
    if not re.search(r'[ ]' + f + r'; //Field', code.get(c, '')): print('campo ausente:', c, f); bad += 1
print(f'{n} itens conferidos, {bad} ausentes')
sys.exit(bool(bad))
