# Vórtice Cero · pantalla de título arcade: logo en ANTIC 4
# Letras en rejilla de 6 x 8 «ladrillos». Cada ladrillo = 2 píxeles x 2 líneas (VÓRTICE)
# o 3 píxeles x 3 líneas (CERO). Valores: 1 = sombra (PF0), 2 = cuerpo (PF1, degradado por DLI),
# 3 = brillo (PF2).
LETRAS = {
'V': ['##..##', '##..##', '##..##', '##..##', '##..##', '.####.', '.####.', '..##..'],
'O': ['.####.', '######', '##..##', '##..##', '##..##', '##..##', '######', '.####.'],
'R': ['#####.', '######', '##..##', '#####.', '####..', '##.##.', '##..##', '##..##'],
'T': ['######', '######', '..##..', '..##..', '..##..', '..##..', '..##..', '..##..'],
'I': ['######', '######', '..##..', '..##..', '..##..', '..##..', '######', '######'],
'C': ['.#####', '######', '##....', '##....', '##....', '##....', '######', '.#####'],
'E': ['######', '######', '##....', '#####.', '#####.', '##....', '######', '######'],
'M': ['##..##', '######', '######', '##..##', '##..##', '##..##', '##..##', '##..##'],
'S': ['.#####', '######', '##....', '#####.', '.#####', '....##', '######', '#####.'],
'N': ['##..##', '###.##', '######', '######', '##.###', '##..##', '##..##', '##..##'],
'U': ['##..##', '##..##', '##..##', '##..##', '##..##', '##..##', '######', '.####.'],
'P': ['#####.', '######', '##..##', '######', '#####.', '##....', '##....', '##....'],
'L': ['##....', '##....', '##....', '##....', '##....', '##....', '######', '######'],
'D': ['#####.', '######', '##..##', '##..##', '##..##', '##..##', '######', '#####.'],
'A': ['.####.', '######', '##..##', '##..##', '######', '######', '##..##', '##..##'],
}
ACENTO = ['...##.', '..##..']   # tilde de la Ó (encima de la letra)

def palabra(texto, sx, sy, sep):
    """devuelve una cuadrícula de valores 0-3"""
    ancho = len(texto) * (6 * sx + sep) - sep + 1
    alto = (8 + 3) * sy + 1          # 3 filas de ladrillos arriba para la tilde
    g = [[0] * ancho for _ in range(alto)]
    for i, ch in enumerate(texto):
        base = ch.replace('Ó', 'O')
        dib = [' ' * 6] * 3 + LETRAS[base]
        if ch == 'Ó': dib[0:2] = ACENTO
        ox = i * (6 * sx + sep)
        for fy, fila in enumerate(dib):
            for fx, c in enumerate(fila):
                if c != '#': continue
                for yy in range(sy):
                    for xx in range(sx):
                        g[fy * sy + yy][ox + fx * sx + xx] = 2
    # sombra abajo-derecha y brillo arriba
    out = [r[:] for r in g]
    for y in range(alto):
        for x in range(ancho):
            if g[y][x] == 0:
                if (y > 0 and x > 0 and g[y - 1][x - 1] == 2) or (y > 0 and g[y - 1][x] == 2) or (x > 0 and g[y][x - 1] == 2):
                    out[y][x] = 1
            elif y == 0 or g[y - 1][x] == 0:
                out[y][x] = 3
    while 'Ó' not in texto and not any(out[0]): out.pop(0)
    return out

def logo(p1=('VÓRTICE', 2, 2, 3), p2=('CERO', 4, 4, 6)):
    """lienzo de 160 x N con dos palabras (por defecto «VÓRTICE» y «CERO» grande debajo)"""
    v = palabra(*p1)
    c = palabra(*p2)
    W = 160
    filas = []
    def pon(g, alto_bloque):
        x0 = (W - len(g[0])) // 2
        x0 -= x0 % 4                  # alineado a carácter: menos caracteres distintos
        lienzo = [[0] * W for _ in range(alto_bloque)]
        for y, r in enumerate(g):
            for x, val in enumerate(r):
                if 0 <= x0 + x < W: lienzo[y][x0 + x] = val
        return lienzo
    hv = ((len(v) + 7) // 8) * 8
    hc = ((len(c) + 7) // 8) * 8
    return pon(v, hv), pon(c, hc)
