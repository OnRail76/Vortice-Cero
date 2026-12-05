#!/usr/bin/env python3
"""Vórtice Cero · imágenes del atlas a partir de los datos del juego (gfx/) con la paleta NTSC."""
import sys, os, importlib
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(R, 'gfx'), os.path.join(R, 'tools'), os.path.join(R, '..', 'banco_de_trabajo', 'banco_de_trabajo_atari8bits', 'graficos')]
from pal import atari_rgb
import sprites, jefe, oleadas
OUT = os.path.join(R, 'doc', 'img')
VAL = {'.': 0, 'd': 1, 'w': 2, 'g': 3, 'R': 4, 'r': 4}

def pinta(filas, cols, esc=1, px=2):
    """filas de texto ANTIC 4 -> imagen (cada píxel 2 de ancho, como en pantalla)"""
    h, w = len(filas), max(len(f) for f in filas)
    im = Image.new('RGBA', (w * px * esc, h * esc), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y, f in enumerate(filas):
        for x, c in enumerate(f):
            v = VAL.get(c, 0)
            if v == 0 and cols[0] is None: continue
            d.rectangle([x * px * esc, y * esc, (x + 1) * px * esc - 1, (y + 1) * esc - 1], fill=atari_rgb(cols[v]) if v or cols[0] is not None else None)
    return im

# ---- mapas de las fases con los enemigos marcados
MARCA = {'TORRETA': (255, 210, 0), 'TANQUE': (255, 60, 60), 'TANQUEH': (255, 130, 0), 'ANDADOR': (0, 255, 200),
         'JET': (255, 255, 255), 'JETD': (255, 255, 255), 'JETI': (255, 255, 255), 'JETC': (255, 80, 255)}
resumen = {}
for n in range(1, 6):
    m = importlib.import_module('fase%d' % n)
    cols = list(m.COLORES)
    chars = m.CH
    rec = m.RECORRIDO
    filas = []
    gv = getattr(m, 'VARIANTES', (0, 2, 1, 3, 2, 0, 3, 1))
    nrow = 0
    for tr in reversed(rec):
        for r in m.TRAMOS[tr]:
            fila = ['', '', '', '', '', '', '', '']
            nrow += 1
            for col, c in enumerate(r):
                if c in ('G0', 'G1', 'G2', 'G3'): c = 'G%d' % gv[(col + 3 * nrow) & 7]
                f = chars[c]
                for y in range(8): fila[y] += f[y]
            filas += fila
    im = pinta(filas, cols)
    d = ImageDraw.Draw(im)
    ene = oleadas.generar(m, n) if n in oleadas.MEZCLA else m.ENEMIGOS
    cuenta = {}
    for (tr, fy, x, tipo) in ene:
        fila = (len(rec) - 1 - tr) * 16 + fy
        y = fila * 8
        cuenta[tipo] = cuenta.get(tipo, 0) + 1
        d.rectangle([x * 2, y, x * 2 + 15, y + 11], outline=MARCA[tipo], width=2)
    resumen[n] = (m.NOMBRE, cuenta, cols)
    im.save(os.path.join(OUT, 'mapa%d.png' % n))
    # mitades para el atlas (el mapa es muy alto: 160 x 2048)
    hh = im.height // 2
    im.crop((0, 0, im.width, hh)).save(os.path.join(OUT, 'mapa%d_a.png' % n))
    im.crop((0, hh, im.width, im.height)).save(os.path.join(OUT, 'mapa%d_b.png' % n))
    # paleta
    p = Image.new('RGB', (5 * 40, 40))
    dp = ImageDraw.Draw(p)
    for i, c in enumerate(cols): dp.rectangle([i * 40, 0, i * 40 + 39, 39], fill=atari_rgb(c))
    p.save(os.path.join(OUT, 'paleta%d.png' % n))

# ---- sprites (paleta de la fase 1, sobre su asfalto)
F1 = [0x06, 0xC2, 0x0C, 0x06, 0x44]
F5 = [0x82, 0x06, 0x0E, 0x86, 0x44]
lista = [('torreta', sprites.TORRETA[0], F1), ('torreta_diag', sprites.TORRETA[3], F1), ('tanque', sprites.TANQUE[0], F1),
         ('tanqueh', sprites.TANH_R[0], F1), ('andador', sprites.ANDADOR[0], [0xC6] + F1[1:]), ('andador2', sprites.ANDADOR[1], [0xC6] + F1[1:]),
         ('jet', sprites.JET[0], F5), ('tableta', sprites.TABLETA, F1), ('explosion', sprites.EXPLO[1], F1), ('restos', sprites.RESTOS, F1)]
for nm, dib, cols in lista:
    im = pinta(dib, cols, esc=8)
    fondo = Image.new('RGBA', (im.width + 32, im.height + 32), atari_rgb(cols[0]) + (255,))
    fondo.alpha_composite(im, (16, 16))
    fondo.convert('RGB').save(os.path.join(OUT, 'spr_%s.png' % nm))
# torreta: las 8 direcciones en tira
tira = Image.new('RGB', (8 * (16 * 6 + 12), 12 * 6 + 12), atari_rgb(0x06))
for k in range(8):
    tira.paste(pinta(sprites.TORRETA[k], F1, esc=6).convert('RGB'), (k * (16 * 6 + 12) + 6, 6), pinta(sprites.TORRETA[k], F1, esc=6))
tira.save(os.path.join(OUT, 'torretas8.png'))
# nave del jugador (P0 + P1)
NC = {'a': (0xE0 | 0x0E) & 0xFF, 'b': 0x98, 'c': 0x0E}
nave = sprites.NAVE
im = Image.new('RGB', (8 * 2 * 8 + 32, len(nave) * 8 + 32), atari_rgb(0x06))
d = ImageDraw.Draw(im)
colp = {'a': atari_rgb(0x0E), 'b': atari_rgb(0x98), 'c': atari_rgb(0x9E)}
for y, f in enumerate(nave):
    for x, c in enumerate(f):
        if c in colp: d.rectangle([16 + x * 16, 16 + y * 8, 16 + x * 16 + 15, 16 + y * 8 + 7], fill=colp[c])
im.save(os.path.join(OUT, 'spr_nave.png'))
# jefes
for nm, dib, cols in (('supertanque', jefe.JEFE, [0xC6, 0x00, 0x0C, 0x06, 0x44]), ('rodas', jefe.RODAS, [0x82, 0x06, 0x0E, 0x86, 0x44])):
    im = pinta(dib, cols, esc=5)
    fondo = Image.new('RGBA', (im.width + 40, im.height + 40), atari_rgb(cols[0] if nm == 'rodas' else 0x06) + (255,))
    fondo.alpha_composite(im, (20, 20))
    fondo.convert('RGB').save(os.path.join(OUT, 'jefe_%s.png' % nm))
import json
json.dump({n: [v[0], v[1], v[2]] for n, v in resumen.items()}, open(os.path.join(OUT, 'resumen.json'), 'w'), ensure_ascii=False)
print('ok', resumen)
