# Vórtice Cero · sprites
# Enemigos de tierra: caracteres compuestos sobre el terreno (ANTIC 4), 8 píxeles de ancho, hasta 16 de alto.
#   .  transparente (se ve el terreno)   d  PF0 oscuro   w  PF1 claro
#   R  LED rojo (PF3: el carácter lleva el bit 7; parpadea con el color)
# Cada dibujo se desplaza en tiempo de generación a las 4 posiciones dentro del carácter.

def S(txt):
    f = [l.strip() for l in txt.strip().split('\n')]
    assert all(len(x) == 8 for x in f) and len(f) <= 16, f
    return f

# tanque (como los del juego original): caja con orugas a los lados y torreta redonda con LED, cañón abajo
TANQUE_A = S('''
wdwddwdw
dwddddwd
wd.ww.dw
dw.RR.wd
wd.RR.dw
dw.ww.wd
wddddddw
dwddddwd
...dd...
...dd...
''')
TANQUE_B = S('''
dwddddwd
wdwddwdw
dw.ww.wd
wd.RR.dw
dw.RR.wd
wd.ww.dw
dwddddwd
wddddddw
...dd...
...dd...
''')
TANQUE = [TANQUE_A, TANQUE_B]

# tanque por las calles horizontales: el mismo de perfil, mirando a la derecha (el de la izquierda es su espejo)
TANH_R = [S('''
wdwdwdw.
dddddd..
d.ww.d..
d.RRwddd
d.RRwddd
d.ww.d..
dddddd..
dwdwdwd.
'''), S('''
dwdwdwd.
dddddd..
d.ww.d..
d.RRwddd
d.RRwddd
d.ww.d..
dddddd..
wdwdwdw.
''')]
TANH_L = [[f[::-1] for f in d] for d in TANH_R]

# torreta: base octogonal (contorno oscuro, anillo claro, LED en el centro) y cañón en 8 direcciones
#   0 arriba, 1 arriba-derecha, 2 derecha, 3 abajo-derecha, 4 abajo, 5 abajo-izquierda, 6 izquierda, 7 arriba-izquierda
_BASE = [
    '........',
    '........',
    '..dddd..',
    '.dwwwwd.',
    'dwwddwwd',
    'dwdRRdwd',
    'dwdRRdwd',
    'dwwddwwd',
    '.dwwwwd.',
    '..dddd..',
    '........',
    '........',
]
_CANON = {   # celdas del cañón: (x, y, color)
    0: [(3,0,'w'),(4,0,'w'),(3,1,'d'),(4,1,'d'),(3,2,'d'),(4,2,'d'),(3,3,'d'),(4,3,'d')],
    1: [(7,0,'w'),(6,1,'d'),(7,1,'d'),(5,2,'d'),(6,2,'d'),(5,3,'d')],
    2: [(6,5,'d'),(6,6,'d'),(7,5,'w'),(7,6,'w')],
    3: [(5,8,'d'),(5,9,'d'),(6,9,'d'),(6,10,'d'),(7,10,'d'),(7,11,'w')],
    4: [(3,8,'d'),(4,8,'d'),(3,9,'d'),(4,9,'d'),(3,10,'d'),(4,10,'d'),(3,11,'w'),(4,11,'w')],
    5: [(2,8,'d'),(2,9,'d'),(1,9,'d'),(1,10,'d'),(0,10,'d'),(0,11,'w')],
    6: [(1,5,'d'),(1,6,'d'),(0,5,'w'),(0,6,'w')],
    7: [(0,0,'w'),(1,1,'d'),(0,1,'d'),(2,2,'d'),(1,2,'d'),(2,3,'d')],
}
def _torreta(d):
    g = [list(f) for f in _BASE]
    for x, y, c in _CANON[d]: g[y][x] = c
    return S('\n'.join(''.join(f) for f in g))
TORRETA = [_torreta(d) for d in range(8)]

# andador: droide bípedo militar (8 x 8): cuerpo cúbico, gran ojo rojo, cápsulas laterales con luz, dos patas
# (solo el ojo es LED: cada luz roja obliga a recolorear el terreno de su celda)
ANDADOR = [S('''
.wwwwww.
.wddddw.
dwdRRdwd
wwdRRdww
dwddddwd
.wddddw.
.wwwwww.
..d..d..
..w..w..
.ww..d..
.....ww.
'''), S('''
.wwwwww.
.wddddw.
dwdRRdwd
wwdRRdww
dwddddwd
.wddddw.
.wwwwww.
..d..d..
..w..w..
..d..ww.
.ww.....
''')]

# jet enemigo (fase 5): caza de ala en flecha en picado (morro abajo), 12 x 12; toberas arriba que parpadean.
# Solo se mueve de 4 en 4 píxeles en x: un único dibujo de 12 de ancho.
def S12(txt):
    f = [l.strip() for l in txt.strip().split('\n')]
    assert all(len(x) == 12 for x in f) and len(f) <= 12, f
    return f
_JET = '''
...{0}....{0}...
..ddw..wdd..
..dwwwwwwd..
d.dwwddwwd.d
wddwwddwwddw
wwwwwwwwwwww
wwwwwddwwwww
.ddwwwwwwdd.
...dwwwwd...
....wwww....
....dwwd....
.....dd.....
'''
JET = [S12(_JET.format('R')), S12(_JET.format('w'))]

# power-up: tableta cuadrada con una P (borde de LED rojo que parpadea)
TABLETA = S('''
RRRRRRRR
RwwwwwwR
RwddddwR
RwdwwdwR
RwddddwR
RwdwwwwR
RwdwwwwR
RRRRRRRR
''')

# explosión (3 cuadros): fuego rojo y blanco; restos oscuros
EXPLO = [S('''
........
...w....
..wRw.w.
.wRwRw..
..wRw...
.w.w.w..
........
'''), S('''
..w..w..
.wRw.Rw.
wRwRwRww
.RwRwRw.
wRwRwRww
.wRwRw..
..w.Rw..
'''), S('''
.d..R.d.
d.R...R.
.R.d.d..
R.d.R.dR
.d.R.d..
d.R..R.d
..d.d...
''')]
RESTOS = S('''
........
..d..d..
.ddwdd..
..dwdwd.
.ddddd..
..d..d..
''')

# --- nave del jugador: P0 (blanco) + P1 (cian) en doble ancho, PRIOR $21 (OR = tercer color)
#   a = solo P0   b = solo P1   c = los dos
NAVE = '''
...cc...
...cc...
..cbbc..
..cbbc..
..abba..
..abba..
.aabbaa.
aaabbaaa
aaaaaaaa
a.abba.a
..abba..
..aaaa..
.aa..aa.
.a....a.
...bb...
...bb...
'''
NAVE = [l.strip() for l in NAVE.strip().split('\n')]
