# Vórtice Cero · fase 3: EL DESIERTO (dunas, carretera, oleoducto, búnkeres, rocas y pista)
#   .  arena (COLBK)   d  marrón oscuro   w  blanco   g  hormigón / asfalto
from comun import S, base, edificio, objeto, cruce, explanada, arena, convoy, patrulla
NOMBRE = "EL DESIERTO"
COLORES = (0x28, 0x20, 0x0E, 0x06, 0x44)
VARIANTES = (0, 2, 3, 1, 0, 3, 2, 1)
CH = {}
def ch(n, t): CH[n] = S(t)
ch('G0', '.... .... .... ..dd .dd. .... .... ....')
ch('G1', '.... .... .... .... .... .... d... ....')
ch('G2', '.... dd.. ..dd .... .... .... .... ....')
ch('G3', '.... .... .... .... .... ..d. .... ....')
ch('VL', 'dggg dggg dggg dggg dggg dggg dggg dggg')
ch('VR', 'gggd gggd gggd gggd gggd gggd gggd gggd')
ch('VA', 'gggg gggg gggg gggg gggg gggg gggg gggg')
ch('VC', 'gwgg gwgg gwgg gwgg gggg gggg gggg gggg')
ch('VM', 'gggg gggg gggg gdgg gggg gggg gggg gggg')
# oleoducto (la «calle horizontal»): tubo claro con juntas y sombra en la arena
ch('HT', '.... .... .... .... dddd wwww wwww gggg')
ch('HB', 'gggg dddd .... .... .... .... .... ....')
ch('HE', 'gdgg dddd .... .... .... .... .... ....')
# búnkeres: hormigón con troneras
ch('B7', 'dddd dwww dwgg dwgg dwgg dwgg dwgg dwgg')
ch('B8', 'dddd wwww gggg gggg gggg gggg gggg gggg')
ch('B9', 'dddd wwwd ggwd ggwd ggwd ggwd ggwd ggwd')
ch('B4', 'dwgg dwgg dwgg dwgg dwgg dwgg dwgg dwgg')
ch('B5', 'gggg gggg gggg gggg gggg gggg gggg gggg')
ch('B6', 'ggwd ggwd ggwd ggwd ggwd ggwd ggwd ggwd')
ch('B1', 'dwgg dwgg dwgg dddd dddd dwgg dwww dddd')
ch('B2', 'gggg gggg gggg dddd dddd gggg wwww dddd')
ch('B3', 'ggwd ggwd ggwd dddd dddd ggwd wwwd dddd')
ch('BV', 'gggg gwwg gwdg gddg gwwg gggg gggg gggg')
ch('BS', 'd... d... d... d... d... d... d... d...')
ch('BT', 'dddd .... .... .... .... .... .... ....')
# rocas
ch('T1', '.... ..dd .dww dwww dwwd dwdd ddwd dwdd')
ch('T2', '.... d... wd.. wwd. wwdd dwwd ddwd dwdd')
ch('T3', 'dwdd ddwd .ddd ..dd .... .... .... ....')
ch('T4', 'dddd dwdd dd.. d... .... .... .... ....')
# pista de aterrizaje
ch('PA', 'gggg gggg gggg gggg gggg gggg gggg gggg')
ch('PL', 'gwgg gwgg gwgg gggg gggg gwgg gwgg gwgg')
ch('PT', 'wwww gggg gggg gggg gggg gggg gggg gggg')
ch('FN', 'd.d. dddd d.d. .... .... .... .... ....')

TRAMOS = {}
t = base(16)
for (x, y) in [(3, 2), (11, 7), (6, 12), (28, 3), (34, 9), (26, 13)]: objeto(t, x, y)
TRAMOS['dunas'] = t
t = base(16); edificio(t, 3, 3, 7, 4, [(3, 1)]); edificio(t, 28, 8, 8, 5, [(2, 2), (5, 2)]); objeto(t, 12, 11); objeto(t, 34, 2)
TRAMOS['bunker'] = t
t = base(16); cruce(t, 6); objeto(t, 4, 11); objeto(t, 31, 1)
TRAMOS['oleoducto'] = t
t = base(16); explanada(t, 25, 1, 14, 13); explanada(t, 1, 4, 12, 9); objeto(t, 4, 14)
TRAMOS['pista'] = t
TRAMOS['arena'] = arena()

RECORRIDO = ['dunas', 'bunker', 'oleoducto', 'pista', 'dunas', 'bunker', 'oleoducto', 'dunas',
             'pista', 'bunker', 'oleoducto', 'dunas', 'bunker', 'pista', 'oleoducto', 'arena']

ENEMIGOS = []
def e(tr, fy, x, tipo): ENEMIGOS.append((tr, fy, x, tipo))
for tr in (1, 5, 9, 12):
    e(tr, 4, 20, 'TORRETA'); e(tr, 9, 120, 'TORRETA'); e(tr, 9, 136, 'TORRETA'); patrulla(e, tr, 13, 40)
for tr in (3, 8, 13):
    e(tr, 3, 112, 'TORRETA'); e(tr, 8, 140, 'TORRETA'); e(tr, 7, 20, 'TORRETA'); patrulla(e, tr, 10, 32)
for k, tr in enumerate((2, 6, 10, 14)):
    convoy(e, tr, 6, k % 2 == 1)
for tr in (0, 4, 7, 11):
    e(tr, 3, 70, 'TANQUE'); e(tr, 10, 78, 'TANQUE'); patrulla(e, tr, 8, 30); patrulla(e, tr, 5, 112)
