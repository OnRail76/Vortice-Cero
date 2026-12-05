"""Vórtice Cero · reparto de enemigos de las fases de tierra, leyendo el terreno de cada tramo.
Cada fase tiene su semilla (siempre sale lo mismo), su mezcla de enemigos y su dificultad;
dentro de la fase la densidad sube tramo a tramo.  Devuelve (tramo, fila, x, tipo)."""
import random

TORRE_OK = {'B5', 'B8', 'B2', 'B4', 'B6', 'PA', 'PL', 'PT', 'BV'}   # azoteas y explanadas
VIA_V = {'VA', 'VM', 'VC'}                                           # asfalto de la autopista
ANDABLE_DEF = {'G0', 'G1', 'G2', 'G3', 'PA', 'PL', 'PT'}

# mezcla por fase: (torretas, tanques en la autopista, convoyes, andadores) y enemigos por tramo
MEZCLA = {1: ((4, 3, 3, 3), (3, 5)),
          2: ((6, 3, 2, 2), (3, 6)),
          3: ((4, 3, 2, 4), (3, 6)),
          4: ((7, 3, 2, 3), (4, 6))}

def generar(mod, n):
    rnd = random.Random(1986 + 31 * n)
    andable = getattr(mod, 'ANDABLE', ANDABLE_DEF)
    torres = getattr(mod, 'TORRES', TORRE_OK)
    pesos, (dmin, dmax) = MEZCLA[n]
    out = []
    ntr = len(mod.RECORRIDO)
    for i, nombre in enumerate(mod.RECORRIDO):
        if nombre == 'arena' or i == 0:
            continue                                  # el primer tramo, de respiro; la explanada, del jefe
        t = mod.TRAMOS[nombre]
        H, W = len(t), len(t[0])
        prog = (i - 1) / max(1, ntr - 3)
        cupo = round(dmin + (dmax - dmin) * prog + rnd.uniform(-0.6, 0.6))
        ocupado = set()

        def libre(r0, r1, c0, c1):
            return all((r, c) not in ocupado for r in range(r0, r1) for c in range(c0, c1))

        def marca(r0, r1, c0, c1):
            for r in range(r0 - 1, r1 + 1):
                for c in range(c0 - 1, c1 + 1):
                    ocupado.add((r, c))

        def ok(r, x):
            cs = range((x + 1) // 4, (x + 6) // 4 + 1)
            return 0 <= x <= 148 and r + 1 < H and all(c < W and t[r + a][c] in andable for a in (0, 1) for c in cs)

        def sitios(tipo):
            s = []
            if tipo == 'TORRETA':
                for r in range(1, H - 2):
                    for c in range(0, W - 1):
                        if all(t[r + a][c + b] in torres for a in (0, 1) for b in (0, 1)) and libre(r, r + 2, c, c + 2):
                            s.append((r, c * 4, [(r, r + 2, c, c + 2)]))
            elif tipo == 'TANQUE':
                for r in range(1, H - 2):
                    for x in (68, 76, 84):
                        c = x // 4
                        if all(t[r + a][c + b] in VIA_V for a in (0, 1) for b in (0, 1)) and libre(r - 3, r + 5, c, c + 2):
                            s.append((r, x, [(r - 3, r + 5, c, c + 2)]))
            elif tipo == 'TANQUEH':
                for r in range(0, H):
                    if sum(1 for c in range(W) if t[r][c] == 'HT') > 20 and libre(r, r + 2, 0, 15) and libre(r, r + 2, 25, W):
                        s.append((r, None, [(r, r + 2, 0, W)]))
            else:   # ANDADOR: hace falta sitio para patrullar (4 posiciones seguidas)
                for r in range(1, H - 2):
                    for x in range(4, 144, 4):
                        if all(ok(r, x + k) for k in (0, 6, 12, 16)) and libre(r - 1, r + 3, x // 4, x // 4 + 4):
                            s.append((r, x, [(r - 1, r + 3, x // 4, x // 4 + 4)]))
            return s

        tipos = ['TORRETA', 'TANQUE', 'TANQUEH', 'ANDADOR']
        puestos = 0
        intentos = 0
        while puestos < cupo and intentos < 40:
            intentos += 1
            tipo = rnd.choices(tipos, pesos)[0]
            s = sitios(tipo)
            if not s:
                continue
            r, x, zonas = rnd.choice(s)
            for z in zonas: marca(*z)
            if tipo == 'TANQUEH':
                k = rnd.choice((1, 1, 2, 2, 3)) if n > 1 else rnd.choice((1, 2, 2, 3))
                izq = rnd.random() < 0.5
                x0 = rnd.randrange(2, 40)
                for j in range(k):
                    out.append((i, r, min(146, x0 + 20 * j) if izq else max(2, 146 - x0 - 20 * j), 'TANQUEH'))
                puestos += k
            elif tipo == 'ANDADOR':
                k = rnd.choices((1, 2, 3), (5, 3, 2))[0]
                while k > 1 and not all(ok(r, x + 12 * (k - 1) + d) for d in (0, 6)):
                    k -= 1
                for j in range(k):
                    out.append((i, r, min(148, x + 12 * j), 'ANDADOR'))
                puestos += k
            else:
                out.append((i, r, x, tipo))
                puestos += 1
    return out
