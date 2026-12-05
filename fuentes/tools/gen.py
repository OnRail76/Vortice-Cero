#!/usr/bin/env python3
"""Vórtice Cero · generador de datos.
Convierte gfx/*.py en src/data.s (juego de caracteres, filas, mapa, enemigos, sprites) y comprueba los límites."""
import os, sys
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(RAIZ, 'gfx'))
import fase1, sprites, titulo, jefe

TERRENO_MAX = 56          # caracteres 0-55 terreno; 56-127 = 8 huecos x 9 para enemigos
VAL = {'.': 0, 'd': 1, 'w': 2, 'g': 3, 'r': 3, 'R': 3}
TIPOS = {'TORRETA': 1, 'TANQUE': 2, 'ANDADOR': 3, 'TANQUEH': 4, 'JET': 6, 'JETD': 7, 'JETI': 8, 'JETC': 9}
out = []
out_hi = ['; datos de fases en la zona alta ($B200: el BASIC se desconecta antes de cargarlos)', '        .segment "FDAT"']
dest = [out]
def w(s=''): dest[0].append(s)
def bytes_(lst, per=16):
    for i in range(0, len(lst), per):
        w('        .byte ' + ','.join('$%02X' % b for b in lst[i:i + per]))

def char_bytes(filas):
    r = []
    for f in filas:
        b = 0
        for c in f: b = b << 2 | VAL[c]
        r.append(b)
    return r

FASES = []
def fase(mod, n):
    """Datos de una fase: caracteres de terreno, filas únicas comprimidas (código, repeticiones),
    mapa de 256 filas, enemigos, colores, variantes del suelo y nombre."""
    nombres = list(mod.CH)
    assert nombres[:4] == ['G0', 'G1', 'G2', 'G3'], 'los 4 primeros caracteres deben ser las variantes del suelo'
    if len(nombres) > TERRENO_MAX: sys.exit('fase %d: %d caracteres de terreno (máx %d)' % (n, len(nombres), TERRENO_MAX))
    idx = {}
    cs = []
    for i, nm in enumerate(nombres):
        f = mod.CH[nm]
        assert not any('r' in x for x in f), nm + ': PF3 es solo para los LEDs'
        idx[nm] = i if i >= 4 else 0       # el suelo se guarda como 0 y se elige variante al descomprimir
        cs += char_bytes(f)
    filas = []
    for tr in reversed(mod.RECORRIDO):
        for r in mod.TRAMOS[tr]: filas.append(tuple(idx[c] for c in r))
    unicas = []
    mapa = []
    for f in filas:
        if f not in unicas: unicas.append(f)
        mapa.append(unicas.index(f))
    assert len(mapa) == 256, len(mapa)
    if len(unicas) > 255: sys.exit('demasiadas filas únicas: %d' % len(unicas))
    rle = []; ini = []
    for u in unicas:
        ini.append(len(rle))
        i = 0
        while i < 40:
            j = i
            while j < 40 and u[j] == u[i]: j += 1
            rle += [u[i], j - i]
            i = j
    ntr = len(mod.RECORRIDO)
    ene = []
    import oleadas
    lista = oleadas.generar(mod, n) if n in oleadas.MEZCLA else mod.ENEMIGOS
    for (tr, fy, x, tipo) in lista:
        fila = (ntr - 1 - tr) * 16 + fy
        assert 0 <= x <= 148 and fila >= 0, (x, fila, tipo)
        if tipo in ('TORRETA', 'TANQUE') or tipo.startswith('JET'): x &= 0xFC   # no se mueven en x: un solo dibujo
        ene.append((fila, x, TIPOS[tipo]))
    ene.sort(key=lambda e: -e[0])
    w('; ---- fase %d: %s' % (n, mod.NOMBRE))
    w('F%d_COL: .byte %s' % (n, ','.join('$%02X' % c for c in mod.COLORES)))
    w('F%d_GV:  .byte %s' % (n, ','.join(str(v) for v in getattr(mod, 'VARIANTES', (0, 2, 1, 3, 2, 0, 3, 1)))))
    w('F%d_CH:' % n); bytes_(cs)
    w('F%d_NCH = %d' % (n, len(nombres)))
    w('F%d_RLO:' % n); w('        .byte ' + ','.join('<(F%d_R+%d)' % (n, o) for o in ini))
    w('F%d_RHI:' % n); w('        .byte ' + ','.join('>(F%d_R+%d)' % (n, o) for o in ini))
    w('F%d_R:' % n); bytes_(rle)
    w('F%d_MAPA:' % n); bytes_(mapa)
    w('F%d_ENE:          ; fila del mapa, x, tipo (de abajo arriba); termina en $FF' % n)
    for e in ene: w('        .byte $%02X,$%02X,$%02X' % e)
    w('        .byte $FF')
    andable = getattr(mod, 'ANDABLE', {'G0', 'G1', 'G2', 'G3', 'PA', 'PL', 'PT'})
    wk = [0] * 8
    for i, nm in enumerate(nombres):
        if nm in andable: wk[i >> 3] |= 1 << (i & 7)
    w('F%d_WK: .byte %s   ; caracteres por los que pueden andar los droides' % (n, ','.join('$%02X' % v for v in wk)))
    nom = ('FASE %d  %s' % (n, mod.NOMBRE))[:22].center(22)
    w('F%d_NOM: .byte %s' % (n, ','.join('$%02X' % ((ord(c) - 32) & 0x3F) for c in nom)))
    FASES.append(n)
    tam = len(cs) + len(rle) + 2 * len(ini) + 256 + 3 * len(ene) + 40
    print('fase %d: %d caracteres, %d filas únicas (%d bytes comprimidas), %d enemigos, ~%d bytes' % (n, len(nombres), len(unicas), len(rle), len(ene), tam))

ALTOSPR = 12
def sprite_bloques(dib, desplazamientos=4):
    """Por desplazamiento: 3 columnas x (12 líneas de gráfico + 12 de máscara) = 72 bytes,
    y 12 bytes de información: por columna, primera y última línea con algo y primera y última con LED."""
    assert len(dib) <= ALTOSPR, len(dib)
    filas = dib + ['.' * len(dib[0])] * (ALTOSPR - len(dib))
    bl = []
    for sh in range(desplazamientos):
        cols = [[0] * ALTOSPR for _ in range(3)]; mas = [[0] * ALTOSPR for _ in range(3)]
        hay = [[] for _ in range(3)]; led = [[] for _ in range(3)]
        for y, f in enumerate(filas):
            px = (['.'] * sh + list(f) + ['.'] * 12)[:12]
            for i, c in enumerate(px):
                b, s = i // 4, 6 - 2 * (i % 4)
                if c != '.':
                    cols[b][y] |= VAL[c] << s
                    hay[b].append(y)
                    if VAL[c] == 3: led[b].append(y)
                else:
                    mas[b][y] |= 3 << s
        out = []
        for b in range(3): out += cols[b] + mas[b]
        for b in range(3):
            out += [min(hay[b]), max(hay[b])] if hay[b] else [16, 0]
            out += [min(led[b]), max(led[b])] if led[b] else [16, 0]
        bl.append(out)
    return bl

import importlib
for n in range(1, 6):
    if os.path.exists(os.path.join(RAIZ, 'gfx', 'fase%d.py' % n)):
        dest[0] = out_hi if n >= 4 else out
        fase(importlib.import_module('fase%d' % n), n)
dest[0] = out
w('NFASES = %d' % len(FASES))
w('; tabla de fases: COL, GV, CH, RLO, RHI, MAPA, ENE, NOM (palabras) y nº de caracteres')
w('FASE_TAB:')
for n in range(1, 6):
    m = n if n in FASES else FASES[-1]
    w('        .word F%d_COL,F%d_GV,F%d_CH,F%d_RLO,F%d_RHI,F%d_MAPA,F%d_ENE,F%d_NOM' % ((m,) * 8))
w('FASE_WK: .word ' + ','.join('F%d_WK' % (n if n in FASES else FASES[-1]) for n in range(1, 6)))
w('FASE_NCH: .byte ' + ','.join(str(n if n in FASES else FASES[-1]) and 'F%d_NCH' % (n if n in FASES else FASES[-1]) for n in range(1, 6)))

# sprites
SPR = [('TANQ0', sprites.TANQUE[0]), ('TANQ1', sprites.TANQUE[1]),
       ('TORR0', sprites.TORRETA[0]), ('TORR1', sprites.TORRETA[1]), ('TORR2', sprites.TORRETA[2]), ('TORR3', sprites.TORRETA[3]), ('TORR4', sprites.TORRETA[4]), ('TORR5', sprites.TORRETA[5]), ('TORR6', sprites.TORRETA[6]), ('TORR7', sprites.TORRETA[7]), 
       ('ANDA0', sprites.ANDADOR[0]), ('ANDA1', sprites.ANDADOR[1]),
       ('TANHR0', sprites.TANH_R[0]), ('TANHR1', sprites.TANH_R[1]), ('TANHL0', sprites.TANH_L[0]), ('TANHL1', sprites.TANH_L[1]),
       ('EXP0', sprites.EXPLO[0]), ('EXP1', sprites.EXPLO[1]), ('EXP2', sprites.EXPLO[2]), ('RESTOS', sprites.RESTOS), ('TABLETA', sprites.TABLETA), ('JET0', sprites.JET[0]), ('JET1', sprites.JET[1])]
w('; ---- sprites de tierra: por dibujo, 4 bloques de 84 bytes (uno solo si no se mueven en x)')
UNO = ('TORR', 'TABLETA', 'TANQ', 'EXP', 'RESTOS', 'JET')
for i, (nm, _) in enumerate(SPR): w('SP_%s = %d' % (nm, i))
def blq(i, k, nm): return 'SPRD_%d' % (i * 4 + (0 if nm.startswith(UNO) else k))
w('SPR_LO:'); w('        .byte ' + ','.join('<' + blq(i, k, nm) for i, (nm, _) in enumerate(SPR) for k in range(4)))
w('SPR_HI:'); w('        .byte ' + ','.join('>' + blq(i, k, nm) for i, (nm, _) in enumerate(SPR) for k in range(4)))
for i, (nm, d) in enumerate(SPR):
    for k, b in enumerate(sprite_bloques(d, 1 if nm.startswith(UNO) else 4)):
        w('SPRD_%d:' % (i * 4 + k)); bytes_(b)

# jefes: 72 caracteres propios cada uno (se copian a los huecos 56-127), bit 7 y núcleo de cada celda
def jefe_datos(nom, dib, nucleos):
    bch = []; b7 = []; bco = []
    for cy in range(6):
        for cx in range(12):
            celda = [dib[cy * 8 + y][cx * 4:cx * 4 + 4] for y in range(8)]
            assert not ('R' in ''.join(celda) and 'g' in ''.join(celda)), (nom, cx, cy)
            bch += char_bytes(celda)
            b7.append(0x80 if 'R' in ''.join(celda) else 0)
            nuc = 0
            for k, (ncx, ncy, rx, ry) in enumerate(nucleos):
                for y in range(8):
                    for x in range(4):
                        if celda[y][x] == 'R' and abs(cx * 4 + x - ncx) <= rx + 1 and abs(cy * 8 + y - ncy) <= ry + 1: nuc = k + 1
            bco.append(nuc)
    w('; ---- %s (12 x 6 caracteres)' % nom)
    w('%s_CH:' % nom); bytes_(bch)
    w('%s_B7:' % nom); bytes_(b7)
    w('%s_CORE:' % nom); bytes_(bco)
jefe_datos('BOSS', jefe.JEFE, jefe.NUCLEOS)
jefe_datos('RODAS', jefe.RODAS, jefe.NUCLEOS_RODAS)

# nave
nave = sprites.NAVE
p0 = []; p1 = []
for f in nave:
    a = b = 0
    for c in f:
        a = a << 1 | (c in 'ac'); b = b << 1 | (c in 'bc')
    p0.append(a); p1.append(b)
w('NAVE_ALTO = %d' % len(nave))
w('NAVE_P0:'); bytes_(p0)
w('NAVE_P1:'); bytes_(p1)

open(os.path.join(RAIZ, 'src', 'data.s'), 'w').write('\n'.join(out) + '\n')
open(os.path.join(RAIZ, 'src', 'data_hi.s'), 'w').write('\n'.join(out_hi) + '\n')
# juegos de caracteres (segmento propio alineado)
c = []
# título arcade: logo en ANTIC 4 + 4 líneas de texto en ANTIC 6
lv, lc = titulo.logo()
celdas = {(((0,) * 4,) * 8): 0}
tch = [0] * 1024
pant = []
for L in (lv, lc):
    for r in range(0, len(L), 8):
        for col in range(40):
            k = tuple(tuple(L[r + y][col * 4:col * 4 + 4]) for y in range(8))
            if k not in celdas:
                n = len(celdas); celdas[k] = n
                for y in range(8):
                    b = 0
                    for v in k[y]: b = b << 2 | v
                    tch[n * 8 + y] = b
            pant.append(celdas[k])
if len(celdas) > 128: sys.exit('logo: %d caracteres' % len(celdas))
print('título: logo de %d caracteres, %d + %d filas' % (len(celdas), len(lv) // 8, len(lc) // 8))
TXT = [('CORAZÓN DE HIERRO', 0x00), ('PULSA FIRE', 0x80), ('RECORD 000000', 0xC0), ('2026 TONY C. WARE', 0x40)]
for t, colr in TXT:
    t = t.replace('Ó', '@').center(20)
    for chr_ in t:
        a = ord(chr_)
        pant.append(((a - 32) & 0x3F) | colr if chr_ != ' ' else 0)
c.append('        .segment "TITCH"')
for i in range(0, 1024, 16): c.append('        .byte ' + ','.join('$%02X' % b for b in tch[i:i + 16]))
c.append('        .segment "TITSC"')
for i in range(0, len(pant), 20): c.append('        .byte ' + ','.join('$%02X' % b for b in pant[i:i + 20]))
rec = 40 * (len(lv) + len(lc)) // 8 + 40 + 'RECORD 000000'.center(20).index('0')
w2 = ['TIT_VR = %d' % (len(lv) // 8), 'TIT_CR = %d' % (len(lc) // 8), 'TIT_TXT = TITSC+%d' % (40 * (len(lv) + len(lc)) // 8),
      'TIT_REC = TITSC+%d' % rec, 'TIT_FIRE = TITSC+%d' % (40 * (len(lv) + len(lc)) // 8 + 20)]
# final: «MISIÓN CUMPLIDA» + 6 líneas de texto
lv, lc = titulo.logo(('MISIÓN', 3, 3, 4), ('CUMPLIDA', 2, 2, 2))
celdas = {(((0,) * 4,) * 8): 0}
ech = [0] * 1024
epant = []
for L in (lv, lc):
    for r in range(0, len(L), 8):
        for col in range(40):
            k = tuple(tuple(L[r + y][col * 4:col * 4 + 4]) for y in range(8))
            if k not in celdas:
                n = len(celdas); celdas[k] = n
                for y in range(8):
                    b = 0
                    for v in k[y]: b = b << 2 | v
                    ech[n * 8 + y] = b
            epant.append(celdas[k])
if len(celdas) > 128: sys.exit('logo del final: %d caracteres' % len(celdas))
print('final: logo de %d caracteres, %d + %d filas' % (len(celdas), len(lv) // 8, len(lc) // 8))
assert (len(lv) // 8) * 8 + 4 + (len(lc) // 8) * 8 == 68, 'el degradado del título cubre 68 líneas'
ETXT = [('AMENAZA ELIMINADA', 0x00), ('PUNTOS       000000', 0x40), ('BONUS  VIDAS 0X5000', 0x40),
        ('', 0x80), ('GRACIAS POR JUGAR', 0xC0), ('2026 TONY C. WARE', 0x40)]
base = len(epant)
for t_, colr in ETXT:
    t_ = t_.replace('Ó', '@').center(20)
    for chr_ in t_:
        epant.append(((ord(chr_) - 32) & 0x3F) | colr if chr_ != ' ' else 0)
c.append('        .segment "ENDCH"')
for i in range(0, 1024, 16): c.append('        .byte ' + ','.join('$%02X' % b for b in ech[i:i + 16]))
c.append('        .segment "ENDSC"')
for i in range(0, len(epant), 20): c.append('        .byte ' + ','.join('$%02X' % b for b in epant[i:i + 20]))
w2 += ['END_VR = %d' % (len(lv) // 8), 'END_CR = %d' % (len(lc) // 8), 'END_TXT = ENDSC+%d' % base,
       'END_PTS = ENDSC+%d' % (base + 20 + 'PUNTOS       000000'.center(20).index('0')),
       'END_VID = ENDSC+%d' % (base + 40 + 'BONUS  VIDAS 0X5000'.center(20).index('0')),
       'END_REC = ENDSC+%d' % (base + 60)]
open(os.path.join(RAIZ, 'src', 'titulo.inc'), 'w').write('\n'.join(w2) + '\n')
print('src/data.s y src/chars.s generados')
open(os.path.join(RAIZ, 'src', 'chars.s'), 'w').write('\n'.join(c) + '\n')
