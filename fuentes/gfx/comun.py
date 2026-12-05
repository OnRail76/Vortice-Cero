# Vórtice Cero · piezas comunes para construir las fases 2-4.
# Cada fase define sus caracteres con los MISMOS nombres (G0-G3 suelo, V* calzada vertical,
# H* calzada horizontal, B* edificios, T1-T4 objeto de 2x2, P* explanada, FN valla) y aquí se
# montan los tramos de 16 filas x 40 caracteres.
ANCHO = 40

def S(txt):
    f = txt.split()
    assert len(f) == 8 and all(len(x) == 4 for x in f), txt
    return f

HIERBA = ['G0', 'G1', 'G2', 'G3']

def base(n, via=True, x0=16):
    t = []
    for y in range(n):
        r = ['G0'] * ANCHO
        if via:
            r[x0:x0 + 8] = ['VL', 'VA', 'VM', 'VC', 'VA', 'VM', 'VA', 'VR']
            if y % 3 == 1: r[x0 + 2] = 'VA'
        t.append(r)
    return t

def edificio(t, x0, y0, w, hgt, vent=()):
    for y in range(hgt):
        for x in range(w):
            if y == 0: c = 'B7' if x == 0 else ('B9' if x == w - 1 else 'B8')
            elif y == hgt - 1: c = 'B1' if x == 0 else ('B3' if x == w - 1 else 'B2')
            else: c = 'B4' if x == 0 else ('B6' if x == w - 1 else 'B5')
            t[y0 + y][x0 + x] = c
        if y > 0 and x0 + w < ANCHO: t[y0 + y][x0 + w] = 'BS'
    if y0 + hgt < len(t):
        for x in range(w):
            if x0 + x + 1 < ANCHO: t[y0 + hgt][x0 + x + 1] = 'BT'
    for (vx, vy) in vent: t[y0 + vy][x0 + vx] = 'BV'

def objeto(t, x, y):
    t[y][x], t[y][x + 1], t[y + 1][x], t[y + 1][x + 1] = 'T1', 'T2', 'T3', 'T4'

def cruce(t, y, x0=16):
    for x in range(ANCHO):
        if x0 <= x < x0 + 8:
            t[y][x] = 'VA'; t[y + 1][x] = 'VA'
        else:
            t[y][x] = 'HT'
            t[y + 1][x] = 'HE' if x % 4 < 2 else 'HB'

def explanada(t, x0, y0, w, hgt):
    for y in range(hgt):
        for x in range(w):
            c = 'PA'
            if y == 0: c = 'PT'
            elif x % 3 == 0 and 0 < y < hgt - 1: c = 'PL'
            t[y0 + y][x0 + x] = c
    if y0 + hgt < len(t):
        for x in range(w): t[y0 + hgt][x0 + x] = 'FN'

def arena():
    """explanada del supertanque: asfalto de lado a lado en las 10 primeras filas"""
    t = base(16)
    for y in range(16):
        for x in range(ANCHO):
            if y < 11 or 2 <= x < 38: t[y][x] = 'VA'
        if y >= 11: t[y][2] = 'VL'; t[y][37] = 'VR'
        for x in (10, 29): t[y][x] = 'VC' if y % 2 == 0 else 'VA'
    for x in range(0, ANCHO): t[14][x] = 'HT' if 2 < x < 37 else t[14][x]
    return t

def convoy(e, tr, fy, desde_izq):
    for k in range(3):
        e(tr, fy, 2 + 20 * k if desde_izq else 146 - 20 * k, 'TANQUEH')

def patrulla(e, tr, fy, x):
    """tres droides en fila"""
    for k in range(3):
        e(tr, fy, min(148, x + 12 * k), 'ANDADOR')
