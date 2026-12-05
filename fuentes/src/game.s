; ===============================================================
; VÓRTICE CERO · CORAZÓN DE HIERRO
; Atari 8 bits (NTSC) · 2026 - Tony C. Ware
; Motor nuevo (sustituye al XEX 14): shooter vertical a 60 cuadros por segundo.
;
;  - Terreno en ANTIC 4 con scroll fino vertical. El mapa se guarda como filas únicas
;    de 40 caracteres y se descomprime fila a fila en un anillo de 32 filas ($A000).
;    La VBI solo toca VSCROL y los LMS: el scroll no cuesta casi nada.
;  - Enemigos de tierra "transparentes": cada hueco (8) tiene 9 caracteres propios que se
;    componen con máscara sobre el carácter del terreno que tapan. Alrededor del tanque se
;    sigue viendo la hierba o el asfalto, y al irse se devuelve el carácter original.
;  - Nave: P0+P1 en doble ancho con PRIOR OR (3 colores). Disparos: P2 y P3.
;    Balas enemigas: los 4 misiles (quinto jugador, color PF3). Nada se multiplexa: sin parpadeos.
; ===============================================================
        .include "hw.inc"
        .include "titulo.inc"
HSCROL   = $D404
GRAFP0   = $D00D
TRIG3    = $D013
SIZEM_   = $D00C
VVBLKD   = $0224
SDMCTL_  = $022F
CHBAS_   = $02F4
COLOR4_  = $02C8

.ifdef PRUEBA
JOY      = $0600            ; compilación de prueba: el arnés escribe aquí palanca y fuego
FIRE     = $0601
.else
JOY      = STICK0
FIRE     = TRIG0
.endif
RING     = $A000            ; 32 filas x 64 bytes
TRING    = $AB00            ; copia limpia del terreno: 32 filas x 40 (lo que hay debajo de los enemigos)
DLJ      = $A800            ; display list de juego
DLT      = $A900            ; display list del título
HUD      = $AA00            ; línea de marcador (40 bytes)
PMG      = $9000            ; sprites a una línea: misiles $9300, P0 $9400 ... P3 $9700
PMM      = PMG+$300
PM0      = PMG+$400
PM1      = PMG+$500
PM2      = PMG+$600
PM3      = PMG+$700
CHARS    = $8000            ; juego de caracteres de la fase
WALK     = $0620            ; por carácter de terreno: <>0 si los droides pueden pisarlo
T3       = $0680            ; por carácter de terreno: <>0 si tiene píxeles de valor 3 (ahí no cabe un LED)
TITCH    = $8400
TITSC    = $8800
ENDCH    = $9800            ; final: juego de caracteres del logo
ENDSC    = $9C00            ; final: pantalla

Y0       = 42               ; primera línea del campo de juego (índice PMG)
ALTO     = 177              ; líneas visibles del campo
POOL     = 56               ; primer carácter de los huecos de enemigo
NSLOT    = 8
X0       = 48               ; HPOS del píxel 0 del campo

; ---------------------------------------------------------------
        .segment "ZEROPAGE"
mbar:   .res 2              ; música: compás actual
mpp:    .res 2              ; música: patrón
ptr:     .res 2
src:     .res 2
dst:     .res 2
cpt:     .res 2             ; carácter del terreno
dpt:     .res 2             ; carácter compuesto
spt:     .res 2             ; bloque del sprite
tmp:     .res 6
tmp6:    .res 1
frame:   .res 1
vbl:     .res 1
camtop:  .res 2             ; línea del mundo que se ve arriba
toprow:  .res 1
vs:      .res 1
lmsdirty:.res 1
gstate:  .res 1             ; 0 título, 1 juego, 2 muerte, 3 fin de fase, 4 game over
gtm:     .res 1
stk:     .res 1
trig:    .res 1
trigp:   .res 1
shipx:   .res 1             ; HPOS (color clocks)
shipy:   .res 1             ; línea dentro del campo
shipst:  .res 1             ; 0 normal, 1 explotando, 2 invulnerable
shiptm:  .res 1
lives:   .res 1
score:   .res 3
hisc:    .res 3
hudd:    .res 1
cool:    .res 1
cheat:   .res 1
chk:     .res 1
chs:     .res 1
enep:    .res 2             ; siguiente enemigo de la lista
d1:      .res 1             ; temporales de la DLI
; balas enemigas (misiles 0-3): x en color clocks, y en líneas del campo (8.8 en x)
; disparos del jugador (P2, P3)
; sonido
sfx1:    .res 1
sfx2:    .res 1
sfx3:    .res 1
sf1:     .res 1
sf2:     .res 1
sf3:     .res 1
; colores de la fase (los copia la DLI)
pcol:    .res 5
oshipy:  .res 1
; objeto que se dibuja
cr:      .res 1
bkt:     .res 1
pmap:    .res 2
prlo:    .res 2
prhi:    .res 2
pgv:     .res 2
dst2:    .res 2
pnom:    .res 2
pcolsav: .res 1
sl0:     .res 1
lmin:    .res 1
lmax:    .res 1
gpt:     .res 2
mpt:     .res 2
tick:    .res 1
rdc:     .res 1
sacc:    .res 1
las:     .res 1
olh:     .res 1
fwst:    .res 2
fwx:     .res 2
fwy:     .res 2
fwoy:    .res 2
newrec:  .res 1
mrow0:   .res 1
ptr2:    .res 2
sprd:    .res 1
pw1:     .res 1
pw2:     .res 1
chtm:    .res 1
chf:     .res 1
redf:    .res 1
dlin:    .res 1
bandn:   .res 1
gph:     .res 1
txtc:    .res 1
cc:      .res 1
yoff:    .res 1
slot9:   .res 1
nr:      .res 1
nc:      .res 1

; ---------------------------------------------------------------
        .segment "BSS"
mplay:  .res 1              ; música
msong:  .res 1
mrow:   .res 1
mbarn:  .res 1
malt:   .res 1
mtick:  .res 1
mt:     .res 1
mln:    .res 1              ; melodía: nota y envolvente
mle:    .res 1
mbn:    .res 1              ; bajo: nota y envolvente
mbe:    .res 1
mdt:    .res 1              ; batería: tipo (0 = nada), posición y frecuencia
mde:    .res 1
mdf:    .res 1
BB7:     .res 72            ; jefe: bit 7 y núcleo de cada celda (copiados de BOSS_* o RODAS_*)
BCORE:   .res 72
cth:     .res 4             ; vida a la que se rompe cada núcleo
bfz:     .res 1             ; la fase acelera el fuego
fase:    .res 1             ; 1-5
ftm:     .res 1             ; vueltas que queda el nombre de la fase en el marcador
drow:    .res 1
gvb:     .res 1
rcode:   .res 1
rcnt:    .res 1
ry:      .res 1
bcol:    .res 1             ; SUPERTANQUE: columna (caracteres), fila del anillo, dirección
brow:    .res 1
bdir:    .res 1
bhp:     .res 1
bmov:    .res 1
bf1:     .res 1
bf2:     .res 1
bf3:     .res 1
bbur:    .res 1             ; jefe: balas que quedan de la ráfaga dirigida
bflash:  .res 1
bdt:     .res 1
bx0:     .res 1             ; x (color clocks) e y (líneas) de su esquina
by0:     .res 1
fbx:     .res 1             ; parámetros de fireb
fby:     .res 1
fvxh:    .res 1
fvxl:    .res 1
fvyh:    .res 1
fvyl:    .res 1
lastfr:  .res 1
lagc:    .res 2
bx:      .res 6             ; balas enemigas: x (centro), y, velocidades 8.8
bxf:     .res 6
by:      .res 6
bvx:     .res 6
bvxh:    .res 6
bon:     .res 6
boy:     .res 6
sx:      .res 3             ; disparos: 0 y 1 normales; en abanico 0 izquierda, 1 derecha, 2 centro
sy:      .res 3
son:     .res 3
soy:     .res 3
sdx:     .res 3             ; deriva x por cuadro (abanico)
B2:      .res 6             ; HPOS de P2/P3 por franja (las lee la DLI)
B3:      .res 6
U2:      .res 6
U3:      .res 6
byf:     .res 6
bvyl:    .res 6
bvyh:    .res 6
bpl_:    .res 6             ; jugador en el que se pintó cada bola (0 ninguno)
otyp:    .res NSLOT
ost:     .res NSLOT         ; 0 libre, 1 vivo, 2 explotando, 3 restos
ox:      .res NSLOT
oyl:     .res NSLOT
oyh:     .res NSLOT
ofr:     .res NSLOT
odr:     .res NSLOT         ; dibujo que hay puesto ($FF = ninguno)
odx:     .res NSLOT         ; x dibujada
ody:     .res NSLOT         ; y dibujada (byte bajo)
orow:    .res NSLOT         ; fila del anillo de los caracteres puestos
ocol:    .res NSLOT
opl:     .res NSLOT         ; 1 = caracteres puestos en el anillo
otm:     .res NSLOT
ohp:     .res NSLOT
ofire:   .res NSLOT
odir:    .res NSLOT
osav:    .res NSLOT*9

; ---------------------------------------------------------------
        .segment "CODE"
start:  sei
        cld
        lda #0
        sta NMIEN
        sta DMACTL
        sta SDMCTL_
        lda PORTB
        ora #$02
        sta PORTB
        lda TRIG3           ; cartucho: que la VBI del SO no cuelgue la máquina
        sta $03FA
        ldx #$7F
        lda #0
@z:     sta $80,x
        dex
        bpl @z
        cli
        jsr clrpmg
        lda #>PMG
        sta PMBASE
        lda #3
        sta GRACTL
        lda #$31            ; jugadores encima, P0|P1 y P2|P3 en OR, misiles con PF3
        sta GPRIOR
        lda #1
        sta SIZEP0
        sta SIZEP1
        lda #0
        sta SIZEP2
        sta SIZEP3
        sta SIZEM_
        ldy #<vbii
        ldx #>vbii
        lda #6              ; VBI inmediata propia: anula el modo «attract» del SO antes que nada
        jsr SETVBV
        ldy #<vbi
        ldx #>vbi
        lda #7
        jsr SETVBV
        lda #<dli
        sta VDSLST
        lda #>dli
        sta VDSLST+1
        jsr builddl
        jsr mkfont
        lda #0
        sta hisc
        sta hisc+1
        sta hisc+2
.ifdef PRUEBA
        lda #15
        sta JOY
        lda #1
        sta FIRE
        lda #0
        sta $0602
        sta $0603
        sta $0604
.endif
        jmp titulo

; ---------------------------------------------------------------
; VBI inmediata: el SO nunca llega a oscurecer ni a rotar los colores (modo «attract»)
vbii:   lda #0
        sta ATRACT
        sta COLRSH
        lda #$FE
        sta DRKMSK
        jmp $E45F           ; SYSVBV: sigue la VBI del sistema

; VBI diferida: scroll, sonido, reloj
vbi:    lda vs
        sta VSCROL
        lda lmsdirty
        beq @nl
        jsr setlms
        lda #0
        sta lmsdirty
@nl:    lda pcol
        ldx gstate
        cpx #5
        bcc @bk
        ldx fase
        cpx #5
        bcs @bk
        lda JCOL-1,x        ; el casco del supertanque es el color de fondo: camuflaje de cada frente
@bk:    sta bkt
        lda #0
        sta ATRACT
        sta dlin
        lda frame           ; LEDs: parpadeo rojo
        and #$10
        beq @l0
        lda #$48
        bne @l1
@l0:    lda #$44
@l1:    ldx bflash
        beq @l2
        dec bflash
        lda #$0E
@l2:    sta pcol+4
        inc frame
        lda #1
        sta vbl
        jsr mus
        jsr sound
        jmp XITVBV

; LMS de las 23 filas: fila k -> anillo (toprow+k)&31
setlms: ldx #0
        ldy toprow
@l:     tya
        and #31
        tay
        lda LMSLO,y
        sta DLJ+9,x
        lda LMSHI,y
        sta DLJ+10,x
        iny
        inx
        inx
        inx
        cpx #23*3
        bne @l
        rts

; DLI del juego: 0 = fin del marcador (fuente, colores, franja 0), 1-5 = franjas, 6 = borde negro
dli:    pha
        txa
        pha
        ldx dlin
        inc dlin
        cpx #0
        beq @top
        cpx #6
        bcs @bot
        lda B2,x
        sta WSYNC
        sta HPOSP2
        lda B3,x
        sta HPOSP3
        cpx #2              ; debajo de la franja del jefe, el fondo de la fase
        bne @nb2
        lda pcol
        sta COLBK
@nb2:   pla
        tax
        pla
        rti
@bot:   sta WSYNC
        lda #0
        sta COLBK
        pla
        tax
        pla
        rti
@top:   sta WSYNC
        lda #>CHARS
        sta CHBASE
        lda bkt
        sta COLBK
        lda pcol+1
        sta COLPF0
        lda pcol+2
        sta COLPF1
        lda pcol+3
        sta COLPF2
        lda pcol+4
        sta COLPF3
        lda B2
        sta HPOSP2
        lda B3
        sta HPOSP3
        pla
        tax
        pla
        rti

waitvb: lda #0
        sta vbl
@w:     lda vbl
        beq @w
        rts

; ---------------------------------------------------------------
; display lists
builddl:
        ldx #0
@a:     lda DLJ_TPL,x
        sta DLJ,x
        inx
        cpx #DLJ_TPL_END-DLJ_TPL
        bne @a
        ldx #0
@b:     lda DLT_TPL,x
        sta DLT,x
        inx
        cpx #DLT_TPL_END-DLT_TPL
        bne @b
        rts
DLJ_TPL:
        .byte $70,$70,$70,$C2,<HUD,>HUD,$00
        .byte $00               ; (relleno: las filas empiezan en DLJ+7)
        .repeat 22,i
        .if (i .mod 4) = 3
        .byte $E4,0,0           ; DLI: posiciones de P2/P3 de la franja siguiente
        .else
        .byte $64,0,0
        .endif
        .endrep
        .byte $C4,0,0           ; última fila: DLI que devuelve el borde a negro
        .byte $41,<DLJ,>DLJ
DLJ_TPL_END:
DLT_TPL:
        .byte $70,$70,$70,$F0           ; DLI en la última línea en blanco: arranca el degradado
        .byte $44,<TITSC,>TITSC
        .repeat TIT_VR-1
        .byte $04
        .endrep
        .byte $30                       ; 4 líneas entre «VÓRTICE» y «CERO»
        .repeat TIT_CR
        .byte $04
        .endrep
        .byte $70,$F0                   ; DLI: fin del degradado, colores y fuente del texto
        .byte $46,<TIT_TXT,>TIT_TXT     ; CORAZÓN DE HIERRO
        .byte $70,$70,$06               ; PULSA FIRE
        .byte $70,$70,$06               ; RECORD
        .byte $70,$06                   ; 2026 TONY C. WARE
        .byte $41,<DLT,>DLT
DLT_TPL_END:

LMSLO:  .repeat 32,i
        .byte <(RING+i*64)
        .endrep
LMSHI:  .repeat 32,i
        .byte >(RING+i*64)
        .endrep
TRLO:   .repeat 32,i
        .byte <(TRING+i*40)
        .endrep
TRHI:   .repeat 32,i
        .byte >(TRING+i*40)
        .endrep
CC24:   .byte 0,24,48

; ---------------------------------------------------------------
; TÍTULO ARCADE: logo con degradado que corre, estrellas y la nave cruzando
LOGOL    = TIT_VR*8+4+TIT_CR*8      ; líneas del logo (con el hueco)
FONT     = $8C00                    ; fuente del SO en RAM con la Ó en lugar de @
titulo: lda #$40
        sta NMIEN
        lda #0
        sta SDMCTL_
        sta gstate
        jsr waitvb
        jsr silencio
        jsr clrpmg
        jsr pmoff
        ; récord en la pantalla
        ldx #0
        lda hisc
        jsr bcdt
        lda hisc+1
        jsr bcdt
        lda hisc+2
        jsr bcdt
        lda #<dlit
        sta VDSLST
        lda #>dlit
        sta VDSLST+1
        lda #<DLT
        sta SDLSTL
        lda #>DLT
        sta SDLSTL+1
        lda #>TITCH
        sta CHBAS_
        lda #$32            ; sombra del logo
        sta COLOR0
        lda #$0E            ; brillo
        sta COLOR2
        lda #$00
        sta COLOR4_
        lda #$0E            ; nave blanca y cian, estrellas
        sta PCOLR0
        lda #$98
        sta PCOLR1
        lda #$0A
        sta PCOLR2
        lda #$86
        sta PCOLR3
        lda #$21
        sta GPRIOR
        ldx #3
@st:    lda RANDOM
        sta by,x
        jsr newstar
        dex
        bpl @st
        lda #0
        sta sy              ; nave: 0 = esperando
        lda #60
        sta shiptm
        lda #3
        sta GRACTL
        lda #$C0
        sta NMIEN
        lda #$3E
        sta SDMCTL_
        lda #0
        sta cheat
        sta chk
        sta chs
        sta chtm
        sta trigp           ; hay que soltar FIRE antes de empezar
        lda #1
        sta chf
        ldx #19             ; «PULSA FIRE»
@pf:    lda MSGPF,x
        sta TIT_FIRE,x
        dex
        bpl @pf
@lp:    jsr waitvb
        jsr titanim
        lda frame           ; «PULSA FIRE» parpadea
        and #$10
        beq @c1
        lda #$9C
        bne @c2
@c1:    lda #$00
@c2:    sta txtc
.ifdef PRUEBA
        lda $0604           ; prueba: directo a la pantalla final
        beq @nfin
        lda #0
        sta $0604
        jmp final
@nfin:
.endif
        jsr chtchk          ; truco: abajo, abajo y FIRE
        bcc @t
        ldx #19             ; «MODO INVENCIBLE» y espera otro FIRE
@mi:    lda MSGINV,x
        sta TIT_FIRE,x
        dex
        bpl @mi
        lda #0
        sta trigp
        jmp @lp
@t:     lda FIRE
        bne @rel
        lda trigp
        beq @lp             ; hay que soltar antes de volver a pulsar
        jmp @go
@rel:   lda #1
        sta trigp
        jmp @lp
@go:    lda #$40
        sta NMIEN
        lda #0
        sta SDMCTL_
        jsr waitvb
        jsr clrpmg
        jsr pmoff
        jmp partida

; A = 2 cifras BCD -> récord del título (ANTIC 6, color PF3)
bcdt:   pha
        lsr a
        lsr a
        lsr a
        lsr a
        ora #$D0
        sta TIT_REC,x
        inx
        pla
        and #15
        ora #$D0
        sta TIT_REC,x
        inx
        rts

; estrella X: arriba, con x y velocidad al azar
newstar:
        lda RANDOM
        and #$7F
        clc
        adc #56
        sta bx,x
        lda RANDOM
        and #3
        clc
        adc #1
        sta bvx,x
        lda #8
        sta by,x
        rts

; animación del título (al empezar el cuadro): estrellas (misiles) y la nave subiendo
titanim:
        inc gph
        ldx #3
@bc:    ldy boy,x
        lda #0
        sta PMM,y
        sta PMM+1,y
        sta PMM+2,y
        dex
        bpl @bc
        ldx #3
@sm:    lda by,x
        clc
        adc bvx,x
        sta by,x
        cmp #224
        bcc @sd
        jsr newstar
@sd:    ldy by,x
        tya
        sta boy,x
        lda PMM,y
        ora MBIT,x
        sta PMM,y
        lda PMM+1,y
        ora MBIT,x
        sta PMM+1,y
        lda bvx,x
        cmp #3
        bcc @sh
        lda PMM+2,y         ; las rápidas dejan estela
        ora MBIT,x
        sta PMM+2,y
@sh:    lda bx,x
        sta HPOSM0,x
        dex
        bpl @sm
        ; nave
        lda sy
        bne @fly
        dec shiptm
        bne @r
        lda RANDOM
        and #$7F
        clc
        adc #60
        sta shipx
        lda #230
        sta sy
@r:     rts
@fly:   ldy sy
        lda #0
        ldx #NAVE_ALTO+3
@cl:    sta PM0,y
        sta PM1,y
        iny
        dex
        bne @cl
        lda sy
        sec
        sbc #3
        sta sy
        cmp #10
        bcs @dr
        ldy sy
        lda #0
        ldx #NAVE_ALTO+3
@c2:    sta PM0,y
        sta PM1,y
        iny
        dex
        bne @c2
        lda #0
        sta sy
        lda RANDOM
        and #$7F
        adc #90
        sta shiptm
        rts
@dr:    ldy sy
        ldx #0
@d:     lda NAVE_P0,x
        sta PM0,y
        lda NAVE_P1,x
        sta PM1,y
        iny
        inx
        cpx #NAVE_ALTO
        bne @d
        lda frame           ; llama del motor
        and #2
        beq @nf
        lda #$18
        sta PM1,y
        sta PM1+1,y
@nf:    lda shipx
        sta HPOSP0
        sta HPOSP1
        rts

; DLI del título. 1) antes del logo: un color por línea que corre hacia arriba.
; 2) después: fuente y colores del texto.
dlit:   pha
        lda VCOUNT
        cmp #40
        bcs @txt
        txa
        pha
        tya
        pha
        lda gph
        and #31
        tax
        ldy #LOGOL
@l:     lda GRAD,x
        sta WSYNC
        sta COLPF1
        inx
        txa
        and #31
        tax
        dey
        bne @l
        pla
        tay
        pla
        tax
        pla
        rti
@txt:   lda #>FONT
        sta WSYNC
        sta CHBASE
        lda #$2A            ; CORAZÓN DE HIERRO: naranja
        sta COLPF0
        lda #$0C            ; créditos: blanco
        sta COLPF1
        lda txtc            ; PULSA FIRE: parpadea
        sta COLPF2
        lda #$EC            ; récord: amarillo
        sta COLPF3
        pla
        rti
GRAD:   .byte $1E,$1E,$1C,$2C,$2A,$3A,$38,$46,$44,$54,$62,$72,$84,$86,$96,$98
        .byte $9A,$AA,$AC,$BC,$BE,$CE,$DE,$DC,$EC,$EE,$FE,$FE,$1E,$1E,$1E,$1E

; ===============================================================
; FINAL ARCADE: «MISIÓN CUMPLIDA», fuegos artificiales, bonus por vidas, récord
DLE      = $A980
final:  lda #$40
        sta NMIEN
        lda #0
        sta SDMCTL_
        jsr waitvb
        jsr silencio
        jsr clrpmg
        jsr pmoff
        ldx #0              ; display list del final
@dl:    lda DLE_TPL,x
        sta DLE,x
        inx
        cpx #DLE_TPL_END-DLE_TPL
        bne @dl
        jsr endpts
        jsr endvid
        lda #<dlit
        sta VDSLST
        lda #>dlit
        sta VDSLST+1
        lda #<DLE
        sta SDLSTL
        lda #>DLE
        sta SDLSTL+1
        lda #>ENDCH
        sta CHBAS_
        lda #$32
        sta COLOR0
        lda #$0E
        sta COLOR2
        lda #$00
        sta COLOR4_
        lda #$0E
        sta PCOLR0
        lda #$98
        sta PCOLR1
        lda #$21
        sta GPRIOR
        lda #1
        sta SIZEP2
        sta SIZEP3
        ldx #3
@st:    lda RANDOM
        sta by,x
        jsr newstar
        dex
        bpl @st
        lda #0
        sta sy
        sta fwst
        sta fwst+1
        sta gtm
        sta newrec
        sta trigp
        lda #30
        sta shiptm
        lda #3
        sta GRACTL
        lda #$C0
        sta NMIEN
        lda #$3E
        sta SDMCTL_
        lda #60
        sta sfx3
@lp:    jsr waitvb
        jsr titanim
        jsr fworks
        lda frame
        and #$10
        beq @c1
        lda #$9C
        bne @c2
@c1:    lda #$46
@c2:    sta txtc
        lda gtm
        cmp #90             ; 1,5 s y empieza el recuento
        bcs @t
        inc gtm
        jmp @lp
@t:     cmp #90
        bne @w              ; recuento hecho: esperar
        lda lives
        beq @rec
        lda frame
        and #15
        bne @lp
        dec lives           ; +5000 por vida
        sed
        lda score+1
        clc
        adc #$50
        sta score+1
        lda score
        adc #0
        sta score
        cld
        jsr endpts
        jsr endvid
        lda #20
        sta sfx1
        jmp @lp
@rec:   ; récord
        lda score
        cmp hisc
        bcc @w0
        bne @new
        lda score+1
        cmp hisc+1
        bcc @w0
        bne @new
        lda score+2
        cmp hisc+2
        bcc @w0
        beq @w0             ; igualarlo no es récord
@new:   lda score
        sta hisc
        lda score+1
        sta hisc+1
        lda score+2
        sta hisc+2
        ldx #19
@nr:    lda MSGNR,x
        sta END_REC,x
        dex
        bpl @nr
        lda #80
        sta sfx3
@w0:    inc gtm
        jmp @lp
@w:     ; tras el recuento: FIRE (soltar y pulsar) o unos 11 s y vuelta al título
        lda frame
        and #3
        bne @wt
        inc gtm
        bne @wt
        jmp titulo
@wt:    lda FIRE
        bne @rl
        lda trigp
        beq @wl
        jmp titulo
@rl:    lda #1
        sta trigp
@wl:    jmp @lp

DLE_TPL:
        .byte $70,$70,$70,$F0
        .byte $44,<ENDSC,>ENDSC
        .repeat END_VR-1
        .byte $04
        .endrep
        .byte $30
        .repeat END_CR
        .byte $04
        .endrep
        .byte $70,$F0
        .byte $46,<END_TXT,>END_TXT     ; AMENAZA ELIMINADA
        .byte $70,$06                   ; PUNTOS
        .byte $10,$06                   ; BONUS VIDAS
        .byte $70,$06                   ; NUEVO RÉCORD
        .byte $70,$06                   ; GRACIAS POR JUGAR
        .byte $70,$06                   ; 2026 TONY C. WARE
        .byte $41,<DLE,>DLE
DLE_TPL_END:
MSGNR:  .byte 0,0,0,0
        .byte $AE,$B5,$A5,$B6,$AF,0,$B2,$A5,$A3,$AF,$B2,$A4   ; NUEVO RECORD
        .byte 0,0,0,0

; puntos del final (ANTIC 6, blanco)
endpts: ldx #0
        lda score
        jsr @b
        lda score+1
        jsr @b
        lda score+2
@b:     pha
        lsr a
        lsr a
        lsr a
        lsr a
        ora #$50
        sta END_PTS,x
        inx
        pla
        and #15
        ora #$50
        sta END_PTS,x
        inx
        rts
endvid: lda lives
        ora #$50
        sta END_VID
        rts

; fuegos artificiales con P2 y P3 (doble ancho): anillos que crecen y se deshacen
fworks: ldx #1
@l:     ldy fwoy,x          ; borrar
        lda #0
        jsr fwclr
        lda fwst,x
        bne @act
        lda RANDOM
        and #63
        bne @n
        lda RANDOM          ; nuevo cohete
        and #$7F
        clc
        adc #56
        sta fwx,x
        lda RANDOM
        and #$7F
        clc
        adc #30
        sta fwy,x
        lda #1
        sta fwst,x
        lda RANDOM
        and #$F0
        ora #$0C
        cpx #0
        bne @c3
        sta PCOLR2
        jmp @c4
@c3:    sta PCOLR3
@c4:    lda #12
        sta sfx2
        jmp @n
@act:   inc fwst,x
        lda fwst,x
        cmp #25
        bcc @dr
        lda #0
        sta fwst,x
        jmp @n
@dr:    lsr a
        lsr a
        sta tmp             ; etapa 0-5
        asl a
        adc tmp
        asl a
        asl a               ; *12
        sta tmp
        ldy fwy,x
        tya
        sta fwoy,x
        stx tmp+1
        ldx tmp
        lda #12
        sta tmp+2
@p:     lda FWPAT,x
        pha
        lda tmp+1
        bne @p3
        pla
        sta PM2,y
        jmp @pn
@p3:    pla
        sta PM3,y
@pn:    iny
        inx
        dec tmp+2
        bne @p
        ldx tmp+1
        lda fwx,x
        sta HPOSP2,x
@n:     dex
        bmi *+5
        jmp @l
        rts
fwclr:  lda #12
        sta tmp+2
        lda #0
@c:     cpx #0
        bne @3
        sta PM2,y
        jmp @x
@3:     sta PM3,y
@x:     iny
        dec tmp+2
        bne @c
        rts
FWPAT:  .byte $00,$00,$00,$00,$18,$18,$18,$18,$00,$00,$00,$00
        .byte $00,$00,$00,$18,$3C,$24,$24,$3C,$18,$00,$00,$00
        .byte $00,$00,$3C,$3C,$66,$42,$42,$66,$3C,$3C,$00,$00
        .byte $00,$3C,$66,$42,$42,$42,$42,$42,$42,$66,$3C,$00
        .byte $28,$44,$82,$01,$80,$01,$80,$01,$80,$41,$22,$14
        .byte $41,$80,$01,$80,$00,$00,$00,$00,$01,$80,$01,$82

; fuente del SO a RAM, con la Ó en el sitio de @
mkfont: ldx #0
@c:     lda $E000,x
        sta FONT,x
        lda $E100,x
        sta FONT+$100,x
        inx
        bne @c
        ldx #7
@o:     lda OACUTE,x
        sta FONT+32*8,x
        dex
        bpl @o
        rts
; textos de la línea de FIRE del título (ANTIC 6, color PF2)
MSGPF:  .repeat 5
        .byte 0
        .endrep
        .byte $B0,$B5,$AC,$B3,$A1,0,$A6,$A9,$B2,$A5  ; PULSA FIRE
        .repeat 5
        .byte 0
        .endrep
MSGINV: .byte 0,0
        .byte $AD,$AF,$A4,$AF,0,$A9,$AE,$B6,$A5,$AE,$A3,$A9,$A2,$AC,$A5  ; MODO INVENCIBLE
        .byte 0,0,0
OACUTE: .byte $0C,$18,$3C,$66,$66,$66,$3C,$00

; ---------------------------------------------------------------
; PARTIDA
partida:
        lda #0
        sta score
        sta score+1
        sta score+2
        lda #3
        sta lives
        lda #0
        sta trigp
        lda #1
        sta fase
.ifdef PRUEBA
        lda $0602           ; compilación de prueba: fase inicial
        beq @f1
        sta fase
@f1:
.endif
        jsr fase_ini
mainlp: jsr waitvb
.ifdef PRUEBA
        lda frame           ; medida: cuadros perdidos (la vuelta anterior no cupo en un cuadro)
        sec
        sbc lastfr
        cmp #2
        bcc @okf
        inc lagc
        bne @okf
        inc lagc+1
@okf:   lda frame
        sta lastfr
.endif
        jsr drawpm          ; 1) sprites con las posiciones del cuadro anterior
        lda gstate
        cmp #1
        beq @play
        cmp #2
        beq @dead
        cmp #3
        beq @fin
        cmp #5
        beq @boss
        cmp #6
        beq @bdie
        jmp gover
@boss:  inc tick
        jsr input
        jsr shipupd
        jsr bullets
        jsr shots
        jsr hit_ship
        jsr bossupd
        jmp @hud
@bdie:  inc tick
        jsr input
        jsr shipupd
        jsr shots
        jsr bossdie
        jmp @hud
@play:  lda ftm
        beq @pf
        dec ftm
        bne @pf
        lda #1
        sta hudd
@pf:    inc tick
        lda #0
        sta rdc             ; composiciones de enemigos en esta vuelta
        jsr input
        jsr shipupd
.ifdef PRUEBA
        lda $0603           ; prueba: avance rápido hasta el jefe
        beq @nf
        ldx #6
@ff:    txa
        pha
        jsr scroll
        pla
        tax
        dex
        bne @ff
@nf:
.endif
        jsr scroll
        jsr objects
        jsr bullets
        jsr shots
        jsr hit_ship
        jmp @hud
@dead:  jmp @hud
@fin:   jsr finfase
@hud:   lda hudd
        bne *+5
        jmp mainlp
        jsr drawhud
        jmp mainlp

; ---------------------------------------------------------------
fase_ini:
        lda #0
        sta SDMCTL_
        jsr waitvb
        jsr clrpmg
        jsr silencio
        lda #3
        sta GRACTL
        ; punteros de la fase (FASE_TAB: COL, GV, CH, RLO, RHI, MAPA, ENE, NOM)
        lda fase
        sec
        sbc #1
        asl a
        asl a
        asl a
        asl a
        tax
        lda FASE_TAB,x
        sta ptr
        lda FASE_TAB+1,x
        sta ptr+1
        ldy #4
@c:     lda (ptr),y
        sta pcol,y
        dey
        bpl @c
        lda pcol
        sta pcolsav
        lda FASE_TAB+2,x
        sta pgv
        lda FASE_TAB+3,x
        sta pgv+1
        lda FASE_TAB+4,x
        sta src
        lda FASE_TAB+5,x
        sta src+1
        lda FASE_TAB+6,x
        sta prlo
        lda FASE_TAB+7,x
        sta prlo+1
        lda FASE_TAB+8,x
        sta prhi
        lda FASE_TAB+9,x
        sta prhi+1
        lda FASE_TAB+10,x
        sta pmap
        lda FASE_TAB+11,x
        sta pmap+1
        lda FASE_TAB+12,x
        sta enep
        lda FASE_TAB+13,x
        sta enep+1
        lda FASE_TAB+14,x
        sta pnom
        lda FASE_TAB+15,x
        sta pnom+1
        ; caracteres del terreno de la fase
        ldy fase
        lda FASE_NCH-1,y
        asl a
        asl a
        asl a
        sta tmp             ; (NCH <= 32 -> NCH*8 <= 256... ver copia en dos tramos)
        ldy #0
@ch:    lda (src),y
        sta CHARS,y
        iny
        bne @ch
        inc src+1
@ch2:   lda (src),y
        sta CHARS+256,y
        iny
        cpy #POOL*8-256
        bne @ch2
        lda #<CHARS         ; ¿qué caracteres del terreno tienen píxeles de valor 3?
        sta ptr
        lda #>CHARS
        sta ptr+1
        ldx #0
@t3c:   ldy #7
        lda #0
        sta tmp
@t3b:   lda (ptr),y
        lsr a
        and (ptr),y
        and #$55
        ora tmp
        sta tmp
        dey
        bpl @t3b
        sta T3,x
        lda ptr
        clc
        adc #8
        sta ptr
        bcc @t3n
        inc ptr+1
@t3n:   inx
        cpx #POOL
        bne @t3c
        lda fase            ; suelo de los droides: máscara de bits de la fase -> WALK
        asl a
        tay
        lda FASE_WK-2,y
        sta ptr
        lda FASE_WK-1,y
        sta ptr+1
        ldx #0
@wk:    txa
        lsr a
        lsr a
        lsr a
        tay
        lda (ptr),y
        sta tmp
        txa
        and #7
        tay
        lda tmp
@wk1:   dey
        bmi @wk2
        lsr a
        jmp @wk1
@wk2:   and #1
        sta WALK,x
        inx
        cpx #POOL
        bne @wk
        lda #150
        sta ftm
        lda #$00            ; marcador: fondo negro, letras blancas, fuente del SO
        sta COLOR2
        sta COLOR4_
        lda #$0E
        sta COLOR1
        lda #$E0
        sta CHBAS_
        lda #$0E            ; P0 blanco, P1 cian, disparos amarillos
        sta PCOLR0
        lda #$98
        sta PCOLR1
        lda #$5C            ; balas enemigas: rosa
        sta PCOLR2
        sta PCOLR3
        lda #$00            ; disparos (misiles 0 y 1): rayos finos
        sta SIZEM_
        lda #0
        sta SIZEP2
        sta SIZEP3
        ldx #5
@bp:    sta bpl_,x
        dex
        bpl @bp
        ; huecos libres
        ldx #NSLOT-1
@o:     lda #0
        sta ost,x
        sta opl,x
        dex
        bpl @o
        ldx #5
@b:     lda #0
        sta bon,x
        dex
        bpl @b
        lda #0
        sta son
        sta son+1
        ; cámara al principio de la fase (abajo del mapa)
        lda #<(2048-ALTO)
        sta camtop
        lda #>(2048-ALTO)
        sta camtop+1
        jsr camrow
        ; rellenar las 24 filas visibles
        lda camtop+1
        sta tmp+1
        lda camtop
        lsr tmp+1
        ror a
        lsr tmp+1
        ror a
        lsr tmp+1
        ror a
        sta tmp+2           ; fila del mapa de arriba
        ldx #0
@f:     txa
        pha
        clc
        adc tmp+2
        jsr decode
        pla
        tax
        inx
        cpx #24
        bne @f
        ; lista de enemigos: saltar los que ya quedaron por debajo
        lda tmp+2
        sta tmp+3
@s:     ldy #0
        lda (enep),y
        cmp #$FF
        beq @sd
        cmp tmp+3
        bcc @sd
        jsr spawn_one
        jmp @s
@sd:    lda RANDOM          ; dos tabletas por fase, en filas al azar
        and #63
        eor #$FF
        clc
        adc #210
        sta pw1
        lda RANDOM
        and #63
        eor #$FF
        clc
        adc #110
        sta pw2
        lda #0
        sta sprd
        lda #1
        sta lmsdirty
        lda #X0+72          ; nave en el centro, abajo
        sta shipx
        lda #150
        sta shipy
        lda #2
        sta shipst
        lda #180
        sta shiptm
        lda fase            ; música de la fase
        sec
        sbc #1
        jsr musstart
        lda #1
        sta gstate
        sta hudd
        lda #<dli
        sta VDSLST
        lda #>dli
        sta VDSLST+1
        lda #$21            ; jugadores encima, P0|P1 en OR
        sta GPRIOR
        lda #$C0
        sta NMIEN
        lda #<DLJ
        sta SDLSTL
        lda #>DLJ
        sta SDLSTL+1
        lda #$3E
        sta SDMCTL_
        rts

; vs y toprow a partir de camtop
camrow: lda camtop
        and #7
        sta vs
        lda camtop+1
        sta tmp
        lda camtop
        lsr tmp
        ror a
        lsr tmp
        ror a
        lsr tmp
        ror a
        sta mrow0           ; fila del mapa que se ve arriba
        and #31
        sta toprow
        rts

; A = fila del mapa (0-255) -> su fila del anillo y de la copia limpia.
; Filas comprimidas: (código, repeticiones). El código 0 es el suelo: la variante sale de (columna + 3*fila).
decode: sta drow
        and #31
        tay
        lda LMSLO,y
        sta dst
        lda LMSHI,y
        sta dst+1
        lda TRLO,y
        sta dst2
        lda TRHI,y
        sta dst2+1
        ldy drow
        lda (pmap),y
        tay
        lda (prlo),y
        sta src
        lda (prhi),y
        sta src+1
        lda drow
        asl a
        adc drow
        sta gvb
        ldx #0
        lda #0
        sta ry
@run:   ldy ry
        lda (src),y
        sta rcode
        iny
        lda (src),y
        sta rcnt
        iny
        sty ry
@put:   lda rcode
        bne @pc
        txa
        clc
        adc gvb
        and #7
        tay
        lda (pgv),y
@pc:    pha
        txa
        tay
        pla
        sta (dst),y
        sta (dst2),y
        inx
        dec rcnt
        bne @put
        cpx #40
        bcc @run
        rts

; ---------------------------------------------------------------
; SCROLL: una línea cada 2 cuadros. Al pasar a una fila nueva, se descomprime y
; aparecen los enemigos de esa fila.
scroll: lda sacc
        clc
        adc #171
        sta sacc
        bcc @no
        lda camtop
        ora camtop+1
        bne @mv
        lda gstate
        cmp #1
        bne @no
        jmp bossini         ; final del recorrido: entra el SUPERTANQUE
@no:    rts
@mv:    lda camtop
        sec
        sbc #1
        sta camtop
        lda camtop+1
        sbc #0
        sta camtop+1
        jsr camrow
        lda #1
        sta lmsdirty
        lda vs
        cmp #7
        bne @x
        ; fila nueva arriba
        lda camtop+1
        sta tmp
        lda camtop
        lsr tmp
        ror a
        lsr tmp
        ror a
        lsr tmp
        ror a
        sta tmp+3
        jsr decode
        lda tmp+3
        cmp pw1
        beq @pw
        cmp pw2
        bne @sp
@pw:    jsr spawn_pw
@sp:    ldy #0
        lda (enep),y
        cmp #$FF
        beq @x
        cmp tmp+3
        bcc @x
        jsr spawn_one
        jmp @sp
@x:     rts

; tableta de power-up en la fila tmp+3, x al azar
spawn_pw:
        ldx #NSLOT-1
@f:     lda ost,x
        beq @ok
        dex
        bpl @f
        rts
@ok:    lda tmp+3
        sta tmp
        lda #0
        sta tmp+1
        asl tmp
        rol tmp+1
        asl tmp
        rol tmp+1
        asl tmp
        rol tmp+1
        lda tmp
        sta oyl,x
        lda tmp+1
        sta oyh,x
        lda RANDOM
        and #$7C
        clc
        adc #12
        sta ox,x
        lda #5
        sta otyp,x
        lda #SP_TABLETA
        sta ofr,x
        lda #1
        sta ost,x
        lda #$FF
        sta odr,x
        lda #0
        sta opl,x
        sta ohp,x
        rts

; crea el enemigo de (enep) y avanza el puntero
spawn_one:
        ldx #NSLOT-1
@f:     lda ost,x
        beq @ok
        dex
        bpl @f
        jmp @adv            ; sin hueco: se pierde (no debería pasar)
@ok:    ldy #0
        lda (enep),y        ; fila
        sta tmp
        lda #0
        sta tmp+1
        asl tmp
        rol tmp+1
        asl tmp
        rol tmp+1
        asl tmp
        rol tmp+1
        iny
        lda (enep),y
        sta ox,x
        iny
        lda (enep),y
        sta otyp,x
        tay
        lda tmp
        clc
        adc TYP_DY,y
        sta oyl,x
        lda tmp+1
        adc #0
        sta oyh,x
        lda #0              ; dirección: derecha si nace en la mitad izquierda
        sta odir,x
        lda ox,x
        cmp #80
        bcc @dd
        inc odir,x
@dd:    cpy #5              ; tableta y jets: un solo sentido (si no, el dibujo sería otro)
        bcc @dd2
        lda #0
        sta odir,x
@dd2:   lda TYP_FR,y
        clc
        adc odir,x
        adc odir,x
        sta ofr,x
        lda TYP_HP,y
        sta ohp,x
        lda #1
        sta ost,x
        lda #$FF
        sta odr,x
        lda #0
        sta opl,x
        sta otm,x
        lda RANDOM
        and #63
        adc #40
        sta ofire,x
@adv:   lda enep
        clc
        adc #3
        sta enep
        bcc @r
        inc enep+1
@r:     rts

TYP_HP: .byte 0,4,6,3,4,0,2,2,2,3
TYP_FR: .byte 0,SP_TORR4,SP_TANQ0,SP_ANDA0,SP_TANHR0,SP_TABLETA,SP_JET0,SP_JET0,SP_JET0,SP_JET0
TYP_DY: .byte 0,0,0,0,4,0,0,0,0,0     ; centrado en la calle de 2 filas
TYP_PT: .byte 0,$01,$02,$01,$02,$05,$01,$01,$01,$02  ; centenas de puntos
TYP_PT2:.byte 0,$00,$00,$50,$00,$00,$50,$50,$50,$00  ; decenas

; ---------------------------------------------------------------
; TRUCO (solo en el título): arriba, arriba, abajo, abajo = invencible. Cada pulsación buena pita y
; deja un * en el título; hay 6 s entre pulsaciones. C = 1 si se acaba de activar
chtchk: lda JOY
        and #3              ; arriba / abajo (0 = pulsado)
        cmp #3
        beq @nd
        ldy chs
        bne @f              ; sigue pulsada: ya contó
        ldy #1
        sty chs
        ldx chk
        cmp CSEQ,x
        beq @ok
        ldx #0              ; fallo: se empieza de nuevo (un «arriba» ya vale como primero)
        cmp CSEQ
        bne @z
        inx
@z:     stx chk
        jmp @mk
@ok:    inx
        stx chk
@mk:    lda #6
        sta sfx3
        lda #180            ; 6 s (cuenta de 2 en 2 cuadros)
        sta chtm
        jsr chmarks
        lda chk
        cmp #4
        bcc @f
        lda #1
        sta cheat
        lda #0
        sta chk
        lda #40
        sta sfx3
        lda #1
        sta hudd
        sec
        rts
@nd:    lda #0
        sta chs
@f:     lda chtm
        beq @to
        lda frame
        and #1
        bne @r
        dec chtm
@r:     clc
        rts
@to:    lda chk             ; se acabó el plazo: fuera las marcas
        beq @r
        lda #0
        sta chk
        jsr chmarks
        clc
        rts
CSEQ:   .byte 2,2,1,1       ; arriba, arriba, abajo, abajo (bits 0-1 de la palanca)

; marcas del truco: tantos * como pulsaciones buenas al principio de «PULSA FIRE»
chmarks:
        ldx #3
@l:     lda MSGPF,x
        cpx chk
        bcs @s
        lda #$CA
@s:     sta TIT_FIRE,x
        dex
        bpl @l
        rts

; ---------------------------------------------------------------
; ENTRADA y NAVE
input:  lda JOY
        sta stk
        lda FIRE
        sta trig
        lda shipst
        cmp #1
        bne *+5
        jmp @r
        lda stk
        and #4
        bne @nl
        lda shipx
        cmp #X0+1
        bcc @nl
        dec shipx
        dec shipx
@nl:    lda stk
        and #8
        bne @nr
        lda shipx
        cmp #X0+160-16-1
        bcs @nr
        inc shipx
        inc shipx
@nr:    lda stk
        and #1
        bne @nu
        lda shipy
        cmp #40
        bcc @nu
        dec shipy
        dec shipy
@nu:    lda stk
        and #2
        bne @nd
        lda shipy
        cmp #ALTO-16
        bcs @nd
        inc shipy
        inc shipy
@nd:    ; disparo (mantener = ráfaga)
        lda cool
        beq @f
        dec cool
@f:     lda #0              ; el rayo solo existe mientras se mantiene FIRE
        sta las
        lda trig
        bne @r
        lda sprd
        beq @nlz
        jmp @sp3
@nlz:   lda cool
        bne @r
        ldx #0
        lda son
        beq @g
        inx
        lda son+1
        bne @r
@g:     lda shipx
        clc
        adc #7
        sta sx,x
        lda shipy
        sec
        sbc #6
        sta sy,x
        lda #1
        sta son,x
        lda #0
        sta sdx,x
        lda #9
        sta cool
        lda #4              ; chasquido corto: deja sitio a la batería
        sta sfx1
        rts
@sp3:   ; VECTOR LASER: rayo continuo mientras se mantiene FIRE
        lda #1
        sta las
        lda #2
        sta sfx1
@r:     rts

SPDX:   .byte <-2,2,0       ; abanico: izquierda, derecha, centro
; disparos: suben 6 líneas por cuadro (y derivan en el abanico) y chocan con los enemigos de tierra
shots:  lda sprd            ; tiempo del VECTOR LASER
        beq @t0
        lda tick
        and #3
        bne @t0
        dec sprd
@t0:    lda las
        beq @t1
        jsr laserhit
@t1:    ldx #2
@l:     lda son,x
        beq @n
        lda sy,x
        sec
        sbc #6
        bcc @off
        cmp #4
        bcc @off
        sta sy,x
        lda sx,x
        clc
        adc sdx,x
        sta sx,x
        cmp #X0
        bcc @off
        cmp #X0+158
        bcs @off
        jsr shothit
        lda gstate
        cmp #5
        bne @nbh
        jsr bossshot
@nbh:
        jmp @n
@off:   lda #0
        sta son,x
@n:     dex
        bpl @l
        rts

; VECTOR LASER: atraviesa todo lo que hay en su columna por encima de la nave; quita 1 cada 2 vueltas
laserhit:
        lda tick
        and #1
        bne @r
        lda gstate          ; el rayo contra el supertanque
        cmp #5
        bne @nb
        lda shipx
        clc
        adc #10
        sec
        sbc bx0
        cmp #52
        bcs @nb
        lda by0
        cmp shipy
        bcs @nb
        jsr bossdmg
@nb:
        ldy #NSLOT-1
@o:     lda ost,y
        cmp #1
        bne @nx
        lda otyp,y
        cmp #5
        beq @nx
        lda oyl,y           ; en pantalla y por encima de la nave
        sec
        sbc camtop
        sta tmp
        lda oyh,y
        sbc camtop+1
        bne @nx
        lda tmp
        cmp shipy
        bcs @nx
        lda ox,y            ; columna del rayo: shipx+6 .. shipx+9
        clc
        adc #X0-9
        cmp shipx
        bcs @nx
        adc #16
        cmp shipx
        bcc @nx
        lda ohp,y
        sec
        sbc #1
        sta ohp,y
        bne @nx
        tya
        tax
        sty tmp+4
        jsr kill
        ldy tmp+4
@nx:    dey
        bpl @o
@r:     rts

; ¿el disparo X da a algún enemigo vivo?
shothit:
        stx tmp+4
        ldy #NSLOT-1
@o:     lda ost,y
        cmp #1
        bne @nx
        lda otyp,y
        cmp #5
        beq @nx
        ; y en pantalla del objeto = oy - camtop (si está en 0..ALTO)
        lda oyl,y
        sec
        sbc camtop
        sta tmp
        lda oyh,y
        sbc camtop+1
        bne @nx
        lda tmp
        cmp #ALTO
        bcs @nx
        ; el disparo (8 líneas) solapa con el objeto (10 líneas)?
        ldx tmp+4
        lda sy,x
        clc
        adc #8
        cmp tmp
        bcc @nx
        lda tmp
        clc
        adc #10
        cmp sy,x
        bcc @nx
        ; x: disparo sx..sx+7 contra X0+ox .. +7
        lda ox,y
        clc
        adc #X0-4
        cmp sx,x
        bcs @nx
        adc #11
        cmp sx,x
        bcc @nx
        ; tocado
        lda #0
        sta son,x
        lda ohp,y
        sec
        sbc #1
        sta ohp,y
        bne @hit
        tya
        tax
        jsr kill
        ldx tmp+4
        rts
@hit:   lda #3
        sta sfx3
        ldx tmp+4
        rts
@nx:    dey
        bpl @o
        ldx tmp+4
        rts

; X = hueco: pasa a explosión y suma puntos
kill:   lda ox,x            ; explosión y restos van alineados a carácter
        and #$FC
        sta ox,x
        lda #2
        sta ost,x
        lda #SP_EXP0
        sta ofr,x
        lda #0
        sta otm,x
        lda #30
        sta sfx2
        ldy otyp,x
addpts: sed                 ; score = cifras 1-2, score+1 = 3-4, score+2 = 5-6
        lda score+2
        clc
        adc TYP_PT2,y
        sta score+2
        lda score+1
        adc TYP_PT,y
        sta score+1
        lda score
        adc #0
        sta score
        cld
        lda #1
        sta hudd
        rts

; ---------------------------------------------------------------
; ENEMIGOS DE TIERRA
objects:
        lda tick
        and #7
        tax
        lda #NSLOT
        sta cc              ; (cc se usa también al dibujar: se guarda)
@l:     lda ost,x
        beq @n
        stx slot9
        lda cc
        pha
        jsr obj_one
        pla
        sta cc
        ldx slot9
@n:     inx
        txa
        and #7
        tax
        dec cc
        bne @l
        rts

obj_one:
        ; ¿ya salió por abajo? (oy - camtop >= ALTO+8)
        lda oyl,x
        sec
        sbc camtop
        sta tmp
        lda oyh,x
        sbc camtop+1
        beq @lo
        cmp #$FF            ; recién aparecido: hasta 16 líneas por encima del borde
        bne @gone
        lda tmp
        cmp #$F0
        bcc @gone
        lda #0
        beq @in
@lo:    lda tmp
        cmp #ALTO+8
        bcc @in
@gone:  jsr freeobj
        rts
@in:    sta tmp+5           ; y en pantalla
        lda ost,x
        cmp #2
        beq @exp
        cmp #3
        bne *+5
        jmp @draw
        ldy otyp,x
        cpy #1
        beq @torr
        cpy #2
        bne *+5
        jmp @tanq
        cpy #4
        bne @n4
        jmp @tanh
@n4:    cpy #5
        beq @n5
        cpy #6
        bcs @n6             ; 6-9: jets
        jmp @anda
@n5:    jmp @tab
@n6:    jmp @jet
@exp:   inc otm,x
        lda otm,x
        lsr a
        lsr a
        lsr a
        cmp #3
        bcc @ef
        lda otyp,x          ; los jets no dejan restos en el cielo: desaparecen
        cmp #6
        bcc @rs
        jsr freeobj
        rts
@rs:    lda #3
        sta ost,x
        lda #SP_RESTOS
        sta ofr,x
        jmp @draw
@ef:    clc
        adc #SP_EXP0
        sta ofr,x
        jmp @draw
@torr:  jsr aim8              ; dirección a la nave -> tmp+4
        txa                     ; gira un paso cada 8 vueltas (cada torreta en su momento)
        clc
        adc tick
        and #7
        bne @tf
        lda tmp+4
        sec
        sbc odir,x
        and #7
        beq @tf
        cmp #4
        bcs @tl
        lda odir,x
        clc
        adc #1
        jmp @ts
@tl:    lda odir,x
        sec
        sbc #1
@ts:    and #7
        sta odir,x
@tf:    lda odir,x
        clc
        adc #SP_TORR0
        sta ofr,x
        lda odir,x
        cmp tmp+4
        bne @tnf                ; solo dispara cuando apunta a la nave
        jsr tryfire
@tnf:   jmp @draw
@tanq:  ; tanque: patrulla adelante y atrás por su calzada, un paso cada 4 vueltas
        jsr paso
        bcc @tq2
        lda odir,x
        bne @tqu
        inc oyl,x
        bne @tq1
        inc oyh,x
        jmp @tq1
@tqu:   lda oyl,x
        bne @tqd
        dec oyh,x
@tqd:   dec oyl,x
@tq1:   lda otm,x
        and #2
        lsr a
        clc
        adc #SP_TANQ0
        sta ofr,x
@tq2:   jsr tryfire
        jmp @draw
@anda:  ; droide: patrulla por el suelo que puede pisar (0 der, 1 izq, 2 abajo, 3 arriba)
        jsr paso
        bcs *+5
        jmp @an2
        lda otm,x           ; al acabar cada tramo de patrulla, a veces cambia de eje
        bne @an0
        lda RANDOM
        and #3
        sta odir,x
@an0:   lda ox,x
        sta tmp
        lda oyl,x
        sta tmp+1
        lda odir,x
        beq @ar
        cmp #1
        beq @al
        cmp #2
        beq @ad
        dec tmp+1
        jmp @ac
@ad:    inc tmp+1
        jmp @ac
@al:    lda tmp
        cmp #2
        bcc @abl
        dec tmp
        jmp @ac
@ar:    lda tmp
        cmp #146
        bcs @abl
        inc tmp
@ac:    jsr wkok
        bcc @abl
        lda tmp
        sta ox,x
        lda odir,x
        cmp #2
        bcc @afr
        bne @aup
        inc oyl,x
        bne @afr
        inc oyh,x
        jmp @afr
@aup:   lda oyl,x
        bne @au1
        dec oyh,x
@au1:   dec oyl,x
        jmp @afr
@abl:   lda RANDOM          ; no puede: otra dirección
        and #3
        sta odir,x
@afr:   lda otm,x
        and #2
        lsr a
        clc
        adc #SP_ANDA0
        sta ofr,x
@an2:   jsr tryfire
        jmp @draw
@tanh:  ; tanque por la calle: patrulla un tramo y da la vuelta
        jsr paso
        bcc @th2
        jsr pasox
        lda otm,x
        and #2
        lsr a
        sta tmp
        lda odir,x
        asl a
        ora tmp
        clc
        adc #SP_TANHR0
        sta ofr,x
@th2:   jsr tryfire
        jmp @draw
@jet:   ; jet: en picado (2 líneas cada 2 vueltas); 7/8 derivan 4 px cada 16 líneas; 9 persigue a la nave
        txa
        clc
        adc tick
        and #1
        beq *+5
        jmp @jf
        lda oyl,x
        clc
        adc #2
        sta oyl,x
        bcc @j1
        inc oyh,x
@j1:    lda #SP_JET0+SP_JET1 ; alterna los dos dibujos (no con eor: SP_JET0 puede ser impar)
        sec
        sbc ofr,x
        sta ofr,x
        lda otyp,x
        cmp #9
        beq @jc
        cmp #7
        bcc @jf
        lda oyl,x
        and #15
        bne @jf
        lda otyp,x
        cmp #7
        bne @jl
        lda ox,x
        cmp #141
        bcs @jf
        adc #4
        sta ox,x
        bne @jf
@jl:    lda ox,x
        cmp #4
        bcc @jf
        sbc #4
        sta ox,x
        jmp @jf
@jc:    txa
        clc
        adc tick
        and #7
        bne @jf
        lda tmp+5           ; solo mientras está por encima de la nave
        cmp shipy
        bcs @jf
        lda ox,x
        clc
        adc #X0+6
        sec
        sbc shipx
        sbc #8
        bcc @jr
        cmp #4
        bcc @jf
        lda ox,x
        cmp #4
        bcc @jf
        sbc #4
        sta ox,x
        jmp @jf
@jr:    cmp #$FC
        bcs @jf
        lda ox,x
        cmp #141
        bcs @jf
        adc #4
        sta ox,x
@jf:    jsr tryfire
        jmp @draw
@tab:   ; tableta: se recoge pasando por encima
        lda shipst
        cmp #1
        beq @draw
        lda tmp+5
        clc
        adc #8
        cmp shipy
        bcc @draw
        lda shipy
        clc
        adc #14
        cmp tmp+5
        bcc @draw
        lda ox,x
        clc
        adc #X0+8
        cmp shipx
        bcc @draw
        lda shipx
        clc
        adc #16
        sec
        sbc #X0
        cmp ox,x
        bcc @draw
        lda #150            ; 150 x 4 cuadros = 10 s de láser triple
        sta sprd
        lda #50
        sta sfx3
        ldy #5
        jsr addpts
        jmp freeobj
@draw:  ; redibujar solo si cambió algo
        lda ofr,x
        cmp odr,x
        bne @d
        lda ox,x
        cmp odx,x
        bne @d
        lda oyl,x
        cmp ody,x
        bne @d
        rts
@d:     lda rdc             ; como mucho 3 composiciones por vuelta...
        cmp #3
        bcs @skip
        lda VCOUNT          ; ...y solo si queda cuadro: haz antes de la línea 128
        cmp #120            ; (>= 120: aún en la parte baja del cuadro anterior, vamos sobrados)
        bcs @ok
        cmp #64
        bcs @skip
@ok:    inc rdc
        jmp drawobj
@skip:  rts

; patrulla: C = 1 si a este enemigo le toca dar un paso (1 de cada 4 vueltas);
; cuenta los pasos y da la vuelta cada 28
paso:   txa
        clc
        adc tick
        and #3
        bne @no
        inc otm,x
        lda otm,x
        cmp #28
        bcc @si
        lda #0
        sta otm,x
        lda odir,x
        eor #1
        sta odir,x
@si:    sec
        rts
@no:    clc
        rts
; ¿cabe el droide con x = tmp, y (byte bajo) = tmp+1? miran la cabeza y los pies -> C = 1 si sí
wkok:   lda tmp+1
        clc
        adc #2
        jsr wkrow
        bcc @r
        lda tmp+1
        clc
        adc #10
        jmp wkrow
@r:     rts
wkrow:  lsr a
        lsr a
        lsr a
        tay
        lda TRLO,y
        sta ptr2
        lda TRHI,y
        sta ptr2+1
        lda tmp
        clc
        adc #1
        lsr a
        lsr a
        tay
        lda (ptr2),y
        and #$7F
        tay
        lda WALK,y
        beq @n
        lda tmp
        clc
        adc #6
        lsr a
        lsr a
        tay
        lda (ptr2),y
        and #$7F
        tay
        lda WALK,y
        beq @n
        sec
        rts
@n:     clc
        rts

; un píxel en x según la dirección (y da la vuelta en los bordes)
pasox:  lda odir,x
        bne @l
        lda ox,x
        cmp #148
        bcs @vuelta
        inc ox,x
        rts
@l:     lda ox,x
        beq @vuelta
        dec ox,x
        rts
@vuelta:
        lda odir,x
        eor #1
        sta odir,x
        lda #0
        sta otm,x
        rts

; dirección (0-7, 0 = arriba, en el sentido del reloj) de la torreta X a la nave -> tmp+4
; usa tmp+5 = y del objeto en pantalla
aim8:   lda #0
        sta tmp+2               ; signos: bit 0 dx<0, bit 1 dy<0
        lda shipx
        clc
        adc #8
        sec
        sbc #X0+4
        bcs @x1
        lda #0
@x1:    sec
        sbc ox,x
        bcs @x2
        eor #$FF
        adc #1
        inc tmp+2
@x2:    sta tmp                 ; |dx| en píxeles
        lda tmp+5
        clc
        adc #6
        sta tmp+1
        lda shipy
        clc
        adc #8
        sec
        sbc tmp+1
        bcs @y2
        eor #$FF
        adc #1
        pha
        lda tmp+2
        ora #2
        sta tmp+2
        pla
@y2:    sta tmp+1               ; |dy| en líneas
        lda tmp                 ; a = |dx| * 2 (un píxel es más ancho que una línea)
        asl a
        bcc @a1
        lda #$FF
@a1:    sta tmp
        ; ¿horizontal? a > 2b
        lda tmp+1
        asl a
        bcs @nh
        cmp tmp
        bcs @nh
        lda tmp+2
        and #1
        beq @e
        lda #6
        sta tmp+4
        rts
@e:     lda #2
        sta tmp+4
        rts
@nh:    ; ¿vertical? b > 2a
        lda tmp
        asl a
        bcs @dg
        cmp tmp+1
        bcs @dg
        lda tmp+2
        and #2
        beq @s
        lda #0
        sta tmp+4
        rts
@s:     lda #4
        sta tmp+4
        rts
@dg:    ldy tmp+2               ; diagonales según los signos
        lda DIAG,y
        sta tmp+4
        rts
DIAG:   .byte 3,5,1,7           ; abajo-der, abajo-izq, arriba-der, arriba-izq
; velocidad (8.8) y boca del cañón por dirección
DVXH:   .byte $00,$00,$01,$00,$00,$FF,$FE,$FF
DVXL:   .byte $00,$D9,$33,$D9,$00,$27,$CD,$27
DVYH:   .byte $FE,$FE,$00,$01,$02,$01,$00,$FE
DVYL:   .byte $00,$9A,$00,$66,$00,$66,$00,$9A
DMX:    .byte 0,4,5,4,0,<-4,<-5,<-4
DMY:    .byte <-9,<-8,<-3,2,3,2,<-3,<-8

; disparo enemigo cuando le toca, si está por encima de la nave
tryfire:
        lda shipst
        cmp #1
        beq @r
        dec ofire,x
        bne @r
        lda RANDOM          ; recarga: más rápida en cada fase
        and #63
        adc #70
        ldy fase
        sec
        sbc EFZ-1,y
        sta ofire,x
        lda otyp,x
        cmp #1
        beq @fr                 ; la torreta dispara hacia donde apunta
        lda tmp+5
        clc
        adc #24
        cmp shipy
        bcs @r
@fr:    ; bala libre
        ldy #5
@f:     lda bon,y
        beq @ok
        dey
        bpl @f
@r:     rts
@ok:    lda #0
        sta bxf,y
        sta byf,y
        lda otyp,x
        cmp #1
        bne @dn
        ; torreta: sale por la boca del cañón con la velocidad de su dirección
        stx tmp+2
        lda odir,x
        tax
        lda DVXH,x
        sta bvxh,y
        lda DVXL,x
        sta bvx,y
        lda DVYH,x
        sta bvyh,y
        lda DVYL,x
        sta bvyl,y
        lda DMX,x
        sta tmp
        lda DMY,x
        sta tmp+1
        ldx tmp+2
        lda ox,x
        clc
        adc #X0+4
        clc
        adc tmp
        sta bx,y
        lda tmp+5
        clc
        adc #6
        clc
        adc tmp+1
        cmp #ALTO-8
        bcs @nob
        sta by,y
        lda #1
        sta bon,y
        lda #4
        sta sfx3
        rts
@nob:   rts
@dn:    lda #2
        sta bvyh,y
        lda #0
        sta bvyl,y
        lda ox,x
        clc
        adc #X0+3
        sta bx,y
        lda tmp+5
        clc
        adc #10
        sta by,y
        ; velocidad x = (dx * 2) / (dy / 2)... aproximada por tabla: dx/dy en 8.8
        lda shipx
        clc
        adc #7
        sec
        sbc bx,y
        sta tmp             ; dx con signo
        lda shipy
        sec
        sbc by,y
        lsr a               ; cuadros hasta llegar (baja 2 líneas por cuadro)
        bne @d1
        lda #1
@d1:    sta tmp+1
        stx tmp+2
        sty tmp+3
        jsr aimdiv          ; -> tmp+4 (frac), A (entero con signo)
        ldy tmp+3
        ldx tmp+2
        sta bvxh,y
        lda tmp+4
        sta bvx,y
        lda #1
        sta bon,y
        lda #4
        sta sfx3
        rts

; tmp = dx con signo, tmp+1 = cuadros. Devuelve dx/cuadros en 8.8 (A = alto, tmp+4 = bajo), limitado a +-2
aimdiv: lda tmp
        php
        bpl @p
        eor #$FF
        clc
        adc #1
@p:     sta tmp+5           ; |dx|
        ; división 16/8: (|dx| << 8) / cuadros
        lda #0
        sta tmp+4
        ldx #16
        lda #0
@dv:    asl tmp+4
        rol tmp+5
        rol a
        cmp tmp+1
        bcc @nb
        sbc tmp+1
        inc tmp+4
@nb:    dex
        bne @dv
        ; cociente en tmp+5:tmp+4 (alto:bajo)
        lda tmp+5
        cmp #2
        bcc @lim
        lda #2
        sta tmp+5
        lda #0
        sta tmp+4
@lim:   plp
        bpl @pos
        lda tmp+4
        eor #$FF
        clc
        adc #1
        sta tmp+4
        lda tmp+5
        eor #$FF
        adc #0
        rts
@pos:   lda tmp+5
        rts

; ---------------------------------------------------------------
; dibujo de un enemigo de tierra en sus 9 caracteres (X = hueco)
drawobj:
        stx slot9
        ; celda nueva
        lda oyh,x
        sta tmp
        lda oyl,x
        lsr tmp
        ror a
        lsr tmp
        ror a
        lsr tmp
        ror a
        and #31
        sta nr
        lda ox,x
        lsr a
        lsr a
        sta nc
        lda opl,x
        beq @save
        lda nr
        cmp orow,x
        bne @mv
        lda nc
        cmp ocol,x
        beq @comp
@mv:    jsr restore
@save:  ; terreno de las 9 celdas, leído de la copia limpia (nunca de la pantalla: ahí puede haber otro enemigo)
        ldx slot9
        lda nr
        sta orow,x
        lda nc
        sta ocol,x
        lda #1
        sta opl,x
        lda SL9,x
        sta tmp+2
        lda #0
        sta cr
@sr:    lda orow,x
        clc
        adc cr
        and #31
        tay
        lda TRLO,y
        sta ptr
        lda TRHI,y
        sta ptr+1
        ldy ocol,x
        lda (ptr),y
        stx tmp+3
        ldx tmp+2
        sta osav,x
        iny
        lda (ptr),y
        sta osav+1,x
        iny
        lda (ptr),y
        sta osav+2,x
        inx
        inx
        inx
        stx tmp+2
        ldx tmp+3
        inc cr
        lda cr
        cmp #3
        bne @sr
@comp:  ldx slot9
        lda ofr,x
        sta odr,x
        lda ox,x
        sta odx,x
        lda oyl,x
        sta ody,x
        and #7
        sta yoff
        ; bloque del sprite = dibujo*4 + (x & 3)
        lda ofr,x
        asl a
        asl a
        sta tmp
        lda ox,x
        and #3
        ora tmp
        tay
        lda SPR_LO,y
        sta spt
        lda SPR_HI,y
        sta spt+1
        lda SL9,x
        sta tmp+2           ; índice en osav
        lda #0
        sta cr
@row:   ; línea del sprite que cae en la línea 0 de la celda (con signo) y líneas válidas de la celda
        lda cr
        asl a
        asl a
        asl a
        sec
        sbc yoff
        sta sl0
        bpl @p0
        eor #$FF            ; lmin = -sl0
        clc
        adc #1
        sta lmin
        lda #7
        sta lmax
        bne @p1
@p0:    lda #0
        sta lmin
        lda #11
        sec
        sbc sl0
        cmp #8
        bcc @p2
        lda #7
@p2:    sta lmax            ; (si sl0 > 15 queda negativo: celda sin sprite)
@p1:    lda #0
        sta cc
@cel:   ldy tmp+2
        lda osav,y
        sta tmp+3           ; código del terreno
        ; información de la columna: primera/última línea con algo y con LED
        lda cc
        asl a
        asl a
        adc #72
        tay
        lda sl0             ; primera línea visible del sprite en la celda
        clc
        adc lmin
        sta tmp             ; a = sl0+lmin
        lda sl0
        clc
        adc lmax
        sta tmp+1           ; b = sl0+lmax
        lda lmax
        bmi @emp
        ; intersección con [primera, última] de la columna
        lda (spt),y         ; primera
        cmp tmp
        bcs @f1
        lda tmp
@f1:    sta tmp+4           ; max(a, primera)
        iny
        lda (spt),y         ; última
        cmp tmp+1
        bcc @f2
        lda tmp+1
@f2:    cmp tmp+4           ; min(b, última) < max(a, primera) -> vacía
        bcs @noemp
@emp:   lda tmp+3           ; celda sin nada del sprite: el terreno tal cual
        sta tmp+4
        lda #0
        sta redf
        jmp @wrb
@noemp: iny                 ; ¿LED en la parte visible?
        lda (spt),y
        cmp tmp
        bcs @r1
        lda tmp
@r1:    sta tmp+4
        iny
        lda (spt),y
        cmp tmp+1
        bcc @r2
        lda tmp+1
@r2:    ldx #0
        cmp tmp+4
        bcc @r3
        ldx #1
@r3:    stx redf
        txa                 ; los que andan por los caminos (tanques y droides) van sin LED si el terreno
        beq @r4             ; de la celda tiene valor 3: recolorearlo les dejaría un recuadro al moverse
        ldy slot9           ; (torretas, tabletas y jets lo conservan siempre)
        lda otyp,y
        cmp #2
        bcc @r4
        cmp #5
        bcs @r4
        lda tmp+3
        and #$7F
        tax
        lda T3,x
        beq @r4
        lda #2              ; 2: LED suprimido -> el rojo del dibujo pasa a claro
        sta redf
@r4:    ldx slot9
        ; punteros: carácter del terreno, carácter del hueco, gráfico y máscara de la columna
        lda tmp+3
        and #$7F
        jsr chptr
        lda cpt
        sta src
        lda cpt+1
        sta src+1
        lda SLC,x
        clc
        adc cr
        adc cr
        adc cr
        adc cc
        sta tmp+4           ; carácter del hueco
        jsr chptr
        lda cpt
        sta dpt
        lda cpt+1
        sta dpt+1
        ldy cc              ; gpt = spt + cc*24 + sl0 (sl0 con signo)
        lda CC24,y
        clc
        adc spt
        sta gpt
        lda spt+1
        adc #0
        sta gpt+1
        lda sl0
        bpl @g1
        dec gpt+1
@g1:    clc
        adc gpt
        sta gpt
        bcc @g2
        inc gpt+1
@g2:    lda gpt             ; mpt = gpt + 12
        clc
        adc #12
        sta mpt
        lda gpt+1
        adc #0
        sta mpt+1
        ; líneas 0..lmin-1: terreno
        ldy #0
        cpy lmin
        beq @m0
@c0:    lda (src),y
        ldx redf
        cpx #1
        bne @c0n
        jsr conv3
@c0n:   sta (dpt),y
        iny
        cpy lmin
        bne @c0
@m0:    ; líneas lmin..lmax: (terreno AND máscara) OR gráfico
@mg:    lda (gpt),y
        ldx redf
        cpx #2
        bne @mgg
        jsr conv3l
@mgg:   sta tmp6
        lda (src),y
        cpx #1
        bne @mgn
        jsr conv3
@mgn:   and (mpt),y
        ora tmp6
        sta (dpt),y
        cpy lmax
        iny
        bcc @mg
        ; líneas lmax+1..7: terreno
        cpy #8
        bcs @wrb
@c1:    lda (src),y
        ldx redf
        cpx #1
        bne @c1n
        jsr conv3
@c1n:   sta (dpt),y
        iny
        cpy #8
        bne @c1
@wrb:   ; escribir el código en el anillo
        ldx slot9
        lda orow,x
        clc
        adc cr
        and #31
        tay
        lda LMSLO,y
        clc
        adc ocol,x
        adc cc
        sta ptr
        lda LMSHI,y
        sta ptr+1
        lda redf
        cmp #1
        bne @nb7
        lda #$80
        .byte $2C           ; (salta el lda #0)
@nb7:   lda #0
        ora tmp+4
        ldy #0
        sta (ptr),y
        inc tmp+2
        inc cc
        lda cc
        cmp #3
        beq @nr
        jmp @cel
@nr:    inc cr
        lda cr
        cmp #3
        beq @end
        jmp @row
@end:   ldx slot9
        rts

; sin LED, los píxeles rojos (valor 3) del dibujo pasan a claro (valor 2)
conv3l: sta tmp+5
        lsr a
        and tmp+5
        and #$55
        eor #$FF
        and tmp+5
        rts

; con LED en la celda, el terreno de valor 3 (gris) pasa a oscuro: el bit 7 lo convertiría en rojo
conv3:  sta tmp+5
        lsr a
        and tmp+5
        and #$55
        asl a
        eor #$FF
        and tmp+5
        rts

; A = carácter -> cpt
chptr:  sta cpt
        lda #0
        asl cpt
        rol a
        asl cpt
        rol a
        asl cpt
        rol a
        ora #>CHARS
        sta cpt+1
        rts

; devuelve los códigos del terreno a las 9 celdas (X = hueco)
restore:
        ldx slot9
        lda SL9,x
        sta tmp+2
        lda #0
        sta cr
@r:     lda orow,x
        clc
        adc cr
        and #31
        tay
        lda LMSLO,y
        clc
        adc ocol,x
        sta ptr
        lda LMSHI,y
        sta ptr+1
        ldy #0
@c:     stx tmp+3
        ldx tmp+2
        lda osav,x
        inc tmp+2
        ldx tmp+3
        sta (ptr),y
        iny
        cpy #3
        bne @c
        inc cr
        lda cr
        cmp #3
        bne @r
        lda #0
        sta opl,x
        ; los enemigos que tocaban esas celdas se vuelven a componer
        ldy #NSLOT-1
@v:     cpy slot9
        beq @vn
        lda opl,y
        beq @vn
        lda orow,y
        sec
        sbc orow,x
        clc
        adc #2
        and #31
        cmp #5
        bcs @vn
        lda ocol,y
        sec
        sbc ocol,x
        clc
        adc #2
        cmp #5
        bcs @vn
        lda #$FF
        sta odr,y
@vn:    dey
        bpl @v
        rts

freeobj:
        stx slot9
        lda opl,x
        beq @n
        jsr restore
@n:     ldx slot9
        lda #0
        sta ost,x
        rts

SL9:    .byte 0,9,18,27,36,45,54,63
SLC:    .byte POOL,POOL+9,POOL+18,POOL+27,POOL+36,POOL+45,POOL+54,POOL+63

; ---------------------------------------------------------------
; BALAS ENEMIGAS (misiles): bajan 2 líneas por cuadro con su deriva
bullets:
        ldx #5
@l:     lda bon,x
        beq @n
        lda bxf,x
        clc
        adc bvx,x
        sta bxf,x
        lda bx,x
        adc bvxh,x
        sta bx,x
        cmp #X0
        bcc @off
        cmp #X0+160
        bcs @off
        lda byf,x
        clc
        adc bvyl,x
        sta byf,x
        lda by,x
        adc bvyh,x
        sta by,x
        cmp #ALTO-7
        bcs @off                ; abajo del todo o «negativa» (salió por arriba)
        cmp #2
        bcc @off
        jmp @n
@off:   lda #0
        sta bon,x
@n:     dex
        bpl @l
        rts

; ¿alguna bala da a la nave?
hit_ship:
        lda shipst
        bne @r
        lda cheat
        bne @r
        ldx #5
@l:     lda bon,x
        beq @n
        lda bx,x
        sec
        sbc shipx           ; zona de impacto reducida: solo el fuselaje (5 x 7), no las alas
        sbc #4
        cmp #5
        bcs @n
        lda by,x
        sec
        sbc shipy
        sbc #3
        cmp #7
        bcs @n
        lda #0
        sta bon,x
        jmp die
@n:     dex
        bpl @l
@r:     rts

die:    lda #1
        sta shipst
        lda #0
        sta shiptm
        lda #80
        sta sfx2
        rts

; ---------------------------------------------------------------
; nave: explosión, reaparición e invulnerabilidad (3 s parpadeando)
shipupd:
        lda shipst
        cmp #1
        bne @inv
        inc shiptm
        lda shiptm
        cmp #90
        bne @r
        dec lives
        lda #1
        sta hudd
        lda lives
        bne @resp
        jsr musstop
        lda #4              ; GAME OVER
        sta gstate
        lda #0
        sta gtm
        rts
@resp:  lda #2
        sta shipst
        lda #180
        sta shiptm
        lda #X0+72
        sta shipx
        lda #150
        sta shipy
        ldx #5
        lda #0
@b:     sta bon,x
        dex
        bpl @b
        rts
@inv:   cmp #2
        bne @r
        dec shiptm
        bne @r
        lda #0
        sta shipst
@r:     rts

; ===============================================================
; SUPERTANQUE (jefe de las fases 1 a 4)
bossini:
        ldx #NSLOT-1        ; fuera los enemigos normales
@fo:    lda ost,x
        beq @fn
        jsr freeobj
@fn:    dex
        bpl @fo
        ldx #5
        lda #0
@cb:    sta bon,x
        dex
        bpl @cb
        ; datos del jefe de esta fase: SUPERTANQUE (1-4) o RODAS II (5)
        ldx #0
        lda fase
        cmp #5
        bcc @t0
        ldx #2
@t0:    lda JCH,x
        sta src
        lda JCH+1,x
        sta src+1
        lda JB7,x
        sta ptr
        lda JB7+1,x
        sta ptr+1
        ldy #71
@b7:    lda (ptr),y
        sta BB7,y
        dey
        bpl @b7
        lda JCO,x
        sta ptr
        lda JCO+1,x
        sta ptr+1
        ldy #71
@bc:    lda (ptr),y
        sta BCORE,y
        dey
        bpl @bc
        lda #<(CHARS+POOL*8) ; sus 72 caracteres a los huecos 56-127
        sta dst
        lda #>(CHARS+POOL*8)
        sta dst+1
        ldx #3              ; 576 = 2 x 256 + 64
        ldy #0
@cp:    lda (src),y
        sta (dst),y
        iny
        bne @cp
        inc src+1
        inc dst+1
        dex
        cpx #1
        bne @cp
@cq:    lda (src),y
        sta (dst),y
        iny
        cpy #64
        bne @cq
        ; vida según la fase (112, 132, 152, 172; RODAS 200) y umbrales de los núcleos
        ldx fase
        lda JHP-1,x
        sta bhp
        lsr a
        sta cth+2           ; 1/2
        lsr a
        sta cth             ; 1/4
        clc
        adc cth+2
        sta cth+1           ; 3/4
        lda #0
        sta cth+3
        lda JFZ-1,x
        sta bfz
        lda #14
        sta bcol
        lda toprow
        clc
        adc #2
        and #31
        sta brow
        lda #0
        sta bdir
        sta bflash
        lda #30
        sta bmov
        lda #90
        sta bf1
        lda #140
        sta bf2
        lda #200
        sta bf3
        lda #0
        sta bbur
        lda #5              ; música del jefe
        jsr musstart
        lda #5
        sta gstate
        lda #1
        sta hudd
        lda #60
        sta sfx3
        jsr bossxy
        jmp bossput

; esquina del jefe en pantalla
bossxy: lda bcol
        asl a
        asl a
        clc
        adc #X0
        sta bx0
        lda brow
        sec
        sbc toprow
        and #31
        asl a
        asl a
        asl a
        sec
        sbc vs
        sta by0
        rts

; escribe sus 60 códigos en el anillo
bossput:
        ldx #0
        lda #0
        sta cr
@r:     lda brow
        clc
        adc cr
        and #31
        tay
        lda LMSLO,y
        clc
        adc bcol
        sta ptr
        lda LMSHI,y
        sta ptr+1
        ldy #0
@c:     txa
        clc
        adc #POOL
        ora BB7,x
        sta (ptr),y
        inx
        iny
        cpy #12
        bne @c
        inc cr
        lda cr
        cmp #6
        bne @r
        rts

; A = columna: devuelve esa columna de las 6 filas del jefe al terreno del mapa
bosscol:
        sta tmp+1
        lda #0
        sta cr
@r:     lda brow
        clc
        adc cr
        and #31
        tay
        lda LMSLO,y
        sta dst
        lda LMSHI,y
        sta dst+1
        lda TRLO,y
        sta ptr
        lda TRHI,y
        sta ptr+1
        ldy tmp+1
        lda (ptr),y
        sta (dst),y
        inc cr
        lda cr
        cmp #6
        bne @r
        rts

bossupd:
        ; movimiento: una columna cada 24 vueltas (furioso: 12)
        dec bmov
        bne @nm
        lda #24
        ldx bhp
        cpx cth+2
        bcs @m0
        lda #12
@m0:    sta bmov
        lda bdir
        bne @ml
        lda bcol
        cmp #27
        bcc @mr
        inc bdir
        jmp @nm
@mr:    lda bcol
        jsr bosscol
        inc bcol
        jmp @mv
@ml:    lda bcol
        cmp #2
        bcs @mlg
        dec bdir
        jmp @nm
@mlg:   clc
        adc #11
        jsr bosscol
        dec bcol
@mv:    jsr bossput
        jsr bossxy
@nm:    lda shipst          ; no dispara mientras explotas
        cmp #1
        bne @fire
        rts
@fire:  ; cañones dobles: dos balas dirigidas
        dec bf1
        bne @f2
        lda #75
        ldx bhp
        cpx cth+2
        bcs @c0
        lda #45
@c0:    sec
        sbc bfz
        sta bf1
        lda bx0
        clc
        adc #3
        sta fbx
        lda by0
        clc
        adc #30
        sta fby
        jsr fireaim
        lda bx0
        clc
        adc #45
        sta fbx
        jsr fireaim
@f2:    ; abanico de 3 desde el núcleo de abajo
        dec bf2
        beq *+5
        jmp @f3
        lda #110
        ldx bhp
        cpx cth+2
        bcs @c1
        lda #70
@c1:    sec
        sbc bfz
        sta bf2
        ldx fase            ; cada jefe con su segundo ataque
        lda JATQ-1,x
        cmp #1
        beq @spr
        cmp #2
        bne @a3
        lda #3              ; 2: ráfaga de 3 balas dirigidas
        sta bbur
        jmp @f3
@a3:    cmp #3
        bne @a4
        jsr fan5            ; 3: abanico de 5 hacia abajo
        jmp @f3
@a4:    cmp #4
        bne @a5
        lda frame           ; 4: alterna abanico de 3 y ráfaga de 4
        and #$40
        beq @spr
        lda #4
        sta bbur
        jmp @f3
@a5:    jsr rodasburst      ; 5: RODAS II, estrella de 5 desde el ojo...
        lda bhp
        cmp cth+2
        bcs @f3
        lda #3              ; ...y, herido, ráfaga dirigida
        sta bbur
        jmp @f3
@spr:
        lda bx0
        clc
        adc #24
        sta fbx
        lda by0
        clc
        adc #47
        sta fby
        lda #2
        sta fvyh
        lda #0
        sta fvyl
        sta fvxl
        sta fvxh
        jsr fireb
        lda #$FF
        sta fvxh
        jsr fireb
        lda #1
        sta fvxh
        jsr fireb
@f3:    lda bbur            ; ráfaga dirigida en curso: una bala cada 8 cuadros desde el centro
        beq @f4
        lda frame
        and #7
        bne @f4
        dec bbur
        lda bx0
        clc
        adc #24
        sta fbx
        lda by0
        clc
        adc #44
        sta fby
        jsr fireaim
@f4:    ; misiles rápidos de los lanzadores (desde la fase 3 siempre; antes, con menos de 3/4 de vida)
        lda fase
        cmp #3
        bcs @f5
        lda bhp
        cmp cth+1
        bcs @r
@f5:
        dec bf3
        bne @r
        lda #60
        sta bf3
        lda #3
        sta fvyh
        lda #$80
        sta fvyl
        lda #0
        sta fvxh
        sta fvxl
        lda by0
        clc
        adc #44
        sta fby
        lda bx0
        clc
        adc #12
        sta fbx
        jsr fireb
        lda bx0
        clc
        adc #36
        sta fbx
        jsr fireb
@r:     rts

; abanico de 5 hacia abajo desde el núcleo inferior del supertanque
fan5:   lda bx0
        clc
        adc #24
        sta fbx
        lda by0
        clc
        adc #47
        sta fby
        jmp rodas5

; RODAS II: 5 balas desde el ojo (derecha, abajo-derecha, abajo, abajo-izquierda, izquierda)
rodasburst:
        lda bx0
        clc
        adc #24
        sta fbx
        lda by0
        clc
        adc #26
        sta fby
rodas5: ldx #2
@b:     lda DVXH,x
        sta fvxh
        lda DVXL,x
        sta fvxl
        lda DVYH,x
        sta fvyh
        lda DVYL,x
        sta fvyl
        stx tmp+3
        jsr fireb
        ldx tmp+3
        inx
        cpx #7
        bne @b
        rts

; bala dirigida a la nave desde fbx, fby (baja 2 líneas por cuadro)
fireaim:
        lda shipx
        clc
        adc #7
        sec
        sbc fbx
        sta tmp
        lda shipy
        sec
        sbc fby
        bcs @d0
        lda #2
@d0:    lsr a
        bne @d1
        lda #1
@d1:    sta tmp+1
        jsr aimdiv
        sta fvxh
        lda tmp+4
        sta fvxl
        lda #2
        sta fvyh
        lda #0
        sta fvyl
; bala libre con fbx, fby, fvx, fvy
fireb:  ldy #5
@f:     lda bon,y
        beq @ok
        dey
        bpl @f
        rts
@ok:    lda fbx
        sta bx,y
        lda fby
        sta by,y
        lda fvxh
        sta bvxh,y
        lda fvxl
        sta bvx,y
        lda fvyh
        sta bvyh,y
        lda fvyl
        sta bvyl,y
        lda #0
        sta bxf,y
        sta byf,y
        lda #1
        sta bon,y
        lda #4
        sta sfx3
        rts

; disparo X contra el jefe
bossshot:
        lda son,x
        beq @r
        lda sx,x
        clc
        adc #2
        sec
        sbc bx0
        cmp #50
        bcs @r
        lda sy,x
        clc
        adc #8
        sec
        sbc by0
        bcc @r
        cmp #56
        bcs @r
        lda #0
        sta son,x
        stx tmp+4
        jsr bossdmg
        ldx tmp+4
@r:     rts

; un impacto al jefe: destello, núcleos que se apagan, muerte
bossdmg:
        lda bhp
        beq @r
        dec bhp
        lda #3
        sta bflash
        lda #3
        sta sfx3
        lda #1
        sta hudd
        ldx #3
@k:     lda bhp
        cmp cth,x
        bne @kn
        txa
        clc
        adc #1
        jsr bosscore
@kn:    dex
        bpl @k
        lda bhp
        bne @r
        jsr musstop
        lda #6              ; ¡destruido!
        sta gstate
        lda #0
        sta bdt
        ldx #5
@cb:    sta bon,x
        dex
        bpl @cb
@r:     rts
JCH:    .word BOSS_CH,RODAS_CH
JB7:    .word BOSS_B7,RODAS_B7
JCO:    .word BOSS_CORE,RODAS_CORE
JHP:    .byte 104,128,152,176,200
JFZ:    .byte 0,8,14,20,24
EFZ:    .byte 0,8,16,24,28              ; enemigos: cuadros menos de recarga por fase
JATQ:   .byte 1,2,3,4,5             ; segundo ataque de cada jefe
JCOL:   .byte $C6,$84,$28,$04       ; casco = color del terreno de cada frente (verde, azul marino, arena, hormigón)

; A = núcleo (1-4): sus celdas pierden el rojo (se queda negro) y el bit 7
bosscore:
        sta tmp+3
        stx tmp+4
        lda #40
        sta sfx2
        lda #$10            ; +1000 puntos
        sta tmp
        jsr addk
        ldx #0
        lda #0
        sta cr
@r:     lda brow
        clc
        adc cr
        and #31
        tay
        lda LMSLO,y
        clc
        adc bcol
        sta ptr
        lda LMSHI,y
        sta ptr+1
        ldy #0
@c:     lda BCORE,x
        cmp tmp+3
        bne @n
        txa                 ; código sin bit 7
        clc
        adc #POOL
        sta (ptr),y
        jsr burnch          ; y su dibujo: rojo -> oscuro
@n:     inx
        iny
        cpy #12
        bne @c
        inc cr
        lda cr
        cmp #6
        bne @r
        ldx tmp+4
        rts

; carácter del jefe nº X: los píxeles de valor 3 pasan a 1 (oscuro)
burnch: txa
        pha
        tya
        pha
        txa
        clc
        adc #POOL
        jsr chptr
        ldy #7
@b:     lda (cpt),y
        jsr conv3
        sta (cpt),y
        dey
        bpl @b
        pla
        tay
        pla
        tax
        rts

; suma tmp (BCD) a las centenas y millares (cifras 3-4)
addk:   sed
        lda score+1
        clc
        adc tmp
        sta score+1
        lda score
        adc #0
        sta score
        cld
        lda #1
        sta hudd
        rts

; muerte del supertanque: 3 s de explosiones encadenadas sobre el casco y destellos
bossdie:
        inc bdt
        lda bdt
        cmp #180
        bcc @go
        jmp @end
@go:    and #3              ; estruendo continuo
        bne @s
        lda #30
        sta sfx2
@s:     lda bdt             ; destellos de pantalla al principio
        cmp #60
        bcs @nf
        and #4
        beq @f0
        lda #$0E
        bne @f1
@f0:    lda pcolsav
@f1:    sta pcol
        jmp @bu
@nf:    lda pcolsav
        sta pcol
@bu:    ; cada 3 vueltas, un carácter del casco se quema
        lda bdt
        and #3
        bne @bx
        lda RANDOM
        and #127
        cmp #72
        bcs @bx
        tax
        jsr burnch
@bx:    ; explosiones con P2 y P3 (las bolas no se usan: no hay balas)
        ldx #1
@e:     ldy fwoy,x
        jsr fwclr
        lda fwst,x
        bne @act
        lda RANDOM
        and #31
        clc
        adc #4
        adc bx0
        sta fwx,x
        lda RANDOM
        and #31
        clc
        adc by0
        adc #Y0
        sta fwy,x
        lda #1
        sta fwst,x
        lda RANDOM
        and #$30
        ora #$0E
        cpx #0
        bne @c3
        sta PCOLR2
        jmp @nx
@c3:    sta PCOLR3
        jmp @nx
@act:   inc fwst,x
        lda fwst,x
        cmp #24
        bcc @dr
        lda #0
        sta fwst,x
        jmp @nx
@dr:    lsr a
        lsr a
        sta tmp
        asl a
        adc tmp
        asl a
        asl a
        sta tmp
        ldy fwy,x
        tya
        sta fwoy,x
        stx tmp+1
        ldx tmp
        lda #12
        sta tmp+2
@p:     lda FWPAT,x
        pha
        lda tmp+1
        bne @p3
        pla
        sta PM2,y
        jmp @pn
@p3:    pla
        sta PM3,y
@pn:    iny
        inx
        dec tmp+2
        bne @p
        ldx tmp+1
@nx:    dex
        bmi *+5
        jmp @e
        ldx #5              ; las franjas de la DLI con la x de cada explosión
@bh:    lda fwx
        sta B2,x
        lda fwx+1
        sta B3,x
        dex
        bpl @bh
        rts
@end:   ; chatarra: todo el casco a oscuro, sin rojo
        ldx #71
@w:     jsr burnch
        dex
        bpl @w
        ldx #0
        jsr bossput0
        ldx #1
@ce:    ldy fwoy,x
        jsr fwclr
        lda #0
        sta fwst,x
        dex
        bpl @ce
        lda pcolsav
        sta pcol
        lda #$5C
        sta PCOLR2
        sta PCOLR3
        lda #$50            ; +5000
        sta tmp
        jsr addk
        lda #3              ; FASE SUPERADA
        sta gstate
        lda #0
        sta gtm
        lda #2
        sta hudd
        rts

; como bossput pero sin bit 7 (chatarra)
bossput0:
        ldx #0
        lda #0
        sta cr
@r:     lda brow
        clc
        adc cr
        and #31
        tay
        lda LMSLO,y
        clc
        adc bcol
        sta ptr
        lda LMSHI,y
        sta ptr+1
        ldy #0
@c:     txa
        clc
        adc #POOL
        sta (ptr),y
        inx
        iny
        cpy #12
        bne @c
        inc cr
        lda cr
        cmp #6
        bne @r
        rts

; ---------------------------------------------------------------
; SPRITES: se pintan al empezar el cuadro (el haz está arriba)
drawpm: ; nave
        ldy oshipy
        lda #0
        ldx #NAVE_ALTO+3        ; (+2: la llama del motor)
@cl:    sta PM0+Y0-1,y
        sta PM1+Y0-1,y
        iny
        dex
        bne @cl
        lda shipst
        cmp #1
        beq @boom
        cmp #2
        bne @on
        lda frame
        and #4
        beq @hide
@on:    ldy shipy
        ldx #0
@dr:    lda NAVE_P0,x
        sta PM0+Y0,y
        lda NAVE_P1,x
        sta PM1+Y0,y
        iny
        inx
        cpx #NAVE_ALTO
        bne @dr
        lda frame               ; llama del motor, como en el título
        and #2
        beq @hide
        lda #$18
        sta PM1+Y0,y
        sta PM1+Y0+1,y
@hide:  lda shipy
        sta oshipy
        lda shipx
        sta HPOSP0
        sta HPOSP1
        jmp @shots
@boom:  ; explosión de la nave: un destello que crece
        ldy shipy
        lda shiptm
        lsr a
        lsr a
        and #7
        tax
        lda BOOMG,x
        ldx #NAVE_ALTO
@bm:    sta PM0+Y0,y
        eor #$FF
        and #$7E
        sta PM1+Y0,y
        eor #$7E
        iny
        dex
        bne @bm
        lda shipy
        sta oshipy
@shots: ; VECTOR LASER: M0+M1 desde arriba hasta la nave (solo se tocan las líneas que cambian)
        lda las
        beq @nolas
        lda shipy
        sec
        sbc #2
        sta tmp             ; altura nueva
        ldy olh
        cpy tmp
        bcs @lcut
@lgr:   lda #$0F            ; crecer
        sta PMM+Y0,y
        iny
        cpy tmp
        bcc @lgr
        bcs @lset
@lcut:  beq @lset
@lsh:   lda #0              ; encoger
        sta PMM+Y0,y
        dey
        cpy tmp
        bcs @lsh
        ldy tmp
@lset:  sty olh
        lda shipx
        clc
        adc #6
        sta HPOSM0
        adc #2
        sta HPOSM1
        jmp @balls
@nolas: ldy olh             ; apagar el rayo
        beq @nl0
        lda #0
@lcl:   dey
        sta PMM+Y0,y
        bne @lcl
        sty olh
@nl0:   ; disparos: misiles 0, 1 y 2 (8 líneas). Se borran sus bits y se repintan
        ldx #2
@s:     ldy soy,x
        lda MNOT,x
        sta tmp
        lda #8
        sta tmp+1
@sc:    lda PMM+Y0,y
        and tmp
        sta PMM+Y0,y
        iny
        dec tmp+1
        bne @sc
        lda son,x
        beq @sn
        ldy sy,x
        tya
        sta soy,x
        lda #8
        sta tmp+1
@sd:    lda PMM+Y0,y
        ora MBIT,x
        sta PMM+Y0,y
        iny
        dec tmp+1
        bne @sd
        lda sx,x
        sta HPOSM0,x
@sn:    dex
        bpl @s
@balls: ; balas: bolas rosas en P2/P3, 2 por franja de 4 filas (la DLI cambia HPOS por franja)
        ldx #5
        lda #0
@cu:    sta U2,x
        sta U3,x
        sta B2,x
        sta B3,x
        dex
        bpl @cu
        ldx #5              ; borrar las bolas del cuadro anterior
@bc:    lda bpl_,x
        beq @bcn
        ldy boy,x
        lda #0
        cmp #0
        lda bpl_,x
        cmp #2
        bne @b3c
        lda #0
        sta PM2+Y0,y
        sta PM2+Y0+1,y
        sta PM2+Y0+2,y
        sta PM2+Y0+3,y
        sta PM2+Y0+4,y
        sta PM2+Y0+5,y
        jmp @bcz
@b3c:   lda #0
        sta PM3+Y0,y
        sta PM3+Y0+1,y
        sta PM3+Y0+2,y
        sta PM3+Y0+3,y
        sta PM3+Y0+4,y
        sta PM3+Y0+5,y
@bcz:   sta bpl_,x
@bcn:   dex
        bpl @bc
        lda frame           ; quién elige primero cambia cada cuadro (si sobran, parpadean por turnos)
        and #3
        sta tmp+3
        lda #6
        sta tmp+2
@bd:    ldx tmp+3
        lda bon,x
        bne *+5
        jmp @bnx
        ; franjas de la bola: (y + vs) / 32 de arriba y de abajo
        lda by,x
        clc
        adc vs
        lsr a
        lsr a
        lsr a
        lsr a
        lsr a
        sta tmp
        lda by,x
        clc
        adc vs
        adc #5
        lsr a
        lsr a
        lsr a
        lsr a
        lsr a
        cmp #6
        bcc @f5
        lda #5
@f5:    sta tmp+1
        ; ¿P2 libre en las dos franjas?
        ldy tmp
        lda U2,y
        ldy tmp+1
        ora U2,y
        bne @try3
        lda #1
        ldy tmp
        sta U2,y
        ldy tmp+1
        sta U2,y
        lda bx,x
        sec
        sbc #4
        ldy tmp
        sta B2,y
        ldy tmp+1
        sta B2,y
        lda #2
        sta bpl_,x
        ldy by,x
        tya
        sta boy,x
        lda #$00
        sta PM2+Y0,y
        sta PM2+Y0+5,y
        lda #$38
        sta PM2+Y0+1,y
        sta PM2+Y0+4,y
        lda #$7C
        sta PM2+Y0+2,y
        sta PM2+Y0+3,y
        jmp @bnx
@try3:  ldy tmp
        lda U3,y
        ldy tmp+1
        ora U3,y
        bne @bnx            ; no cabe: este cuadro no se ve (la próxima vez elige antes)
        lda #1
        ldy tmp
        sta U3,y
        ldy tmp+1
        sta U3,y
        lda bx,x
        sec
        sbc #4
        ldy tmp
        sta B3,y
        ldy tmp+1
        sta B3,y
        lda #3
        sta bpl_,x
        ldy by,x
        tya
        sta boy,x
        lda #$00
        sta PM3+Y0,y
        sta PM3+Y0+5,y
        lda #$38
        sta PM3+Y0+1,y
        sta PM3+Y0+4,y
        lda #$7C
        sta PM3+Y0+2,y
        sta PM3+Y0+3,y
@bnx:   lda tmp+3
        clc
        adc #1
        cmp #6
        bcc @b6
        lda #0
@b6:    sta tmp+3
        dec tmp+2
        beq *+5
        jmp @bd
        ; brillo de las bolas
        lda frame
        and #4
        beq @g0
        lda #$5E
        bne @g1
@g0:    lda #$5A
@g1:    sta PCOLR2
        sta PCOLR3
        rts
MNOT:   .byte $FC,$F3,$CF
MBIT:   .byte $03,$0C,$30,$C0
BOOMG:  .byte $18,$3C,$7E,$FF,$DB,$A5,$42,$00

; X = 0/1, Y = línea: 8 líneas de disparo con el valor A
setshot:
        sta tmp
        txa
        bne @3
        lda tmp
        sta PM2+Y0,y
        sta PM2+Y0+1,y
        sta PM2+Y0+2,y
        sta PM2+Y0+3,y
        sta PM2+Y0+4,y
        sta PM2+Y0+5,y
        lda #$24
        sta PM2+Y0+6,y
        sta PM2+Y0+7,y
        rts
@3:     lda tmp
        sta PM3+Y0,y
        sta PM3+Y0+1,y
        sta PM3+Y0+2,y
        sta PM3+Y0+3,y
        sta PM3+Y0+4,y
        sta PM3+Y0+5,y
        lda #$24
        sta PM3+Y0+6,y
        sta PM3+Y0+7,y
        rts
clrshot:
        lda #0
        jmp setshot0
setshot0:
        txa
        bne @3
        lda #0
        .repeat 8,i
        sta PM2+Y0+i,y
        .endrep
        rts
@3:     lda #0
        .repeat 8,i
        sta PM3+Y0+i,y
        .endrep
        rts

; sprites fuera del todo: sin DMA GTIA repite lo último que cargó en todas las líneas
pmoff:  lda #0
        sta GRACTL
        ldx #$11
@p:     sta HPOSP0,x        ; HPOSP0-3, HPOSM0-3, SIZE*, GRAFP0-3, GRAFM
        dex
        bpl @p
        lda #1
        sta SIZEP0
        sta SIZEP1
        rts

clrpmg: lda #0
        tax
@c:     sta PMG+$300,x
        sta PMG+$400,x
        sta PMG+$500,x
        sta PMG+$600,x
        sta PMG+$700,x
        inx
        bne @c
        rts

; ---------------------------------------------------------------
; MARCADOR: "PUNTOS 000000  RECORD 000000  VIDAS 3"
drawhud:
        lda #0
        sta hudd
        ldx #39
        lda #0
@c:     sta HUD,x
        dex
        bpl @c
        ldx #0
@t:     lda HUDTXT,x
        beq @td
        sec
        sbc #32
        sta HUD+1,x
        inx
        bne @t
@td:    ldx #8
        lda score
        jsr bcd2
        lda score+1
        jsr bcd2
        lda score+2
        jsr bcd2
        ldx #22
        lda hisc
        jsr bcd2
        lda hisc+1
        jsr bcd2
        lda hisc+2
        jsr bcd2
        lda lives
        clc
        adc #16
        sta HUD+35
        lda ftm             ; nombre de la fase al empezar (línea entera)
        beq @nft
        ldx #39
        lda #0
@fc:    sta HUD,x
        dex
        bpl @fc
        ldy #21
@fn:    lda (pnom),y
        sta HUD+9,y
        dey
        bpl @fn
        rts
@nft:   lda gstate
        cmp #5
        bne @nbb
        ldx #4              ; JEFE + barra de vida
@jf:    lda MSGJF,x
        sta HUD+15,x
        dex
        bpl @jf
        lda bhp
        clc
        adc #7
        lsr a
        lsr a
        lsr a
        sta tmp
        ldx #0
@bb:    lda #0
        cpx tmp
        bcs @bb1
        lda #$80            ; bloque lleno (espacio en inverso)
@bb1:   sta HUD+20,x
        inx
        cpx #14
        bne @bb
        rts
@nbb:   lda cheat
        beq @nch
        ldx #12
@iv:    lda MSGIV,x
        sta HUD+15,x
        dex
        bpl @iv
@nch:
        lda gstate
        cmp #3
        bne @r
        ldx #0
@m:     lda MSGFIN,x
        beq @r
        sec
        sbc #32
        sta HUD+15,x
        inx
        bne @m
@r:     rts
; A = 2 cifras BCD -> HUD+x
bcd2:   pha
        lsr a
        lsr a
        lsr a
        lsr a
        clc
        adc #16
        sta HUD,x
        inx
        pla
        and #15
        clc
        adc #16
        sta HUD,x
        inx
        rts
HUDTXT: .byte "PUNTOS        RECORD        VIDAS",0
MSGFIN: .byte "FASE SUPERADA",0

; ---------------------------------------------------------------
; fin de la fase (de momento: aviso y vuelve a empezar; el SUPERTANQUE va aquí)
finfase:
        inc gtm
        lda gtm
        cmp #240
        bne @r
        lda fase
        cmp #NFASES
        bcc @sig
        jmp final
@sig:   inc fase
        jmp fase_ini
@r:     rts

; GAME OVER: récord, aviso en el marcador y vuelta al título
gover:  lda gtm
        bne @w
        ; récord
        lda score
        cmp hisc
        bcc @msg
        bne @new
        lda score+1
        cmp hisc+1
        bcc @msg
        bne @new
        lda score+2
        cmp hisc+2
        bcc @msg
@new:   lda score
        sta hisc
        lda score+1
        sta hisc+1
        lda score+2
        sta hisc+2
@msg:   jsr drawhud
        ldx #0
@m:     lda MSGGO,x
        beq @w
        sec
        sbc #32
        sta HUD+15,x
        inx
        bne @m
@w:     inc gtm
        lda gtm
        cmp #240
        bne @r
        jmp titulo
@r:     jmp mainlp
MSGGO:  .byte "  GAME OVER  ",0
MSGJF:  .byte $2A,$25,$26,$25,0   ; JEFE
MSGIV:  .byte $29,$2E,$36,$25,$2E,$23,$29,$22,$2C,$25,0,0,0   ; INVENCIBLE

; ---------------------------------------------------------------
; SONIDO (en la VBI, después de la música): todos los efectos van al canal 4 (el de la batería)
;   prioridad: avisos > explosiones > disparos; los canales 1-3 son siempre de la música
sound:  lda sfx3
        beq @n3
        dec sfx3
        lda sfx3
        asl a
        asl a
        asl a
        sta AUDF4
        lda #$A9
        sta AUDC4
        jmp @s1
@n3:    lda sfx2
        beq @n2
        dec sfx2
        lsr a
        lsr a
        lsr a
        clc                 ; explosión: volumen 4-14, por encima de la música
        adc #4
        ora #$80
        sta AUDC4
        lda RANDOM
        and #$1F
        adc #$40
        sta AUDF4
        jmp @s1
@n2:    lda sfx1
        beq @n1
        ldy mdt             ; la batería manda: mientras suena un golpe, el disparo calla
        bne @s1
        cmp #5
        bcs @lg
        tay                 ; disparo: chasquido de ruido (sin tono: no choca con la música)
        lda SHF,y
        sta AUDF4
        lda SHV,y
        sta AUDC4
        jmp @s1
@lg:    asl a               ; sonidos largos (recuento del final)
        asl a
        adc #$10
        sta AUDF4
        lda #$AA
        sta AUDC4
        jmp @s1
@n1:    lda mplay
        bne @r
        sta AUDC4
        rts
@s1:    lda sfx1            ; el disparo se consume aunque lo tape otro efecto
        beq @r
        dec sfx1
@r:     rts
SHF:    .byte 0,9,6,3,1         ; disparo: el ruido se oscurece al apagarse...
SHV:    .byte 0,$82,$84,$86,$88 ; ...y baja de volumen (ruido blanco, 8-6-4-2)

; ---------------------------------------------------------------
; MÚSICA · tres voces: bajo 16 bits (canales 1+2, 1,79 MHz), melodía (canal 3), batería (canal 4)
; compás = 3 patrones de 16 filas (melodía, bajo, batería); fila: 0 sigue, 1 calla, n>=2 nota n-2
musstart:                   ; A = tema
        tax
        lda #0
        sta mplay
        stx msong
        lda MU_TLO,x
        sta mbar
        lda MU_THI,x
        sta mbar+1
        lda #0
        sta mrow
        sta mbarn
        sta malt
        sta mtick
        sta mdt
        sta AUDC1
        sta AUDC2
        sta AUDC3
        lda #MU_LSUS+1      ; voces calladas hasta su primera nota
        sta mle
        lda #MU_BSUS+1
        sta mbe
        lda #$50            ; canal 1 a 1,79 MHz y unido al 2
        sta AUDCTL
        lda #1
        sta mplay
        rts

musstop:
        lda #0
        sta mplay
        sta mdt
        sta AUDC1
        sta AUDC2
        sta AUDC3
        sta AUDC4
        sta AUDCTL
        rts

; Y = voz -> A = byte de la fila actual (Z si 0)
mrd:    lda (mbar),y
        tax
        lda MU_PLO,x
        sta mpp
        lda MU_PHI,x
        sta mpp+1
        ldy mrow
        lda (mpp),y
        rts

mus:    lda mplay
        bne @go
        rts
@go:    dec mtick
        bmi @row
        jmp mupd
@row:   ldx msong
        lda malt
        eor #1
        sta malt
        beq @s0
        lda MU_SPD1,x
        jmp @s1
@s0:    lda MU_SPD0,x
@s1:    sta mtick
        ldy #0              ; melodía
        jsr mrd
        beq @b
        cmp #1
        bne @ln
        lda #MU_LSUS+1
        sta mle
        bne @b
@ln:    sec
        sbc #2
        sta mln
        lda #0
        sta mle
@b:     ldy #1              ; bajo
        jsr mrd
        beq @d
        cmp #1
        bne @bn
        lda #MU_BSUS+1
        sta mbe
        bne @d
@bn:    sec
        sbc #2
        sta mbn
        lda #0
        sta mbe
@d:     ldy #2              ; batería
        jsr mrd
        beq @adv
        sta mdt
        tax
        lda MU_DF-2,x
        sta mdf
        lda #0
        sta mde
@adv:   inc mrow
        lda mrow
        cmp #16
        bne mupd
        lda #0
        sta mrow
        lda mbar
        clc
        adc #3
        sta mbar
        bcc @c
        inc mbar+1
@c:     inc mbarn
        ldx msong
        lda mbarn
        cmp MU_LEN,x
        bne mupd
        lda MU_LOOP,x
        sta mbarn
        sta mt
        asl a
        adc mt
        adc MU_TLO,x
        sta mbar
        lda MU_THI,x
        adc #0
        sta mbar+1

mupd:   ldx mle             ; melodía -> canal 3
        cpx #MU_LSUS+1
        bcs @l0
        lda MU_LENV,x
        cpx #MU_LSUS
        bcs @l1
        inc mle
@l1:    ora #$A0
        sta AUDC3
        ldx mln
        lda MU_LEAD,x
        sta AUDF3
        jmp @ba
@l0:    lda #0
        sta AUDC3
@ba:    ldx mbe             ; bajo -> canales 1+2
        cpx #MU_BSUS+1
        bcs @b0
        lda MU_BENV,x
        cpx #MU_BSUS
        bcs @b1
        inc mbe
@b1:    ora #$A0
        sta AUDC2
        ldx mbn
        lda MU_BLO,x
        sta AUDF1
        lda MU_BHI,x
        sta AUDF2
        jmp @dr
@b0:    lda #0
        sta AUDC2
@dr:    lda #0
        sta AUDC1
        ldx mdt             ; batería -> canal 4 (el sonido la pisa si hay efecto)
        beq @r
        lda MU_DOFS-2,x
        clc
        adc mde
        tay
        lda MU_DENV,y
        bne @d1
        sta mdt
        sta AUDC4
        rts
@d1:    ora MU_DCTL-2,x
        sta AUDC4
        lda mdf
        sta AUDF4
        clc
        adc MU_DSL-2,x
        sta mdf
        inc mde
@r:     rts

        .include "musdata.s"

silencio:
        jsr musstop
        lda #0
        sta sfx1
        sta sfx2
        sta sfx3
        sta AUDC1
        sta AUDC2
        sta AUDC3
        sta AUDC4
        sta AUDCTL
        lda #3
        sta SKCTL
        rts

        .segment "INITSEG"
; se ejecuta nada más cargarse (INITAD): BASIC fuera para poder cargar datos en $B200
basoff: lda PORTB
        ora #$02
        sta PORTB
        rts
        .segment "CODE"
        .include "data.s"
        .include "data_hi.s"
        .segment "CODE"
        .include "chars.s"
