#!/usr/bin/env python3
"""CAR AtariMax 1 Mbit (tipo 41, 128 KB): banco 0 con el arranque y el cargador; el XEX desde el banco 1."""
import struct, sys, subprocess, os
cc, xex, out = sys.argv[1:4]
here = os.path.dirname(os.path.abspath(__file__))
x = open(xex, 'rb').read()
# ningún bloque puede caer en $A000-$B1FF (el cargador guarda lo alto en $0A00 + destino - $B200)
i = 2
while i < len(x):
    a, b = struct.unpack('<HH', x[i:i + 4])
    if a == 0xFFFF: i += 2; continue
    assert not (a < 0xB200 and b >= 0xA000), 'bloque $%04X-$%04X bajo el cartucho' % (a, b)
    i += 4 + b - a + 1
def asm(src, binf):
    subprocess.check_call([cc + '/ca65', '-I', here, '-o', '/tmp/_c.o', os.path.join(here, src)])
    subprocess.check_call([cc + '/ld65', '-t', 'none', '-o', binf, '/tmp/_c.o'])
asm('cart_stub.s', '/tmp/stub.bin')
st = bytearray(open('/tmp/stub.bin', 'rb').read())
assert len(st) <= 512
st[3:5] = struct.pack('<H', len(x))
open('/tmp/stub.bin', 'wb').write(st)
asm('cart0.s', '/tmp/cart0.bin')
img = bytearray(open('/tmp/cart0.bin', 'rb').read()) + x
assert len(img) <= 16 * 0x2000
img += b'\xff' * (16 * 0x2000 - len(img))
chk = sum(img) & 0xFFFFFFFF
open(out, 'wb').write(b'CART' + struct.pack('>II', 41, chk) + bytes(4) + img)
print('%s: AtariMax 1 Mbit, %d bancos con datos' % (out, (len(x) + 0x1FFF) // 0x2000 + 1))
