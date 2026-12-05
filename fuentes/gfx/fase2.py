# Vórtice Cero · fase 2: EL PUERTO (agua, muelles de hormigón, puentes, naves y barcas)
#   .  agua (COLBK)   d  azul marino   w  blanco   g  hormigón
from comun import S, base, edificio, objeto, cruce, explanada, arena, convoy, patrulla
NOMBRE = "EL PUERTO"
COLORES = (0x84, 0x80, 0x0E, 0x06, 0x44)
VARIANTES = (0, 3, 1, 2, 3, 0, 2, 1)
CH = {}
def ch(n, t): CH[n] = S(t)
ch('G0', '.... .... .ww. .... .... .... .... ....')
ch('G1', '.... .... .... .... .... w... .... ...w')
ch('G2', '.... .... .... .... ..ww .... .... ....')
ch('G3', '.... ww.. .... .... .... .... ...w ....')
ch('VL', 'dwgg dwgg dwgg dwgg dwgg dwgg dwgg dwgg')
ch('VR', 'ggwd ggwd ggwd ggwd ggwd ggwd ggwd ggwd')
ch('VA', 'gggg gggg gggg gggg gggg gggg gggg gggg')
ch('VC', 'gggg gggg gggg dddd gggg gggg gggg dddd')
ch('VM', 'gggg gggg gdgg gggg gggg gggg gggd gggg')
ch('HT', 'wwww dddd gggg gggg gggg gggg gggg gggg')
ch('HB', 'gggg gggg gggg gggg gggg gggg dddd wwww')
ch('HE', 'gggg gggg gggg dgdg gggg gggg dddd wwww')
ch('B7', 'gggg gwdw gwdw gwdw gwdw gwdw gwdw gwdw')
ch('B8', 'gggg wdwd wdwd wdwd wdwd wdwd wdwd wdwd')
ch('B9', 'gggg wdwg wdwg wdwg wdwg wdwg wdwg wdwg')
ch('B4', 'gwdw gwdw gwdw gwdw gwdw gwdw gwdw gwdw')
ch('B5', 'wdwd wdwd wdwd wdwd wdwd wdwd wdwd wdwd')
ch('B6', 'wdwg wdwg wdwg wdwg wdwg wdwg wdwg wdwg')
ch('B1', 'gwdw gwdw gwdw gwdw gwdw gwdw gggg dddd')
ch('B2', 'wdwd wdwd wdwd wdwd wdwd wdwd gggg dddd')
ch('B3', 'wdwg wdwg wdwg wdwg wdwg wdwg gggg dddd')
ch('BV', 'wdwd wggw wddw wddw wggw wdwd wdwd wdwd')
ch('BS', 'dd.. dd.. dd.. dd.. dd.. dd.. dd.. dd..')
ch('BT', 'dddd dddd .... .... .... .... .... ....')
ch('T1', '...w ..ww .wwg .wgg wwgg wggd wggd wggd')
ch('T2', 'w... ww.. gww. ggw. ggww dggw dggw dggw')
ch('T3', 'wggd wggd wwgg .wgg .wwg ..ww ...d ....')
ch('T4', 'dggw dggw ggww ggw. gww. ww.. d... ....')
ch('PA', 'gggg gggg gggg gggg gggg gggg gggg gggg')
ch('PL', 'wggg wggg wggg wggg wggg wggg wggg wggg')
ch('PT', 'wwww gggg gggg gggg gggg gggg gggg gggg')
ch('FN', 'dddd wdwd dddd .... .... .... .... ....')

TRAMOS = {}
t = base(16)
for (x, y) in [(3, 2), (9, 6), (5, 11), (27, 1), (33, 5), (29, 10), (35, 12)]: objeto(t, x, y)
TRAMOS['barcas'] = t
t = base(16); explanada(t, 1, 2, 13, 11); edificio(t, 2, 4, 8, 5, [(3, 2)]); explanada(t, 26, 5, 13, 9); objeto(t, 31, 1)
TRAMOS['muelle'] = t
t = base(16); cruce(t, 6); objeto(t, 4, 1); objeto(t, 30, 11); objeto(t, 10, 12)
TRAMOS['puente'] = t
t = base(16); explanada(t, 25, 1, 14, 13); edificio(t, 27, 3, 10, 6, [(3, 2), (6, 3)]); explanada(t, 1, 6, 12, 8); objeto(t, 4, 1)
TRAMOS['naves'] = t
TRAMOS['arena'] = arena()

RECORRIDO = ['barcas', 'muelle', 'puente', 'barcas', 'naves', 'muelle', 'puente', 'barcas',
             'naves', 'puente', 'muelle', 'barcas', 'naves', 'puente', 'muelle', 'arena']

ENEMIGOS = []
def e(tr, fy, x, tipo): ENEMIGOS.append((tr, fy, x, tipo))
# muelle: torretas en las explanadas; naves: torretas y andadores; puente: convoyes
for tr in (1, 5, 10, 14):
    e(tr, 3, 8, 'TORRETA'); e(tr, 10, 40, 'TORRETA'); e(tr, 7, 112, 'TORRETA'); patrulla(e, tr, 12, 112)
for tr in (4, 8, 12):
    e(tr, 2, 112, 'TORRETA'); e(tr, 2, 140, 'TORRETA'); patrulla(e, tr, 9, 20); e(tr, 11, 44, 'TORRETA')
for k, tr in enumerate((2, 6, 9, 13)):
    convoy(e, tr, 6, k % 2 == 0)
for tr in (0, 3, 7, 11):
    e(tr, 4, 70, 'TANQUE'); e(tr, 12, 78, 'TANQUE')
ANDABLE = {'PA', 'PL', 'PT'}
TORRES = {'B5', 'B8', 'B2', 'B4', 'B6', 'PA', 'PL', 'PT', 'BV', 'T1', 'T2', 'T3', 'T4'}
