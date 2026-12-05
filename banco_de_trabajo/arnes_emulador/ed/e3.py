s=open('/home/claude/vcero/src/game.s').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1, a[:100]
    s=s.replace(a,b) if n==0 else s.replace(a,b,n)
# ---------- 6 balas
for v in ['bx:      .res 4','bxf:     .res 4','by:      .res 4','bvx:     .res 4','bvxh:    .res 4','bon:     .res 4','boy:     .res 4','byf:     .res 4','bvyl:    .res 4','bvyh:    .res 4','bpl_:    .res 4']:
    rep(v, v.replace('.res 4','.res 6'))
rep("        ldx #3\n@bp:    sta bpl_,x","        ldx #5\n@bp:    sta bpl_,x")
rep("        ldx #3\n@b:     lda #0\n        sta bon,x","        ldx #5\n@b:     lda #0\n        sta bon,x")
rep("        ldy #3\n@f:     lda bon,y","        ldy #5\n@f:     lda bon,y")
rep("        ldx #3\n@l:     lda bon,x","        ldx #5\n@l:     lda bon,x",0)
rep("        ldx #3\n        lda #0\n@b:     sta bon,x","        ldx #5\n        lda #0\n@b:     sta bon,x")
rep("        ldx #3              ; borrar las bolas del cuadro anterior","        ldx #5              ; borrar las bolas del cuadro anterior")
rep("""        and #3
        sta tmp+3
        lda #4
        sta tmp+2""","""        and #3
        sta tmp+3
        lda #6
        sta tmp+2""")
rep("""@bnx:   lda tmp+3
        clc
        adc #1
        and #3
        sta tmp+3""","""@bnx:   lda tmp+3
        clc
        adc #1
        cmp #6
        bcc @b6
        lda #0
@b6:    sta tmp+3""")
# ---------- variables del jefe
rep('        .segment "BSS"\n','''        .segment "BSS"
bcol:    .res 1             ; SUPERTANQUE: columna (caracteres), fila del anillo, dirección
brow:    .res 1
bdir:    .res 1
bhp:     .res 1
bmov:    .res 1
bf1:     .res 1
bf2:     .res 1
bf3:     .res 1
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
''',1)
# ---------- entrar en el jefe al final del scroll
rep("""        lda gstate
        cmp #1
        bne @no
        lda #3              ; final de la fase
        sta gstate
        lda #0
        sta gtm
        lda #2
        sta hudd
@no:    rts""","""        lda gstate
        cmp #1
        bne @no
        jmp bossini         ; final del recorrido: entra el SUPERTANQUE
@no:    rts""")
# ---------- bucle principal
rep("""        cmp #3
        beq @fin
        jmp gover""","""        cmp #3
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
        jmp @hud""")
# ---------- disparos contra el jefe
rep("""        cmp #X0+158
        bcs @off
        jsr shothit""","""        cmp #X0+158
        bcs @off
        jsr shothit
        lda gstate
        cmp #5
        bne @nbh
        jsr bossshot
@nbh:""")
rep("""laserhit:
        lda tick
        and #1
        bne @r""","""laserhit:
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
        cmp #44
        bcs @nb
        lda by0
        cmp shipy
        bcs @nb
        jsr bossdmg
@nb:""")
# ---------- marcador: barra del jefe
rep("""        lda cheat
        beq @nch""","""        lda gstate
        cmp #5
        bne @nbb
        ldx #3              ; JEFE + barra de vida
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
        beq @nch""")
rep('MSGGO:  .byte "  GAME OVER  ",0','MSGGO:  .byte "  GAME OVER  ",0\nMSGJF:  .byte $2A,$25,$26,$25   ; JEFE')
# ---------- destello del jefe en la VBI (LEDs en blanco)
rep("""@l0:    lda #$36
@l1:    sta pcol+4""","""@l0:    lda #$36
@l1:    ldx bflash
        beq @l2
        dec bflash
        lda #$0E
@l2:    sta pcol+4""")
# ---------- código del jefe
rep("; ---------------------------------------------------------------\n; SPRITES: se pintan al empezar el cuadro","""; ===============================================================
; SUPERTANQUE (jefe de las fases 1 a 4)
BHP0     = 112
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
        ldx #0              ; sus 60 caracteres a los huecos 56-115
@cp:    lda BOSS_CH,x
        sta CHARS+POOL*8,x
        lda BOSS_CH+240,x
        sta CHARS+POOL*8+240,x
        inx
        cpx #240
        bne @cp
        lda #15
        sta bcol
        lda toprow
        clc
        adc #2
        and #31
        sta brow
        lda #0
        sta bdir
        sta bflash
        lda #BHP0
        sta bhp
        lda #30
        sta bmov
        lda #90
        sta bf1
        lda #140
        sta bf2
        lda #200
        sta bf3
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
        ora BOSS_B7,x
        sta (ptr),y
        inx
        iny
        cpy #10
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
        pha
        tay
        lda LMSLO,y
        sta dst
        lda LMSHI,y
        sta dst+1
        pla
        sec
        sbc toprow
        and #31
        clc
        adc mrow0
        tay
        lda F1_MAPA,y
        tay
        lda F1_RLO,y
        sta ptr
        lda F1_RHI,y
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
        cpx #BHP0/2
        bcs @m0
        lda #12
@m0:    sta bmov
        lda bdir
        bne @ml
        lda bcol
        cmp #28
        bcc @mr
        inc bdir
        jmp @nm
@mr:    lda bcol
        jsr bosscol
        inc bcol
        jmp @mv
@ml:    lda bcol
        cmp #3
        bcs @mlg
        dec bdir
        jmp @nm
@mlg:   clc
        adc #9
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
        cpx #BHP0/2
        bcs @c0
        lda #45
@c0:    sta bf1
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
        adc #37
        sta fbx
        jsr fireaim
@f2:    ; abanico de 3 desde el núcleo de abajo
        dec bf2
        bne @f3
        lda #110
        ldx bhp
        cpx #BHP0/2
        bcs @c1
        lda #70
@c1:    sta bf2
        lda bx0
        clc
        adc #20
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
@f3:    ; misiles rápidos de los lanzadores (con menos de 2/3 de vida)
        lda bhp
        cmp #BHP0*2/3
        bcs @r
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
        adc #28
        sta fbx
        jsr fireb
@r:     rts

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
        cmp #42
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
        cmp CORETH,x
        bne @kn
        txa
        clc
        adc #1
        jsr bosscore
@kn:    dex
        bpl @k
        lda bhp
        bne @r
        lda #6              ; ¡destruido!
        sta gstate
        lda #0
        sta bdt
        ldx #5
@cb:    sta bon,x
        dex
        bpl @cb
@r:     rts
CORETH: .byte BHP0/4, BHP0*3/4, BHP0/2, 0   ; núcleo 1, 2, 3 y 4 se rompen con esta vida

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
@c:     lda BOSS_CORE,x
        cmp tmp+3
        bne @n
        txa                 ; código sin bit 7
        clc
        adc #POOL
        sta (ptr),y
        jsr burnch          ; y su dibujo: rojo -> oscuro
@n:     inx
        iny
        cpy #10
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
        and #63
        cmp #60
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
        bpl @e
        ldx #5              ; las franjas de la DLI con la x de cada explosión
@bh:    lda fwx
        sta B2,x
        lda fwx+1
        sta B3,x
        dex
        bpl @bh
        rts
@end:   ; chatarra: todo el casco a oscuro, sin rojo
        ldx #59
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
        cpy #10
        bne @c
        inc cr
        lda cr
        cmp #6
        bne @r
        rts

; ---------------------------------------------------------------
; SPRITES: se pintan al empezar el cuadro""")
# pcolsav: copia del fondo de la fase
rep("cr:      .res 1\n","cr:      .res 1\npcolsav: .res 1\n")
rep("""        ldx #4
@c:     lda F1_COL,x
        sta pcol,x
        dex
        bpl @c""","""        ldx #4
@c:     lda F1_COL,x
        sta pcol,x
        dex
        bpl @c
        lda pcol
        sta pcolsav""")
# fwclr usa X (0/1) e Y: ya existe
open('/home/claude/vcero/src/game.s','w').write(s)
print('ok')
