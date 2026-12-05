# Vórtice Cero · fase 1: LA AUTOPISTA (afueras de la ciudad, 1986 alternativo)
# Caracteres de terreno en ANTIC 4 (4 x 8 píxeles), escritos en texto:
#   .  fondo (COLBK, hierba)   d  PF0 oscuro   w  PF1 claro   g  PF2 asfalto
#   (PF3 queda reservado para los LEDs rojos de los enemigos: el terreno no lo usa)
NOMBRE = "LA AUTOPISTA"
# colores: fondo, PF0, PF1, PF2, PF3
COLORES = (0xC6, 0xC2, 0x0C, 0x06, 0x44)   # PF3 = LEDs de los enemigos (parpadea)

CH = {}
def ch(nombre, txt):
    filas = [l.strip() for l in txt.strip().split('\n')]
    assert len(filas) == 8 and all(len(f) == 4 for f in filas), nombre
    CH[nombre] = filas

# --- hierba (4 variantes para que no se vea la rejilla)
ch('G0', '.... .... ..d. .... .... d... .... ....'.replace(' ', '\n'))
ch('G1', '.... d... .... .... ...d .... .... ..d.'.replace(' ', '\n'))
ch('G2', '.... .... .... .d.. .... .... ...d ....'.replace(' ', '\n'))
ch('G3', '..d. .... .... .... .... .... .d.. ....'.replace(' ', '\n'))
# --- autopista vertical (8 caracteres: bordillo, 6 de asfalto, bordillo)
ch('VL', 'wggg wggg wggg wggg wggg wggg wggg wggg'.replace(' ', '\n'))
ch('VR', 'gggw gggw gggw gggw gggw gggw gggw gggw'.replace(' ', '\n'))
ch('VA', 'gggg gggg gggg gggg gggg gggg gggg gggg'.replace(' ', '\n'))
ch('VC', 'wggg wggg wggg wggg gggg gggg gggg gggg'.replace(' ', '\n'))   # raya central discontinua
ch('VM', 'gggg gggg gdgg gggg gggg gggg gggd gggg'.replace(' ', '\n'))   # asfalto con manchas
# --- calle horizontal (2 filas: bordillo arriba y abajo, raya en medio)
ch('HT', 'wwww gggg gggg gggg gggg gggg gggg gggg'.replace(' ', '\n'))
ch('HB', 'gggg gggg gggg gggg gggg gggg gggg wwww'.replace(' ', '\n'))
ch('HD', 'gggg gggg gggg gggg gggg gggg gggg wwgg'.replace(' ', '\n'))   # raya (en la fila de arriba, abajo)
ch('HE', 'wwgg gggg gggg gggg gggg gggg gggg wwww'.replace(' ', '\n'))   # raya + bordillo
# --- edificios: azotea de hormigón con pretil claro y sombra
ch('B7', 'wwww wggg wggg wggg wggg wggg wggg wggg'.replace(' ', '\n'))
ch('B8', 'wwww gggg gggg gggg gggg gggg gggg gggg'.replace(' ', '\n'))
ch('B9', 'wwww gggw gggw gggw gggw gggw gggw gggw'.replace(' ', '\n'))
ch('B4', 'wggg wggg wggg wggg wggg wggg wggg wggg'.replace(' ', '\n'))
ch('B5', 'gggg gggg gggg gggg gggg gggg gggg gggg'.replace(' ', '\n'))
ch('B6', 'gggw gggw gggw gggw gggw gggw gggw gggw'.replace(' ', '\n'))
ch('B1', 'wggg wggg wggg wggg wggg wggg wwww dddd'.replace(' ', '\n'))
ch('B2', 'gggg gggg gggg gggg gggg gggg wwww dddd'.replace(' ', '\n'))
ch('B3', 'gggw gggw gggw gggw gggw gggw wwww dddd'.replace(' ', '\n'))
ch('BV', 'gggg gwwg gddg gddg gwwg gggg gggg gggg'.replace(' ', '\n'))   # respiradero
ch('BS', 'dd.. dd.. dd.. dd.. dd.. dd.. dd.. dd..'.replace(' ', '\n'))   # sombra a la derecha
ch('BT', 'dddd dddd .... .... .... .... .... ....'.replace(' ', '\n'))   # sombra debajo
ch('BU', 'dd.. dd.. .... .... .... .... .... ....'.replace(' ', '\n'))
# --- árboles (copa de 2x2)
ch('T1', '..dd .ddd dddd ddwd dddd dddd .ddd ..dd'.replace(' ', '\n'))
ch('T2', 'dd.. ddd. dddd dddd dwdd dddd ddd. dd..'.replace(' ', '\n'))
ch('T3', '..dd .ddd dddd dddd ddwd .ddd ..dd ....'.replace(' ', '\n'))
ch('T4', 'dd.. dddd dddd dwdd dddd ddd. dd.. ....'.replace(' ', '\n'))
# --- aparcamiento / explanada
ch('PA', 'gggg gggg gggg gggg gggg gggg gggg gggg'.replace(' ', '\n'))
ch('PL', 'wggg wggg wggg wggg wggg wggg wggg wggg'.replace(' ', '\n'))
ch('PT', 'wwww gggg gggg gggg gggg gggg gggg gggg'.replace(' ', '\n'))
# --- valla (borde de la explanada)
ch('FN', 'w.w. dddd w.w. .... .... .... .... ....'.replace(' ', '\n'))
ch('FV', '.d.. wdw. .d.. .d.. wdw. .d.. .d.. wdw.'.replace(' ', '\n'))

ANCHO = 40
# --- tramos (16 filas de 40 caracteres). Se escriben con códigos de 2 letras.
def fila(*trozos):
    out = []
    for t in trozos:
        if isinstance(t, tuple): out += [t[0]] * t[1]
        else: out.append(t)
    assert len(out) == ANCHO, (len(out), trozos)
    return out

HIERBA = ['G0', 'G1', 'G2', 'G3']
def h(x, y): return HIERBA[(x * 3 + y * 5 + (x * y) % 3) % 4]

def autopista(y):
    return ['VL', 'VA', 'VM', 'VC' if True else 'VA', 'VA', 'VM', 'VA', 'VR']

def base(n):
    """n filas de hierba con la autopista en las columnas 16-23"""
    t = []
    for y in range(n):
        r = [h(x, y) for x in range(ANCHO)]
        r[16:24] = ['VL', 'VA', 'VM', 'VC', 'VA', 'VM', 'VA', 'VR']
        if y % 3 == 1: r[18] = 'VA'
        t.append(r)
    return t

def edificio(t, x0, y0, w, hgt, vent=()):
    for y in range(hgt):
        for x in range(w):
            if y == 0: c = 'B7' if x == 0 else ('B9' if x == w - 1 else 'B8')
            elif y == hgt - 1: c = 'B1' if x == 0 else ('B3' if x == w - 1 else 'B2')
            else: c = 'B4' if x == 0 else ('B6' if x == w - 1 else 'B5')
            t[y0 + y][x0 + x] = c
        if y > 0: t[y0 + y][x0 + w] = 'BS'
    for x in range(w): t[y0 + hgt][x0 + x + 1] = 'BT'
    t[y0 + hgt][x0] = 'BU' if False else t[y0 + hgt][x0]
    for (vx, vy) in vent: t[y0 + vy][x0 + vx] = 'BV'

def arbol(t, x, y):
    t[y][x], t[y][x + 1], t[y + 1][x], t[y + 1][x + 1] = 'T1', 'T2', 'T3', 'T4'

def cruce(t, y):
    for x in range(ANCHO):
        if 16 <= x < 24:
            t[y][x] = 'VA'; t[y + 1][x] = 'VA'
        else:
            t[y][x] = 'HT' if x % 4 else 'HT'
            t[y + 1][x] = 'HE' if x % 4 < 2 else 'HB'

def explanada(t, x0, y0, w, hgt):
    for y in range(hgt):
        for x in range(w):
            c = 'PA'
            if y == 0: c = 'PT'
            elif x % 3 == 0 and 0 < y < hgt - 1: c = 'PL'
            t[y0 + y][x0 + x] = c
    for x in range(w): t[y0 + hgt][x0 + x] = 'FN'

TRAMOS = {}
t = base(16); edificio(t, 3, 2, 6, 5, [(2, 2)]); edificio(t, 28, 6, 7, 6, [(2, 2), (4, 3)]); arbol(t, 11, 10); arbol(t, 36, 1); arbol(t, 1, 12)
TRAMOS['ciudad1'] = t
t = base(16); cruce(t, 6); arbol(t, 4, 1); arbol(t, 10, 2); arbol(t, 30, 12); arbol(t, 34, 1); arbol(t, 27, 3)
TRAMOS['cruce'] = t
t = base(16); explanada(t, 2, 3, 12, 8); edificio(t, 27, 2, 9, 4, [(3, 1), (6, 2)]); arbol(t, 28, 11); arbol(t, 33, 12)
TRAMOS['aparcamiento'] = t
t = base(16)
for (x, y) in [(2, 1), (6, 3), (10, 1), (3, 7), (8, 9), (12, 6), (1, 12), (11, 12), (26, 2), (30, 5), (35, 1), (28, 10), (34, 9), (37, 13)]:
    arbol(t, x, y)
TRAMOS['bosque'] = t
t = base(16); edificio(t, 1, 1, 12, 6, [(3, 2), (8, 3)]); edificio(t, 27, 8, 10, 6, [(2, 2), (6, 2)]); arbol(t, 30, 2); arbol(t, 6, 11)
TRAMOS['fabricas'] = t
t = base(16); cruce(t, 2); explanada(t, 26, 6, 11, 7); arbol(t, 4, 7); arbol(t, 9, 10); arbol(t, 2, 12)
TRAMOS['cuartel'] = t

# explanada del jefe (arriba del todo: ahí se para el scroll)
t = base(16)
for y in range(16):
    for x in range(2, 38):
        t[y][x] = 'VA'
    t[y][2] = 'VL'; t[y][37] = 'VR'
    for x in (10, 29): t[y][x] = 'VC' if y % 2 == 0 else 'VA'
for x in range(3, 37): t[14][x] = 'HT'
arbol(t, 0, 3); arbol(t, 38, 6); arbol(t, 0, 11)
TRAMOS['arena'] = t

# recorrido de la fase (de abajo arriba: el primero es el que se ve al empezar)
RECORRIDO = ['bosque', 'ciudad1', 'cruce', 'aparcamiento', 'ciudad1', 'bosque', 'fabricas', 'cruce',
             'ciudad1', 'aparcamiento', 'bosque', 'cuartel', 'fabricas', 'cruce', 'cuartel', 'arena']

# enemigos: (tramo nº en RECORRIDO, fila dentro del tramo 0-15, x en píxeles 0-159, tipo)
#   tipo: TORRETA, TANQUE (baja por la autopista), ANDADOR (camina hacia la nave),
#         TANQUEH (cruza por una calle horizontal: va hacia la derecha si nace en la mitad izquierda)
ENEMIGOS = []
def e(tr, fy, x, tipo): ENEMIGOS.append((tr, fy, x, tipo))
from comun import patrulla
e(1, 4, 20, 'TORRETA'); e(1, 8, 120, 'TORRETA')
e(2, 2, 70, 'TANQUE'); patrulla(e, 2, 12, 40)
e(3, 5, 24, 'TORRETA'); e(3, 6, 44, 'TORRETA'); patrulla(e, 3, 12, 112)
e(4, 2, 78, 'TANQUE'); e(4, 9, 130, 'TORRETA'); e(4, 14, 20, 'TORRETA')
patrulla(e, 5, 4, 30); patrulla(e, 5, 10, 112)
e(6, 3, 70, 'TANQUE'); e(6, 9, 20, 'TORRETA'); e(6, 9, 132, 'TORRETA')
e(7, 2, 78, 'TANQUE'); patrulla(e, 7, 12, 30); patrulla(e, 7, 12, 112)
e(8, 6, 12, 'TORRETA'); e(8, 6, 136, 'TORRETA'); e(8, 13, 70, 'TANQUE')
e(9, 5, 20, 'TORRETA'); e(9, 5, 40, 'TORRETA'); patrulla(e, 9, 12, 110)
e(10, 2, 78, 'TANQUE'); e(10, 8, 70, 'TANQUE'); patrulla(e, 10, 12, 30)
e(11, 8, 112, 'TORRETA'); e(11, 8, 132, 'TORRETA'); patrulla(e, 11, 12, 30)
e(12, 4, 70, 'TANQUE'); e(12, 9, 20, 'TORRETA'); patrulla(e, 12, 13, 112)
e(13, 2, 78, 'TANQUE'); e(13, 10, 30, 'TORRETA'); e(13, 10, 124, 'TORRETA')
e(14, 3, 112, 'TORRETA'); e(14, 3, 136, 'TORRETA'); e(14, 8, 70, 'TANQUE'); e(14, 12, 78, 'TANQUE')

# convoyes de tanques por las calles horizontales (la fila es la de arriba de la calle)
def convoy(tr, fy, desde_izq):
    for k in range(3):
        e(tr, fy, 2 + 20 * k if desde_izq else 146 - 20 * k, "TANQUEH")
convoy(2, 6, True); convoy(7, 6, False); convoy(11, 2, True); convoy(13, 6, True); convoy(14, 2, False)
