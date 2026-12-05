# Vórtice Cero · SUPERTANQUE (jefe final de las fases 1 a 4)
# 48 x 48 píxeles = 12 x 6 caracteres de ANTIC 4, dibujado sobre la explanada de asfalto.
#   .  verde del casco (es el color de fondo, COLBK)   d  oscuro   w  claro   g  gris (orugas, cañones)
#   R  rojo (núcleos y lanzamisiles; PF3 con el bit 7: en esas celdas no puede haber gris)
import math
W, H = 48, 48
g = [['.'] * W for _ in range(H)]

def put(x, y, c):
    if 0 <= x < W and 0 <= y < H: g[y][x] = c

def espejo(x, y, c):
    put(x, y, c); put(W - 1 - x, y, c)

# orugas (2 caracteres por lado): bloques grises con juntas oscuras
for y in range(H):
    for x in range(0, 8):
        if x in (0, 7) or y in (0, H - 1): c = 'd'
        elif (y // 4) % 2 == 0: c = 'g' if x not in (1,) else 'w'
        else: c = 'd' if x in (3, 4) else 'g'
        espejo(x, y, c)
# casco: contorno, chaflanes, líneas de paneles
for y in range(H):
    espejo(8, y, 'd')
for x in range(8, 24):
    espejo(x, 0, 'd'); espejo(x, H - 1, 'd')
    espejo(x, 1, 'w')
for k in range(4):                     # chaflanes arriba y abajo
    for x in range(8, 8 + 4 - k):
        espejo(x, k, 'd'); espejo(x, H - 1 - k, 'd')
for y in range(16, 19): espejo(9, y, 'w')
for x in range(9, 24):
    espejo(x, 17, 'd')
    espejo(x, 33, 'd')
for y in range(18, 33): espejo(19, y, 'd')

def nucleo(cx, cy, rx, ry):
    for y in range(int(cy - ry - 3), int(cy + ry + 4)):
        for x in range(int(cx - rx - 3), int(cx + rx + 4)):
            d = math.hypot((x - cx) / (rx + 2.2), (y - cy) / (ry + 2.6))
            e = math.hypot((x - cx) / (rx + 0.6), (y - cy) / (ry + 0.8))
            if e <= 1.0: put(x, y, 'R')
            elif d <= 0.85: put(x, y, 'w')
            elif d <= 1.05: put(x, y, 'd')

NUCLEOS = [(23.5, 9.5, 2.8, 3.8), (14.5, 25.0, 1.8, 2.8), (32.5, 25.0, 1.8, 2.8), (23.5, 39.0, 2.8, 4.0)]
for n in NUCLEOS: nucleo(*n)
# punto blanco de brillo en cada núcleo
for (cx, cy, rx, ry) in NUCLEOS: put(int(cx - rx / 2), int(cy - ry / 2), 'w')
# rejillas de ventilación a los lados del núcleo de arriba
for y in range(5, 14, 2):
    for x in range(11, 16): espejo(x, y, 'w')
    espejo(10, y, 'd')
# lanzamisiles: 2 x 3 puntos rojos en cada lado, arriba
for y in (21, 23, 25): pass
for (px, py) in [(10, 36), (12, 36), (14, 36), (10, 39), (12, 39), (14, 39), (10, 42), (12, 42), (14, 42)]:
    espejo(px, py, 'R'); espejo(px + 1, py, 'd')
# cañones dobles: salen por los lados del casco (sobre las orugas, en gris)
for y in (29, 31):
    for x in range(4, 9): espejo(x, y, 'w')
    espejo(3, y, 'd')
# rejilla central
for y in range(19, 31, 2):
    for x in range(21, 27): put(x, y, 'd')

JEFE = [''.join(r) for r in g]

if __name__ == '__main__':
    for r in JEFE: print(r)

# ---------------------------------------------------------------------------
# RODAS II (jefe de la fase 5): fortaleza volante, 48 x 48. Fuera de la silueta, mar (COLBK).
#   g  azul acero (PF2)   w  blanco   d  azul marino   R  rojo (ojo y brillos)
r = [['.'] * W for _ in range(H)]
def rp(x, y, c):
    if 0 <= x < W and 0 <= y < H: r[y][x] = c
def re_(x, y, c):
    rp(x, y, c); rp(W - 1 - x, y, c)
cx, cy = 23.5, 23.5
# placas en diagonal (alas) arriba y abajo, a cada lado
for k in range(10):
    for t in range(6):
        for (x, y) in ((6 + k + t, 4 + k), (6 + k + t, 43 - k)):
            re_(x, y, 'g' if t not in (0, 5) else 'd')
    re_(6 + k, 4 + k, 'w'); re_(6 + k, 43 - k, 'w')
# cuerpo octogonal
for y in range(10, 38):
    for x in range(12, 36):
        dx, dy = abs(x - cx), abs(y - cy)
        if dx + dy * 0.85 <= 19 and dx <= 12 and dy <= 14:
            rp(x, y, 'g')
            if dx + dy * 0.85 > 17.6 or dx > 11 or dy > 13: rp(x, y, 'd')
# anillo del núcleo y el ojo
for y in range(10, 38):
    for x in range(12, 36):
        d = math.hypot((x - cx) / 1.55, y - cy)
        if d <= 3.2: rp(x, y, 'R')
        elif d <= 4.6: rp(x, y, 'w')
        elif d <= 5.6: rp(x, y, 'd')
rp(22, 22, 'w')
# módulos laterales con barras de brillo rojo
for y in range(17, 31):
    for x in range(0, 10):
        c = 'g'
        if x in (0, 9) or y in (17, 30): c = 'd'
        if x in (6, 7) and 19 <= y <= 28: c = 'R'
        if x in (5, 8) and 19 <= y <= 28: c = 'd'
        if x == 1 and y % 3 == 0: c = 'w'
        re_(x, y, c)
    re_(10, y, 'd'); re_(11, y, 'w')
# torretas de arriba y abajo (cañones dobles)
for y in range(0, 10):
    for x in (20, 21, 26, 27):
        rp(x, y, 'w' if x in (20, 27) else 'd'); rp(x, H - 1 - y, 'w' if x in (20, 27) else 'd')
for x in range(19, 29):
    rp(x, 9, 'd'); rp(x, 38, 'd')
# puntas rojas de los módulos
re_(0, 23, 'R'); re_(0, 24, 'R')
RODAS = [''.join(f) for f in r]
# donde hay rojo no puede haber gris (mismo carácter): ese gris pasa a marino (marco del ojo y de los brillos)
for _cy in range(6):
    for _cx in range(12):
        _t = ''.join(r[_cy * 8 + y][_cx * 4 + x] for y in range(8) for x in range(4))
        if 'R' in _t:
            for y in range(8):
                for x in range(4):
                    if r[_cy * 8 + y][_cx * 4 + x] == 'g': r[_cy * 8 + y][_cx * 4 + x] = 'd'
RODAS = [''.join(f) for f in r]
NUCLEOS_RODAS = [(23.5, 23.5, 5.0, 3.5), (6.5, 23.5, 1.5, 6.0), (40.5, 23.5, 1.5, 6.0), (0.0, 23.5, 1.0, 1.0)]
