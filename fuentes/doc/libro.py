#!/usr/bin/env python3
"""Vórtice Cero · Corazón de Hierro — libro del proyecto (PDF A4):
carátula a página completa, historia, instrucciones, atlas y memoria técnica."""
import os, json, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image, Table, TableStyle,
                                PageBreak, NextPageTemplate, KeepTogether, CondPageBreak)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image as PImage

R = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(R, 'img')
CAP = os.path.join(R, 'capturas')
CARATULA = sys.argv[1]
SALIDA = sys.argv[2]

G = '/usr/share/fonts/truetype/google-fonts/'
D = '/usr/share/fonts/truetype/dejavu/'
pdfmetrics.registerFont(TTFont('Tit', G + 'Poppins-Bold.ttf'))
pdfmetrics.registerFont(TTFont('TitM', G + 'Poppins-Medium.ttf'))
pdfmetrics.registerFont(TTFont('Txt', D + 'DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('TxtB', D + 'DejaVuSans-Bold.ttf'))
pdfmetrics.registerFont(TTFont('TxtI', D + 'DejaVuSans-Oblique.ttf'))
pdfmetrics.registerFont(TTFont('Mono', D + 'DejaVuSansMono.ttf'))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily('Txt', normal='Txt', bold='TxtB', italic='TxtI', boldItalic='TxtB')

ROJO = colors.HexColor('#C8102E')
ACERO = colors.HexColor('#1C2430')
GRIS = colors.HexColor('#5A6472')
CLARO = colors.HexColor('#EEF1F4')

W, H = A4
M = 18 * mm
st = {
    'h1': ParagraphStyle('h1', fontName='Tit', fontSize=26, leading=30, textColor=ACERO, spaceAfter=4 * mm),
    'h2': ParagraphStyle('h2', fontName='Tit', fontSize=15, leading=19, textColor=ROJO, spaceBefore=5 * mm, spaceAfter=2 * mm),
    'h3': ParagraphStyle('h3', fontName='TitM', fontSize=11.5, leading=15, textColor=ACERO, spaceBefore=3 * mm, spaceAfter=1.5 * mm),
    'p': ParagraphStyle('p', fontName='Txt', fontSize=9.6, leading=14, alignment=TA_JUSTIFY, spaceAfter=2.2 * mm),
    'pc': ParagraphStyle('pc', fontName='Txt', fontSize=9.6, leading=14, alignment=TA_CENTER),
    'pie': ParagraphStyle('pie', fontName='TxtI', fontSize=8, leading=10.5, textColor=GRIS, alignment=TA_CENTER, spaceAfter=3 * mm),
    'li': ParagraphStyle('li', fontName='Txt', fontSize=9.6, leading=14, leftIndent=5 * mm, bulletIndent=1 * mm, spaceAfter=1 * mm),
    'mono': ParagraphStyle('mono', fontName='Mono', fontSize=8, leading=10.5, backColor=CLARO, borderPadding=4, spaceAfter=3 * mm, spaceBefore=1 * mm),
    'cel': ParagraphStyle('cel', fontName='Txt', fontSize=8.6, leading=11.5),
    'celb': ParagraphStyle('celb', fontName='TxtB', fontSize=8.6, leading=11.5, textColor=colors.white),
    'hist': ParagraphStyle('hist', fontName='TitM', fontSize=14, leading=22, alignment=TA_CENTER, textColor=colors.white),
}

def P(t, s='p'): return Paragraph(t, st[s])
def L(items): return [Paragraph(t, st['li'], bulletText='▪') for t in items]

def img(path, ancho, alto_max=None, pie=None):
    im = PImage.open(path)
    w, h = im.size
    a = ancho; b = a * h / w
    if alto_max and b > alto_max: b = alto_max; a = b * w / h
    f = [Image(path, width=a, height=b)]
    if pie: f.append(P(pie, 'pie'))
    return KeepTogether(f)

def imgsolo(path, ancho):
    w, h = PImage.open(path).size
    return Image(path, width=ancho, height=ancho * h / w)

def tabla(filas, anchos, cab=True):
    data = [[Paragraph(str(c), st['celb' if cab and i == 0 else 'cel']) for c in f] for i, f in enumerate(filas)]
    t = Table(data, colWidths=anchos, repeatRows=1 if cab else 0)
    sty = [('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#C9CED6')), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
           ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3)]
    if cab: sty.append(('BACKGROUND', (0, 0), (-1, 0), ACERO))
    for i in range(1, len(filas)):
        if i % 2 == 0: sty.append(('BACKGROUND', (0, i), (-1, i), CLARO))
    t.setStyle(TableStyle(sty))
    t.spaceAfter = 3 * mm
    return t

def rejilla(paths, ncol, ancho, pies=None, alto=None):
    cw = ancho / ncol
    celdas, fila = [], []
    for i, p in enumerate(paths):
        im = PImage.open(p); w, h = im.size
        a = cw - 3 * mm; b = a * h / w
        if alto and b > alto: b = alto; a = b * w / h
        c = [Image(p, width=a, height=b)]
        if pies: c.append(P(pies[i], 'pie'))
        fila.append(c)
        if len(fila) == ncol: celdas.append(fila); fila = []
    if fila: celdas.append(fila + [''] * (ncol - len(fila)))
    t = Table(celdas, colWidths=[cw] * ncol)
    t.setStyle(TableStyle([('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('VALIGN', (0, 0), (-1, -1), 'TOP')]))
    return t

# ---------------------------------------------------------------- páginas
def portada(c, doc):
    c.saveState()
    im = PImage.open(CARATULA); w, h = im.size
    # a página completa: se escala para cubrir A4 y se centra (recorta lo que sobre)
    s = max(W / w, H / h)
    c.drawImage(CARATULA, (W - w * s) / 2, (H - h * s) / 2, w * s, h * s)
    c.restoreState()

def normal(c, doc):
    c.saveState()
    c.setFillColor(ACERO); c.rect(0, H - 11 * mm, W, 11 * mm, fill=1, stroke=0)
    c.setFillColor(ROJO); c.rect(0, H - 12 * mm, W, 1 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white); c.setFont('Tit', 9)
    c.drawString(M, H - 7.3 * mm, 'VÓRTICE CERO · CORAZÓN DE HIERRO')
    c.setFont('Txt', 8); c.drawRightString(W - M, H - 7.3 * mm, getattr(doc, 'seccion', ''))
    c.setFillColor(GRIS); c.setFont('Txt', 7.5)
    c.drawString(M, 9 * mm, '© 2026 Tony C. Ware · Atari 8 bits · V1.0')
    c.drawRightString(W - M, 9 * mm, str(doc.page))
    c.restoreState()

def historia_fondo(c, doc):
    c.saveState()
    c.setFillColor(colors.HexColor('#0B0F16')); c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(ROJO); c.rect(0, H - 4 * mm, W, 4 * mm, fill=1, stroke=0); c.rect(0, 0, W, 4 * mm, fill=1, stroke=0)
    c.restoreState()

class Doc(BaseDocTemplate):
    def beforeDocument(self):
        self.seccion = ''
    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name == 'h1':
            self.seccion = f.getPlainText()
            self.notify('TOCEntry', (0, f.getPlainText(), self.page))

doc = Doc(SALIDA, pagesize=A4, title='Vórtice Cero · Corazón de Hierro — Atlas, memoria e instrucciones',
          author='Tony C. Ware', subject='Atari 8 bits · V1.0')
fr = Frame(M, 16 * mm, W - 2 * M, H - 34 * mm, id='n')
doc.addPageTemplates([PageTemplate('portada', [Frame(0, 0, W, H)], onPage=portada),
                      PageTemplate('historia', [Frame(28 * mm, 30 * mm, W - 56 * mm, H - 60 * mm)], onPage=historia_fondo),
                      PageTemplate('normal', [fr], onPageEnd=normal)])
AN = W - 2 * M
res = json.load(open(os.path.join(IMG, 'resumen.json')))
NOMF = {'1': 'La Autopista', '2': 'El Puerto', '3': 'El Desierto', '4': 'La Fortaleza', '5': 'Asalto Aéreo'}

E = [Spacer(1, 1)]
E += [NextPageTemplate('historia'), PageBreak()]

# ---------------------------------------------------------------- HISTORIA
E += [Spacer(1, 30 * mm),
      Paragraph('<font name="Tit" size="30" color="#C8102E">1986. EL FUTURO.</font>', ParagraphStyle('x', alignment=TA_CENTER, leading=36)),
      Spacer(1, 14 * mm),
      P('La computadora <b>JANUS</b>, que controla la Iniciativa de Defensa Estratégica, ha enloquecido.', 'hist'),
      Spacer(1, 6 * mm),
      P('Mientras agentes encubiertos y ejércitos de todo el mundo tratan de detenerla, '
        'la rebelión de las máquinas ha comenzado.', 'hist'),
      Spacer(1, 6 * mm),
      P('Todo queda en manos del prototipo de interceptor <font color="#5EC8FF">VÓRTICE CERO</font> '
        'y de su arma secreta: el <font color="#FF4D6D">VECTOR LÁSER</font>.', 'hist'),
      Spacer(1, 14 * mm),
      P('Tú eres el piloto, y tu misión está clara:', 'hist'),
      Spacer(1, 6 * mm),
      Paragraph('<font name="Tit" size="22" color="#FFFFFF">DESTRUYE EL EJÉRCITO DE JANUS</font>', ParagraphStyle('y', alignment=TA_CENTER, leading=28)),
      NextPageTemplate('normal'), PageBreak()]

# ---------------------------------------------------------------- ÍNDICE
from reportlab.platypus.tableofcontents import TableOfContents
toc = TableOfContents()
toc.levelStyles = [ParagraphStyle('t0', fontName='TitM', fontSize=12, leading=20, leftIndent=0, textColor=ACERO)]
E += [P('Contenido', 'h1'), toc, Spacer(1, 8 * mm),
      P('<b>Vórtice Cero · Corazón de Hierro</b> es un matamarcianos vertical para ordenadores Atari de 8 bits '
        '(XL/XE con 64 KB), precuela de la saga Vórtice. Este libro reúne en un solo documento las '
        '<b>instrucciones</b> del juego, el <b>atlas</b> de sus fases, enemigos y jefes, y la <b>memoria</b> técnica del proyecto.'),
      P('Versión 1.0 · diciembre de 2026 · © 2026 Tony C. Ware.'),
      PageBreak()]

# ---------------------------------------------------------------- INSTRUCCIONES
E += [P('Instrucciones', 'h1'),
      P('Cargar el juego', 'h2'),
      P('Vórtice Cero se distribuye en tres formatos. Todos cargan el mismo juego; elige el que mejor vaya con tu equipo o emulador.'),
      tabla([['Formato', 'Fichero', 'Cómo cargarlo'],
             ['Ejecutable', 'VORTICE_CERO.xex', 'Desde DOS (opción L) o arrastrándolo al emulador. El cargador apaga el BASIC por sí solo.'],
             ['Disco', 'VORTICE_CERO.atr', 'Disco autoarrancable de densidad simple, sin DOS: insértalo en la unidad 1 y enciende el ordenador.'],
             ['Cartucho', 'VORTICE_CERO.car', 'Cartucho AtariMax de 1 Mbit (tipo 41). Copia el juego a la RAM, se desconecta y arranca.']],
            [26 * mm, 40 * mm, AN - 66 * mm]),
      Spacer(1, 2 * mm),
      P('Requisitos: Atari 800XL, 65XE, 130XE o compatible con 64 KB, y un joystick en el puerto 1. El juego está '
        'pensado para el sistema <b>NTSC</b> (60 imágenes por segundo); en PAL también funciona, algo más lento. '
        'En Altirra o Atari800 basta con elegir un modelo XL/XE.'),
      P('Controles', 'h2'),
      tabla([['Acción', 'Control'],
             ['Mover el interceptor', 'Joystick en las ocho direcciones'],
             ['Disparar', 'Botón de disparo (mantenido: ráfaga continua)'],
             ['Empezar partida', 'Disparo en la pantalla de título']],
            [60 * mm, AN - 60 * mm]),
      P('Cómo se juega', 'h2'),
      P('El campo de batalla avanza hacia arriba sin parar. Tu interceptor vuela sobre las líneas de JANUS: '
        'carreteras, muelles, desiertos y fortalezas llenas de torretas, tanques y droides que disparan '
        'balas rosas. Esquívalas y destruye todo lo que puedas: cada enemigo suma puntos.'),
      P('Al final de cada una de las cuatro fases de tierra te espera el <b>SUPERTANQUE</b>, la gran máquina de '
        'guerra de JANUS, cada vez más resistente y con un ataque distinto. La quinta fase es un asalto aéreo total: '
        'escuadras de cazas y, al final, la fortaleza volante <b>RODAS II</b>.'),
      P('Empiezas con <b>3 vidas</b>. Solo las balas te derriban, y únicamente si alcanzan el fuselaje: '
        'las alas son seguras. Tras perder una vida, el interceptor reaparece parpadeando y es invulnerable durante '
        'tres segundos. Si pierdes la última, la partida termina (GAME OVER) y se guarda el récord.'),
      P('El marcador', 'h3'),
      P('Arriba se ven los <b>PUNTOS</b>, el <b>RÉCORD</b> y las <b>VIDAS</b>. Durante el combate con un jefe, '
        'en lugar del récord aparece la palabra JEFE y una barra con la vida que le queda.'),
      P('El VECTOR LÁSER', 'h2'),
      ]
E += [Table([[imgsolo(os.path.join(IMG, 'spr_tableta.png'), 22 * mm),
              P('Dos veces por fase aparece, en un lugar al azar, una <b>tableta cuadrada con una P</b>. Pasa por encima '
                'para recogerla: durante diez segundos tu cañón se convierte en el <b>VECTOR LÁSER</b>, un haz continuo que '
                'atraviesa a todos los enemigos que encuentra en su línea y los destruye en un instante. '
                'Recoger la tableta vale 500 puntos.')]],
            colWidths=[30 * mm, AN - 30 * mm], style=[('VALIGN', (0, 0), (-1, -1), 'MIDDLE')])]
E += [CondPageBreak(90 * mm), P('Los enemigos', 'h2')]
ene = [('spr_torreta.png', 'Torreta', 'Emplazada en azoteas, explanadas, barcas y silos. Gira hacia ti paso a paso y solo dispara cuando te apunta.', '100'),
       ('spr_tanque.png', 'Tanque', 'Patrulla arriba y abajo por la autopista y dispara cuando te tiene delante. El más resistente.', '200'),
       ('spr_tanqueh.png', 'Tanque de calle', 'Cruza las calles horizontales, solo o en convoy de dos o tres.', '200'),
       ('spr_andador.png', 'Droide andador', 'Pequeño robot bípedo de patrulla. Solo pisa terreno firme (hierba, arena, explanadas), nunca el agua ni la carretera. Va solo, en pareja o en grupos de tres.', '150'),
       ('spr_jet.png', 'Caza de JANUS', 'Fase 5. Bajan en picado en escuadras (cuña, uve, línea, columna, diagonal); unos derivan a un lado y otros, los cazadores, te persiguen.', '150-200')]
filas = [['', 'Enemigo', 'Comportamiento', 'Puntos']]
for f, n, t, p in ene:
    filas.append([Image(os.path.join(IMG, f), width=18 * mm, height=18 * mm * PImage.open(os.path.join(IMG, f)).size[1] / PImage.open(os.path.join(IMG, f)).size[0]), n, t, p])
t = Table([[c if not isinstance(c, str) else Paragraph(c, st['celb' if i == 0 else 'cel']) for c in f] for i, f in enumerate(filas)],
          colWidths=[24 * mm, 30 * mm, AN - 74 * mm, 20 * mm])
t.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#C9CED6')), ('BACKGROUND', (0, 0), (-1, 0), ACERO),
                       ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('ALIGN', (0, 0), (0, -1), 'CENTER')]))
E += [t, Spacer(1, 2 * mm),
      P('Los enemigos llevan <font color="#C8102E"><b>luces rojas</b></font> que parpadean. Los tanques y droides que '
        'circulan por carreteras y muelles las llevan apagadas para no manchar el terreno.')]
E += [CondPageBreak(80 * mm), P('Las cinco fases', 'h2'),
      tabla([['Fase', 'Escenario', 'Lo que te espera', 'Jefe'],
             ['1', 'La Autopista', 'Afueras de la ciudad: autopista, calles, edificios y arboledas. Muchos droides y los primeros tanques.', 'Supertanque'],
             ['2', 'El Puerto', 'Muelles, puentes y barcas armadas: el reino de las torretas.', 'Supertanque'],
             ['3', 'El Desierto', 'Dunas, carretera, oleoducto, búnkeres y una pista de aterrizaje.', 'Supertanque'],
             ['4', 'La Fortaleza', 'Hormigón, murallas, silos y helipuertos: la defensa más densa.', 'Supertanque'],
             ['5', 'Asalto Aéreo', 'Mar abierto y nubes: escuadras de cazas en picado.', 'RODAS II']],
            [14 * mm, 28 * mm, AN - 70 * mm, 28 * mm]),
      P('La dificultad crece dentro de cada fase (cada tramo trae más enemigos) y de una fase a la siguiente: '
        'los enemigos recargan más rápido y los jefes tienen más vida y disparan más.'),
      P('Los jefes', 'h2'),
      tabla([['Fase', 'Vida', 'Ataques'],
             ['1', '104', 'Cañones gemelos dirigidos y abanico de tres balas.'],
             ['2', '128', 'Cañones gemelos y ráfagas de tres balas dirigidas.'],
             ['3', '152', 'Cañones gemelos, abanico de cinco y misiles desde el principio.'],
             ['4', '176', 'Cañones más rápidos; alterna abanico y ráfaga de cuatro, y misiles.'],
             ['5 · RODAS II', '200', 'Estrella de cinco balas desde el ojo, cañones y, herido, ráfagas dirigidas.']],
            [28 * mm, 16 * mm, AN - 44 * mm]),
      P('Cada jefe tiene núcleos rojos que se apagan a medida que pierde vida; con poca vida se mueve el doble de '
        'rápido. Destruirlo vale <b>5.000 puntos</b>. Al terminar la quinta fase, cada vida que te quede suma '
        '5.000 puntos más.'),
      P('Consejos', 'h3')]
E += L(['Las torretas tardan en girar: muévete en círculo a su alrededor y no podrán seguirte.',
        'Tanques, droides y cazas disparan recto hacia abajo y solo cuando estás por debajo de ellos: atácalos desde los lados.',
        'Guarda la posición bajo el jefe solo mientras sus cañones recargan; el abanico cubre todo lo que tiene debajo.',
        'Con el VECTOR LÁSER, colócate bajo una columna de enemigos: el haz los atraviesa a todos.'])
E += [P('Truco', 'h3'),
      P('En la pantalla de título mueve el joystick <b>arriba, arriba, abajo, abajo</b>. Cada pulsación correcta suena y '
        'deja un asterisco; con la cuarta aparece MODO INVENCIBLE y el marcador mostrará INVENCIBLE durante la partida. '
        'El truco solo se puede activar en el título.'),
      PageBreak()]

# ---------------------------------------------------------------- ATLAS
def cap(n): return os.path.join(CAP, n)
E += [P('Atlas', 'h1'),
      P('Pantallas', 'h2'),
      rejilla([cap('titulo.png'), cap('final.png')], 2, AN, ['Título', 'Final: MISIÓN CUMPLIDA'], alto=60 * mm)]
SPR = [P('Sprites', 'h2'),
      P('Los enemigos de tierra son caracteres de ANTIC 4 compuestos en tiempo real sobre el terreno: 8 píxeles de '
        'ancho (12 los cazas) y hasta 12 líneas de alto. Cada píxel ocupa dos ciclos de color, por eso se ven más anchos que altos.'),
      rejilla([os.path.join(IMG, 'spr_%s.png' % s) for s in ('torreta', 'tanque', 'tanqueh', 'andador', 'andador2', 'jet', 'tableta', 'explosion', 'restos')],
              5, AN, ['Torreta', 'Tanque', 'Tanque de calle', 'Droide (paso A)', 'Droide (paso B)', 'Caza', 'Tableta P', 'Explosión', 'Restos'], alto=36 * mm),
      Spacer(1, 3 * mm), img(os.path.join(IMG, 'torretas8.png'), AN, pie='La torreta en sus ocho direcciones: el cañón señala siempre hacia donde va a disparar.'),
      Table([[imgsolo(os.path.join(IMG, 'spr_nave.png'), 30 * mm),
              P('El interceptor <b>Vórtice Cero</b>: dos jugadores de la GTIA superpuestos (P0 y P1, a doble ancho) que mezclan '
                'sus colores. La llama del motor parpadea. Las balas enemigas son los jugadores P2 y P3, multiplexados por bandas '
                'con interrupciones de display list, y los disparos propios, los misiles.')]],
            colWidths=[36 * mm, AN - 36 * mm], style=[('VALIGN', (0, 0), (-1, -1), 'MIDDLE')])]
E += SPR
for n in '12345':
    nom, cuenta, cols = res[n]
    E += [PageBreak(), P('Fase %s · %s' % (n, NOMF[n]), 'h2')]
    txt = ', '.join('%d %s' % (v, {'TORRETA': 'torretas', 'TANQUE': 'tanques', 'TANQUEH': 'tanques de calle', 'ANDADOR': 'droides',
                                   'JET': 'cazas', 'JETD': 'cazas que derivan a la derecha', 'JETI': 'cazas que derivan a la izquierda',
                                   'JETC': 'cazadores'}[k]) for k, v in sorted(cuenta.items(), key=lambda x: -x[1]))
    E += [P('Recorrido de 256 filas (16 tramos); el último es la explanada del jefe. Enemigos: %s.' % txt)]
    mapas = [os.path.join(IMG, 'mapa%s_b.png' % n), os.path.join(IMG, 'mapa%s_a.png' % n)]
    caps = [cap('f%s_1.png' % n), cap('f%s_2.png' % n), cap('jefe%s.png' % n)]
    col_mapa = Table([[Image(m, width=38 * mm, height=38 * mm * 1024 / 320) for m in mapas]], colWidths=[40 * mm, 40 * mm])
    col_caps = [Image(os.path.join(IMG, 'paleta%s.png' % n), width=50 * mm, height=10 * mm), P('Paleta: fondo, PF0, PF1, PF2 y LEDs', 'pie')]
    for c in caps:
        col_caps += [Image(c, width=AN - 92 * mm, height=(AN - 92 * mm) * 480 / 768), Spacer(1, 2 * mm)]
    t = Table([[col_mapa, col_caps]], colWidths=[86 * mm, AN - 86 * mm])
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP')]))
    E += [t, P('Mapa completo de abajo (inicio, izquierda) arriba (jefe, derecha). Marcas: '
               '<font color="#E0B000">torretas</font>, <font color="#E03030">tanques</font>, '
               '<font color="#E07000">tanques de calle</font>, <font color="#00A890">droides</font>, cazas en blanco y '
               '<font color="#D040D0">cazadores</font>.', 'pie')]
E += [PageBreak(), P('Jefes', 'h2'),
      img(os.path.join(IMG, 'jefe_supertanque.png'), AN * 0.8, pie='SUPERTANQUE (fases 1 a 4): 48 × 48 píxeles, 72 caracteres propios. Orugas, cuatro núcleos rojos, cañones gemelos y lanzamisiles. Su casco toma el color del terreno de cada frente.'),
      rejilla([cap('jefe1.png'), cap('jefe2.png'), cap('jefe3.png'), cap('jefe4.png')], 4, AN, ['Autopista', 'Puerto', 'Desierto', 'Fortaleza']),
      PageBreak(),
      img(os.path.join(IMG, 'jefe_rodas.png'), AN * 0.8, pie='RODAS II (fase 5): la fortaleza volante de JANUS. Ojo central, brazos y motores laterales.'),
      img(cap('jefe5.png'), AN * 0.6, pie='RODAS II en combate'),
      PageBreak()]

# ---------------------------------------------------------------- MEMORIA
E += [P('Memoria del proyecto', 'h1'),
      P('Origen', 'h2'),
      P('El proyecto partió de una versión anterior del juego (VORTICE_CERO_14.xex) hecha con otra herramienta, que había '
        'quedado inservible: pantalla rota, transparencias de los sprites mal resueltas, un parpadeo que corría por la parte '
        'baja de la pantalla, un rendimiento muy pobre y ninguna fuente. Se desensambló por completo (el desensamblado se '
        'vuelve a ensamblar idéntico byte a byte y se conserva en <i>rescate/</i>) y, a la vista de su estado, se decidió '
        '<b>rehacer el motor desde cero</b> en ensamblador 6502, conservando el diseño: un matamarcianos vertical a lo Tiger-Heli '
        'con enemigos de tierra, un supertanque al final de cada fase y una última fase aérea.'),
      P('Arquitectura del motor', 'h2'),
      P('Pantalla y desplazamiento', 'h3'),
      P('El campo de juego es ANTIC modo 4 (40 × 23 caracteres de 4 × 8 píxeles a cuatro colores) con desplazamiento fino '
        'vertical (VSCROL). La pantalla es un anillo de 32 filas de 64 bytes en $A000; cada fila tiene su propia dirección '
        'en la display list (LMS), que la VBI actualiza al avanzar. Las filas nuevas se descomprimen desde el mapa: cada fase '
        'guarda solo sus filas únicas en RLE (código, repeticiones) y un índice de 256 filas; el suelo se guarda como 0 y se '
        'le aplica una de cuatro variantes según la posición para que no se note la rejilla. Junto al anillo hay una copia '
        'limpia del terreno (TRING, $AB00) de la que se lee siempre lo que hay debajo de un enemigo.'),
      P('Enemigos de tierra: sprites por software', 'h3'),
      P('Hay 8 huecos de enemigo; cada uno tiene 9 caracteres propios (del 56 al 127) que forman una ventana de 3 × 3 celdas. '
        'Para dibujar un enemigo se combina, celda a celda, el carácter del terreno con el gráfico del sprite mediante una '
        'máscara ((terreno AND máscara) OR gráfico). Los gráficos están pregenerados en bloques de 12 líneas por columna '
        'con sus máscaras y, para los que se mueven en horizontal, en cuatro desplazamientos. Cada bloque lleva además, por '
        'columna, la primera y última línea con algo y con LED, lo que permite saltarse las celdas vacías.'),
      P('Los LEDs rojos se consiguen con el bit 7 del carácter: en ANTIC 4 convierte el color 3 en PF3, que la VBI hace '
        'parpadear en rojo. Como el terreno también usa el color 3 (asfalto, hormigón), en esas celdas se recolorea; para que '
        'tanques y droides no arrastren un recuadro al moverse, cuando pisan terreno de color 3 se les apaga el LED y su '
        'píxel rojo pasa a claro.'),
      P('El presupuesto de tiempo manda: como mucho tres composiciones por vuelta del bucle y solo cuando el haz está fuera '
        'de la zona que se va a tocar (VCOUNT). La lógica avanza por vueltas (tick) y no por cuadros, de modo que una vuelta '
        'larga nunca deja enemigos a medias.'),
      P('Jugadores, misiles y balas', 'h3'),
      P('La nave son P0 y P1 superpuestos; los disparos, los misiles M0-M2 (el VECTOR LÁSER rellena M0 y M1 hasta arriba). '
        'Las seis balas enemigas usan P2 y P3 multiplexados: una interrupción de display list cada cuatro filas reposiciona '
        'los dos jugadores en la franja siguiente. El despachador de DLIs se ocupa también del color del borde, la fuente y '
        'la línea de marcador.'),
      P('Jefes', 'h3'),
      P('Los dos jefes miden 12 × 6 caracteres (48 × 48 píxeles) que se copian a los huecos de enemigo. Se mueven columna a '
        'columna restaurando desde TRING lo que dejan atrás. Sus núcleos se apagan en cuatro umbrales de vida; cada fase tiene '
        'su vida, su ritmo de fuego y su segundo ataque (abanico de 3, ráfaga dirigida, abanico de 5, alternancia y la '
        'estrella de RODAS II). Al morir, tres segundos de explosiones y el casco queda calcinado.'),
      P('Oleadas', 'h3'),
      P('Los enemigos de las fases de tierra no se colocan a mano: un generador (<i>tools/oleadas.py</i>) lee el terreno '
        'de cada tramo y busca sitios válidos para cada tipo (azoteas y explanadas para torretas, carriles de la autopista '
        'para tanques, calles para convoyes, terreno transitable y con espacio para patrullar para los droides). Cada fase '
        'tiene su semilla, su mezcla y una densidad que crece de tramo en tramo. En la fase 5 las escuadras de cazas se '
        'diseñan a mano con una separación que garantiza que nunca comparten celdas.'),
      P('Música y sonido', 'h3'),
      P('Un reproductor propio de tres voces en la VBI: bajo de 16 bits (canales 1 y 2 unidos a 1,79 MHz, afinación exacta), '
        'melodía en tono puro (canal 3) y batería (canal 4), sobre la que se superponen los efectos. Hay un tema por fase, '
        'cada uno en su tonalidad y tempo, y uno para los jefes. Las partituras están en <i>tools/musica.py</i>, '
        'escritas en corcheas, y se compilan a patrones de 16 filas que se reparten por los huecos libres de la memoria alta.'),
      P('Mapa de memoria', 'h2'),
      tabla([['Zona', 'Contenido'],
             ['$0080-$00F7', 'Página cero del juego'],
             ['$0600-$06FF', 'Arranque (apaga el BASIC) y tablas por fase: terreno transitable y terreno de color 3'],
             ['$2000-$7AB7', 'Código, datos de las fases 1-3, sprites, jefes, música (≈23 KB)'],
             ['$8000-$83FF', 'Juego de caracteres de la fase (terreno + 72 huecos de enemigo/jefe)'],
             ['$8400-$89FF', 'Logo del título (caracteres y pantalla) y patrones de música'],
             ['$8C00-$8FFF', 'Fuente del sistema en RAM (con la Ó)'],
             ['$9000-$97FF', 'Jugadores y misiles (resolución de una línea)'],
             ['$9800-$9FFF', 'Logo del final y patrones de música'],
             ['$A000-$A7FF', 'Anillo de pantalla (32 × 64)'],
             ['$A800-$AAFF', 'Display lists de juego, título y final; línea de marcador'],
             ['$AB00-$AFFF', 'Copia limpia del terreno (32 × 40)'],
             ['$B000-$B1FF', 'Variables'],
             ['$B200-$BFFF', 'Datos de las fases 4 y 5 y patrones de música']],
            [32 * mm, AN - 32 * mm]),
      P('Formatos de distribución', 'h2'),
      P('El <b>XEX</b> lleva un bloque de arranque que desconecta el BASIC antes de cargar los datos que van debajo de su ROM. '
        'El <b>ATR</b> es un disco autoarrancable sin DOS: tres sectores con un cargador propio que lee el XEX tal cual desde el '
        'sector 4 y ejecuta sus bloques de inicio. El <b>CAR</b> es un AtariMax de 1 Mbit: el banco 0 copia el cargador a la RAM, '
        'este lee el XEX de los bancos siguientes guardando aparte lo que va bajo el cartucho, apaga el cartucho, coloca esos '
        'datos y arranca el juego.'),
      P('Herramientas y construcción', 'h2'),
      P('Ensamblador y enlazador ca65/ld65 (cc65), Python 3 para generadores y empaquetado, y el emulador Atari800 7.2.1 '
        'controlado desde su monitor para las pruebas automáticas (capturas por línea de barrido, perfiles de tiempo y '
        'medida de cuadros perdidos). Para construirlo todo:'),
      Paragraph('cd fuentes<br/>./build.sh&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;# genera datos y música, ensambla y crea build/vortice_cero.xex<br/>'
                './empaquetado/build_formatos.sh&nbsp;&nbsp;# crea el .atr y el .car', st['mono']),
      tabla([['Carpeta', 'Contenido'],
             ['src/', 'Motor (game.s), configuración del enlazador y datos generados'],
             ['gfx/', 'Gráficos en texto: fases, sprites, jefes y logos'],
             ['tools/', 'gen.py (datos), oleadas.py (enemigos), musica.py (música), mkxex.py, fixbr.py, prueba.sh'],
             ['empaquetado/', 'Cargadores y generadores del disco (ATR) y del cartucho (CAR)'],
             ['doc/', 'Generadores de este libro y sus imágenes'],
             ['rescate/', 'Desensamblado de la versión original rota, reensamblable byte a byte']],
            [28 * mm, AN - 28 * mm]),
      P('La compilación de prueba (<i>tools/prueba.sh</i>) lee la palanca de la dirección $0600 en lugar del hardware y añade '
        'ganchos para empezar en cualquier fase, ir rápido al jefe o saltar al final, lo que permite verificar cada parte en el '
        'emulador sin intervención.'),
      P('Historial', 'h2'),
      tabla([['Versión', 'Cambios'],
             ['v0.1-0.2', 'Rescate: desensamblado completo y motor nuevo (anillo con desplazamiento fino, sprites por software con máscara). Nuevo título arcade.'],
             ['v0.3-0.4', 'Final arcade, LEDs rojos, balas rosas, tanques horizontales, torretas de ocho direcciones, power-up y truco.'],
             ['v0.5', 'Cinco fases, SUPERTANQUE y RODAS II, VECTOR LÁSER, rendimiento (de 49 a 1 cuadro perdido de cada 100).'],
             ['v0.6', 'Droides más pequeños y en patrulla, tanques como los originales, scroll más rápido.'],
             ['v0.7', 'Primera música, droides nuevos según el boceto, rastro atenuado.'],
             ['v0.8-0.9', 'Música rehecha (tres voces limpias), oleadas generadas según el terreno, cazas nuevos, jefes con ataques propios, '
                          'dificultad creciente, sin recuadros en carretera, impacto en el fuselaje, llama animada.'],
             ['v0.10', 'Sin modo «attract» del sistema.'],
             ['V1.0', 'Truco arriba-arriba-abajo-abajo solo en el título, formatos XEX, ATR y CAR, este libro.']],
            [22 * mm, AN - 22 * mm]),
      P('Créditos', 'h2'),
      P('<b>Vórtice Cero · Corazón de Hierro</b> — diseño, gráficos de referencia, carátula y dirección: <b>Tony C. Ware</b>. '
        'Juego para Atari de 8 bits, © 2026 Tony C. Ware.')]

doc.multiBuild(E)
print('ok', SALIDA)
