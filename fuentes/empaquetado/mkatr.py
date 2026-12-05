#!/usr/bin/env python3
"""ATR de densidad simple (720 x 128) autoarrancable: cargador propio en los sectores 1-3 y el XEX desde el 4."""
import struct, sys
boot, xex, out = sys.argv[1:4]
b = bytearray(open(boot, 'rb').read()); x = open(xex, 'rb').read()
assert len(b) <= 384, len(b)
b[9:11] = struct.pack('<H', len(x))
b += bytes(384 - len(b))
img = bytearray(b) + x
img += bytes(720 * 128 - len(img))
assert len(img) == 720 * 128, 'no cabe'
par = len(img) // 16
open(out, 'wb').write(struct.pack('<HHHB', 0x0296, par & 0xFFFF, 128, par >> 16) + bytes(9) + img)
print('%s: %d sectores de juego' % (out, (len(x) + 127) // 128))
