#!/usr/bin/env python3
"""Vórtice Cero · música POKEY, menos es más: tres voces limpias.
  bajo     canales 1+2 unidos (16 bits, reloj de 1,79 MHz): afinación exacta y graves de verdad
  melodía  canal 3, tono puro a 64 kHz, sin vibrato ni arpegios
  batería  canal 4 (bombo, caja, charles); los efectos del juego lo pisan mientras suenan
Notación: 8 corcheas por compás ('.' alarga la anterior, '-' silencio); la batería va en semicorcheas.
Genera src/musdata.s"""
import math, os

NOMBRE = 'C C# D D# E F F# G G# A A# B'.split()
def midi(t): return NOMBRE.index(t[:-1]) + 12 * (int(t[-1]) + 1)
def hz(m): return 440 * 2 ** ((m - 69) / 12)

CLK64, CLK179 = 63921.0, 1789773.0
LBASE = midi('C4')                  # melodía: C4..B5 (24 notas)
BBASE = midi('C1')                  # bajo: C1..B3 (36 notas)
LEAD = [round(CLK64 / (2 * hz(LBASE + i)) - 1) for i in range(24)]
BASS = [round(CLK179 / (2 * hz(BBASE + i)) - 7) for i in range(36)]

# envolventes: ataque/caída hasta el sostenido (se mantiene); el silencio salta a 'apagado'
LENV = [7, 7, 6, 6, 5, 5, 5, 4, 4]            # sostenido 4 (por debajo de los efectos)
BENV = [8, 8, 7, 6, 6, 5, 5, 4, 4, 3]          # sostenido 3
# batería: (control, frecuencia inicial, desliz por cuadro, volúmenes)
DRUM = {'K': (0xA0, 30, 14, [9, 8, 6, 5, 3, 2, 1, 0]),
        'S': (0x80, 7, 0, [7, 6, 5, 4, 3, 2, 1, 1, 0]),
        'H': (0x80, 1, 0, [3, 1, 0])}
DORD = 'KSH'

def corcheas(txt, base):
    """'C5 . G4 -' en corcheas -> 16 semicorcheas codificadas"""
    t = txt.split(); assert len(t) == 8, txt
    out = []
    for x in t:
        if x == '.': out += [0, 0]
        elif x == '-': out += [1, 0]
        else:
            n = midi(x) - base; assert 0 <= n < (24 if base == LBASE else 36), x
            out += [n + 2, 0]
    return tuple(out)

def bateria(txt):
    t = txt.split(); assert len(t) == 16, txt
    return tuple(0 if x == '.' else DORD.index(x) + 2 for x in t)

BAT = {'base': 'K . H . S . H . K . H . S . H .',
       'doble': 'K . H . S . H . K . K . S . H .',
       'remate': 'K . H . S . H . K . S . S S S S',
       'intro': 'K . . . H . . . K . . . H . . .',
       'jefe': 'K . K . S . K . K . K . S . K H',
       'jefe2': 'K . K . S . K . K . S . S S S S',
       'nada': '. . . . . . . . . . . . . . . .'}

ACORDES = {'m': 'menor', '': 'mayor'}
def raiz(ac):
    """'Cm' -> C2 (MIDI), 'G#' -> G#1/G#2 según quede más cerca de C2"""
    n = ac.rstrip('m')
    m = NOMBRE.index(n) + midi('C2')
    if m > midi('F#2'): m -= 12
    return m

def bajo(ac, figura):
    r = raiz(ac)
    tok = []
    for f in figura.split():
        if f in '.-': tok.append(f); continue
        m = r + {'R': 0, 'O': 12, 'Q': 7, 'T': 1}[f]
        tok.append(NOMBRE[m % 12] + str(m // 12 - 1))
    return ' '.join(tok)

class Tema:
    def __init__(s, nombre, vel):
        s.nombre, s.vel, s.comp, s.bucle = nombre, vel, [], 0
    def c(s, lead, ac, fig, bat):
        s.comp.append((corcheas(lead, LBASE) if lead else (0,) * 16,
                       corcheas(bajo(ac, fig), BBASE) if ac else (0,) * 16,
                       bateria(BAT[bat])))

MARCHA = 'R R O R R O R Q'
SILENCIO = '- . . . . . . .'

def tema(nombre, vel, progA, melA, progB, melB, bat='base', fig=MARCHA):
    T = Tema(nombre, vel)
    T.c(None, progA[0], fig, 'intro')
    T.c(None, progA[0], fig, 'remate')
    T.bucle = len(T.comp)
    for prog, mel in ((progA, melA), (progA, melA), (progB, melB)):
        for i in range(8):
            T.c(mel[i], prog[i], fig, 'remate' if i == 7 else bat)
    return T

def fase1():   # Do menor · 112 BPM
    return tema('FASE1', (8, 8),
        ['Cm', 'Cm', 'G#', 'A#', 'Cm', 'Fm', 'G#', 'G'],
        ['C5 . . G4 C5 . D#5 .', 'D5 . C5 . G4 . . .', 'C5 . . G#4 C5 . D#5 .', 'F5 . D5 . A#4 . . .',
         'G5 . . D#5 C5 . D#5 .', 'F5 . . . G#4 . C5 .', 'D#5 . C5 . G#4 . C5 .', 'D5 . . . B4 . G4 .'],
        ['G#', 'A#', 'Cm', 'Cm', 'Fm', 'G', 'Cm', 'G'],
        ['D#5 . . . C5 . . .', 'D5 . . . F5 . . .', 'G5 . . . D#5 . C5 .', 'G4 . . . - . . .',
         'F5 . . . G#4 . C5 .', 'B4 . . . D5 . G5 .', 'G5 . F5 . D#5 . D5 .', 'D5 . . . B4 . . .'])

def fase2():   # Re menor · 120 BPM
    return tema('FASE2', (8, 7),
        ['Dm', 'A#', 'C', 'Dm', 'Dm', 'Gm', 'A#', 'A'],
        ['D5 . . A4 D5 . F5 .', 'F5 . D5 . A#4 . . .', 'E5 . . C5 G4 . C5 .', 'D5 . . . A4 . . .',
         'F5 . . D5 A4 . D5 .', 'G5 . F5 . D5 . A#4 .', 'D5 . F5 . D5 . A#4 .', 'C#5 . . . E5 . A4 .'],
        ['Gm', 'A', 'Dm', 'Dm', 'A#', 'C', 'A', 'A'],
        ['A#4 . . . D5 . G5 .', 'E5 . . . C#5 . A4 .', 'F5 . . . E5 . D5 .', 'A4 . . . - . . .',
         'D5 . . . F5 . D5 .', 'E5 . . . G5 . E5 .', 'E5 . C#5 . A4 . C#5 .', 'E5 . . . - . . .'],
        bat='doble')

def fase3():   # Mi menor · 112 BPM
    return tema('FASE3', (8, 8),
        ['Em', 'C', 'D', 'Em', 'Em', 'Am', 'C', 'B'],
        ['E5 . . B4 E5 . G5 .', 'G5 . E5 . C5 . . .', 'F#5 . . D5 A4 . D5 .', 'E5 . . . B4 . . .',
         'G5 . . E5 B4 . E5 .', 'A4 . C5 . E5 . C5 .', 'E5 . . . G5 . E5 .', 'D#5 . . . F#5 . B4 .'],
        ['C', 'D', 'Em', 'Em', 'Am', 'B', 'Em', 'B'],
        ['E5 . . . C5 . G4 .', 'F#5 . . . D5 . A4 .', 'G5 . . . F#5 . E5 .', 'B4 . . . - . . .',
         'C5 . . . E5 . A4 .', 'B4 . . . D#5 . F#5 .', 'G5 . F#5 . E5 . D#5 .', 'B4 . . . - . . .'],
        fig='R R R O R R R Q')

def fase4():   # La menor · 128 BPM
    return tema('FASE4', (7, 7),
        ['Am', 'F', 'G', 'Am', 'Am', 'Dm', 'F', 'E'],
        ['A4 . . C5 E5 . C5 .', 'F5 . E5 . C5 . . .', 'D5 . . B4 G4 . B4 .', 'C5 . . . A4 . . .',
         'E5 . . C5 A4 . E5 .', 'F5 . E5 . D5 . A4 .', 'C5 . A4 . F4 . A4 .', 'B4 . . . G#4 . E4 .'],
        ['F', 'G', 'Am', 'Am', 'Dm', 'E', 'Am', 'E'],
        ['A4 . . . C5 . F5 .', 'D5 . . . B4 . G4 .', 'E5 . . . C5 . A4 .', 'A4 . . . - . . .',
         'D5 . . . F5 . D5 .', 'E5 . . . G#4 . B4 .', 'C5 . B4 . A4 . G#4 .', 'E4 . . . - . . .'],
        bat='doble')

def fase5():   # Sol menor · 138 BPM
    return tema('FASE5', (6, 7),
        ['Gm', 'D#', 'F', 'Gm', 'Gm', 'Cm', 'D#', 'D'],
        ['G4 . . D5 G5 . D5 .', 'D#5 . D5 . A#4 . G4 .', 'F5 . . C5 A4 . C5 .', 'D5 . . . A#4 . . .',
         'G5 . . D5 A#4 . D5 .', 'D#5 . D5 . C5 . G4 .', 'A#4 . D#5 . G5 . D#5 .', 'F#5 . . . D5 . A4 .'],
        ['D#', 'F', 'Gm', 'Gm', 'Cm', 'D', 'Gm', 'D'],
        ['G4 . . . A#4 . D#5 .', 'F5 . . . C5 . A4 .', 'A#4 . . . D5 . G5 .', 'G5 . . . - . . .',
         'D#5 . . . C5 . G4 .', 'A4 . . . D5 . F#5 .', 'G5 . F5 . D5 . A#4 .', 'A4 . . . - . . .'],
        bat='doble')

def jefe():    # Do menor · 150 BPM, ostinato con la segunda menor
    T = Tema('JEFE', (6, 6))
    prog = ['Cm', 'Cm', 'C#', 'Cm', 'Cm', 'Cm', 'G#', 'G']
    mel = ['C5 . . . . . . .', 'D#5 . . . D5 . . .', 'C#5 . . . . . . .', 'C5 . . . G4 . . .',
           'G5 . . . F5 . D#5 .', 'D5 . . . C5 . . .', 'C5 . . . D#5 . . .', 'D5 . . . B4 . . .']
    for i in range(8):
        T.c(None, prog[i], 'R R O R R O R O', 'jefe2' if i == 7 else 'jefe')
    for i in range(8):
        T.c(mel[i], prog[i], 'R R O R R O R O', 'jefe2' if i == 7 else 'jefe')
    return T

TEMAS = [fase1(), fase2(), fase3(), fase4(), fase5(), jefe()]

def main():
    pats, pid = [], {}
    def P(p):
        if p not in pid: pid[p] = len(pats); pats.append(p)
        return pid[p]
    temas = [(T, [[P(v) for v in comp] for comp in T.comp]) for T in TEMAS]
    assert len(pats) < 256
    L = ['; generado por tools/musica.py · no editar', '        .segment "CODE"']
    def row(nm, vals): L.append('%s: .byte %s' % (nm, ','.join('$%02X' % (v & 255) for v in vals)))
    row('MU_LEAD', LEAD)
    row('MU_BLO', [v & 255 for v in BASS])
    row('MU_BHI', [v >> 8 for v in BASS])
    row('MU_LENV', LENV)
    row('MU_BENV', BENV)
    L.append('MU_LSUS = %d' % (len(LENV) - 1))
    L.append('MU_BSUS = %d' % (len(BENV) - 1))
    denv, dofs = [], []
    for k in DORD:
        dofs.append(len(denv)); denv += DRUM[k][3]
    row('MU_DENV', denv)
    row('MU_DOFS', dofs)
    row('MU_DCTL', [DRUM[k][0] for k in DORD])
    row('MU_DF', [DRUM[k][1] for k in DORD])
    row('MU_DSL', [DRUM[k][2] for k in DORD])
    L.append('MU_PLO: .byte ' + ','.join('<MP%d' % i for i in range(len(pats))))
    L.append('MU_PHI: .byte ' + ','.join('>MP%d' % i for i in range(len(pats))))
    for k, (T, c) in enumerate(temas):
        L.append('MU_T%d: .byte %s' % (k, ','.join(str(v) for f in c for v in f)))
    row('MU_LEN', [len(c) for T, c in temas])
    row('MU_LOOP', [T.bucle for T, c in temas])
    row('MU_SPD0', [T.vel[0] - 1 for T, c in temas])
    row('MU_SPD1', [T.vel[1] - 1 for T, c in temas])
    L.append('MU_TLO: .byte ' + ','.join('<MU_T%d' % k for k in range(len(temas))))
    L.append('MU_THI: .byte ' + ','.join('>MU_T%d' % k for k in range(len(temas))))
    # patrones: primero a los huecos libres de memoria alta
    huecos = [('MUSA', 0x260 // 16), ('MUSB', 0x240 // 16), ('MUSC', 0x300 // 16)]
    k = 0
    for seg, cab in huecos:
        L.append('        .segment "%s"' % seg)
        for i in range(k, min(k + cab, len(pats))):
            row('MP%d' % i, pats[i])
        k = min(k + cab, len(pats))
    L.append('        .segment "CODE"')
    for i in range(k, len(pats)):
        row('MP%d' % i, pats[i])
    os.makedirs('src', exist_ok=True)
    open('src/musdata.s', 'w').write('\n'.join(L) + '\n')
    for T, c in temas:
        bpm = 3600 / (sum(T.vel) / 2 * 4)
        print('%s: %d compases · %.0f BPM' % (T.nombre, len(c), bpm))
    err = max(abs(1200 * math.log2((CLK64 / (2 * (LEAD[i] + 1))) / hz(LBASE + i))) for i in range(24))
    print('patrones %d · peor desafinación de la melodía %.0f cents' % (len(pats), err))

if __name__ == '__main__':
    main()
