# Vórtice Cero · fase 5: ASALTO AÉREO (mar abierto y nubes; escuadras de jets; jefe: RODAS II)
#   .  mar (COLBK)   d  gris (jets)   w  blanco   g  azul claro
from comun import S, base, objeto, ANCHO
NOMBRE = "ASALTO AEREO"
COLORES = (0x82, 0x06, 0x0E, 0x86, 0x44)
VARIANTES = (0, 1, 2, 0, 3, 1, 0, 2)
CH = {}
def ch(n, t): CH[n] = S(t)
ch('G0', '.... .... .... .... .... .... .... ....')
ch('G1', '.... .... .gg. .... .... .... .... ....')
ch('G2', '.... .... .... .... .... ...g g... ....')
ch('G3', 'g... .... .... .... .... .... .... ..gg')
ch('T1', '..ww .www wwww wwww gwww wwww wwww .www')
ch('T2', 'w... ww.. www. wwww wwww wwwg wwww www.')
ch('T3', 'gwww .gww ..gg .... .... .... .... ....')
ch('T4', 'wwgg wgg. gg.. .... .... .... .... ....')

def mar(nubes):
    t = base(16, via=False)
    for (x, y) in nubes: objeto(t, x, y)
    return t
TRAMOS = {
    'mar': mar([(4, 3), (30, 11)]),
    'nubes': mar([(2, 1), (4, 2), (6, 1), (27, 6), (29, 7), (31, 6), (12, 12), (14, 13)]),
    'banco': mar([(18, 2), (20, 3), (22, 2), (3, 9), (35, 10), (33, 11)]),
    'arena': mar([]),
}
RECORRIDO = ['mar', 'nubes', 'mar', 'banco', 'nubes', 'mar', 'banco', 'nubes',
             'mar', 'banco', 'nubes', 'mar', 'banco', 'nubes', 'mar', 'arena']
ENEMIGOS = []
def e(tr, fy, x, tipo): ENEMIGOS.append((tr, fy, x, tipo))
# formaciones (dx en píxeles, dy en filas hacia atrás). Cada jet ocupa 3 x 3 celdas: dos jets nunca
# comparten celda si se separan 12 píxeles en x o 3 filas en y (y van todos al mismo paso).
FORMAS = {
    'V':        [(0, 0), (-12, 3), (12, 3), (-24, 6), (24, 6)],
    'cuña':     [(0, 0), (-12, 3), (12, 3)],
    'linea':    [(-36, 0), (-12, 0), (12, 0), (36, 0)],
    'columna':  [(0, 0), (0, 3), (0, 6), (0, 9)],
    'diagonal': [(-24, 0), (-12, 1), (0, 2), (12, 3), (24, 4)],
    'pareja':   [(-12, 0), (12, 0)],
    'solo':     [(0, 0)],
}
def escuadra(tr, fy, x0, forma, tipo='JET'):
    for (dx, dy) in FORMAS[forma]:
        e(tr, fy - dy, max(0, min(144, x0 + dx)), tipo)
# JET baja recto, JETD/JETI derivan a derecha/izquierda, JETC (solo o en pareja) persigue a la nave
plan = [(1, 'cuña', 76, 'JET'), (2, 'pareja', 40, 'JETD'), (3, 'linea', 76, 'JET'),
        (4, 'solo', 30, 'JETC'), (4, 'solo', 120, 'JETC'), (5, 'V', 76, 'JET'),
        (6, 'diagonal', 52, 'JETD'), (7, 'columna', 40, 'JET'), (7, 'columna', 112, 'JET'),
        (8, 'cuña', 100, 'JETI'), (9, 'pareja', 76, 'JETC', 3), (9, 'linea', 76, 'JET'),
        (10, 'V', 52, 'JETD'), (11, 'diagonal', 100, 'JETI'), (12, 'columna', 76, 'JET'),
        (12, 'solo', 24, 'JETC'), (13, 'V', 100, 'JETI'), (14, 'linea', 76, 'JET'), (14, 'pareja', 76, 'JETC', 3)]
for p in plan: escuadra(p[0], p[4] if len(p) > 4 else 12, p[1 + 1], p[1], p[3])
ANDABLE = set()
