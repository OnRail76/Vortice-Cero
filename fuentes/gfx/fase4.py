# Vórtice Cero · fase 4: LA FORTALEZA (hormigón, murallas, silos, búnkeres y helipuertos)
#   .  hormigón oscuro (COLBK)   d  negro   w  blanco   g  hormigón claro
from comun import S, base, edificio, objeto, cruce, explanada, arena, convoy, patrulla
NOMBRE = "LA FORTALEZA"
COLORES = (0x04, 0x00, 0x0C, 0x08, 0x44)
VARIANTES = (0, 1, 0, 2, 0, 3, 0, 1)
CH = {}
def ch(n, t): CH[n] = S(t)
ch('G0', '.... .... .... .... .... .... .... ....')
ch('G1', 'd... d... d... d... d... d... d... dddd')
ch('G2', '.... .... .... ..d. .... .... .... ....')
ch('G3', '.... .... .... .... .... .... .... dddd')
ch('VL', 'wddd wddd wddd wddd wddd wddd wddd wddd')
ch('VR', 'dddw dddw dddw dddw dddw dddw dddw dddw')
ch('VA', 'dddd dddd dddd dddd dddd dddd dddd dddd')
ch('VC', 'dwdd dwdd dwdd dwdd dddd dddd dddd dddd')
ch('VM', 'dddd dddd ddgd dddd dddd dddd dddd dddd')
# murallas horizontales: almenas claras y sombra
ch('HT', 'gwgw gwgw gggg gggg gggg gggg gggg gggg')
ch('HB', 'gggg gggg gggg gggg gggg gggg dddd dddd')
ch('HE', 'gggg gdgg gggg gggg gggg gdgg dddd dddd')
ch('B7', 'wwww wggg wggg wggg wggg wggg wggg wggg')
ch('B8', 'wwww gggg gdgg gggg gggg gggg gdgg gggg')
ch('B9', 'wwww gggd gggd gggd gggd gggd gggd gggd')
ch('B4', 'wggg wggg wggg wggg wggg wggg wggg wggg')
ch('B5', 'gggg gggg gggg gdgg gggg gggg gggg gggg')
ch('B6', 'gggd gggd gggd gggd gggd gggd gggd gggd')
ch('B1', 'wggg wggg wggg wggg wggg wggg dddd dddd')
ch('B2', 'gggg gggg gggg gggg gggg gggg dddd dddd')
ch('B3', 'gggd gggd gggd gggd gggd gggd dddd dddd')
ch('BV', 'gggg gddg gdwg gddg gggg gggg gggg gggg')
ch('BS', 'dd.. dd.. dd.. dd.. dd.. dd.. dd.. dd..')
ch('BT', 'dddd dddd .... .... .... .... .... ....')
# silos (redondos, vistos desde arriba)
ch('T1', '..dd .dgw dgww dgww gwww gwgw gwwd gwwd')
ch('T2', 'dd.. wgd. wwgd wwgd wwwg wgwg dwwg dwwg')
ch('T3', 'gwwd gwww dgww dgww .dgw ..dd .... ....')
ch('T4', 'dwwg wwwg wwgd wwgd wgd. dd.. .... ....')
# helipuerto
ch('PA', 'gggg gggg gggg gggg gggg gggg gggg gggg')
ch('PL', 'gwgg gwgg gwww gwgg gwgg gggg gggg gggg')
ch('PT', 'wwww gggg gggg gggg gggg gggg gggg gggg')
ch('FN', 'wdwd dddd .... .... .... .... .... ....')

TRAMOS = {}
t = base(16)
for (x, y) in [(3, 2), (8, 2), (3, 10), (30, 4), (35, 4), (30, 12)]: objeto(t, x, y)
TRAMOS['silos'] = t
t = base(16); edificio(t, 1, 2, 12, 5, [(3, 2), (8, 2)]); edificio(t, 26, 8, 12, 5, [(3, 2), (8, 2)])
TRAMOS['cuarteles'] = t
t = base(16); cruce(t, 6); objeto(t, 4, 11); objeto(t, 32, 11); objeto(t, 4, 1)
TRAMOS['muralla'] = t
t = base(16); explanada(t, 25, 2, 13, 11); explanada(t, 2, 3, 12, 10); objeto(t, 30, 5)
TRAMOS['helipuerto'] = t
TRAMOS['arena'] = arena()

RECORRIDO = ['silos', 'muralla', 'cuarteles', 'helipuerto', 'muralla', 'silos', 'cuarteles', 'muralla',
             'helipuerto', 'silos', 'muralla', 'cuarteles', 'helipuerto', 'muralla', 'silos', 'arena']

ENEMIGOS = []
def e(tr, fy, x, tipo): ENEMIGOS.append((tr, fy, x, tipo))
for tr in (2, 6, 11):
    e(tr, 3, 12, 'TORRETA'); e(tr, 3, 40, 'TORRETA'); e(tr, 9, 112, 'TORRETA'); e(tr, 9, 140, 'TORRETA'); e(tr, 13, 70, 'TANQUE')
for tr in (3, 8, 12):
    e(tr, 4, 112, 'TORRETA'); e(tr, 8, 136, 'TORRETA'); e(tr, 6, 20, 'TORRETA'); patrulla(e, tr, 10, 40); patrulla(e, tr, 12, 112)
for k, tr in enumerate((1, 4, 7, 10, 13)):
    convoy(e, tr, 6, k % 2 == 0)
for tr in (0, 5, 9, 14):
    e(tr, 3, 70, 'TANQUE'); e(tr, 9, 78, 'TANQUE'); e(tr, 7, 56, 'TORRETA'); e(tr, 7, 100, 'TORRETA')
TORRES = {'B5', 'B8', 'B2', 'B4', 'B6', 'PA', 'PL', 'PT', 'BV', 'T1', 'T2', 'T3', 'T4'}
