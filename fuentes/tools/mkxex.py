#!/usr/bin/env python3
"""Une los ficheros de ld65 en un .xex; el RUNAD sale de la etiqueta «start» del .lbl"""
import sys, struct, re
base, lbl, out = sys.argv[1:4]
start = None
for l in open(lbl):
    m = re.match(r'al ([0-9A-F]+) \.start$', l.strip())
    if m: start = int(m.group(1), 16)
assert start, 'no encuentro start en ' + lbl
def seg(a, d): return struct.pack('<HH', a, a + len(d) - 1) + d
x = b'\xff\xff'
# primero el bloque que desconecta el BASIC (y su INITAD), luego todo lo demás
x += seg(0x0600, open(base + '.init', 'rb').read())
x += seg(0x02E2, struct.pack('<H', 0x0600))
for ext, a in (('main', 0x2000), ('titch', 0x8400), ('titsc', 0x8800), ('endch', 0x9800), ('endsc', 0x9C00), ('fdat', 0xB200), ('musa', 0x89A0), ('musb', 0x9DC0), ('musc', 0xBD00)):
    d = open(base + '.' + ext, 'rb').read()
    if not d: continue
    if ext == 'main': print('código + datos: $2000-$%04X (%d bytes)' % (0x2000 + len(d) - 1, len(d)))
    x += seg(a, d)
x += seg(0x02E0, struct.pack('<H', start))
open(out, 'wb').write(x)
print(out, len(x), 'bytes')
