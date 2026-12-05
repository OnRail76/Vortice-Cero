s=open('/home/claude/vcero/src/game.s').read()
def rep(a,b,n=1):
    global s
    assert a in s, a[:90]; s=s.replace(a,b,n)
for v in ["bx:      .res 4\n","bxf:     .res 4\n","by:      .res 4\n","bvx:     .res 4             ; velocidad x 8.8 con signo (byte alto en bvxh)\n","bvxh:    .res 4\n","bon:     .res 4\n","boy:     .res 4             ; y dibujada (para borrar)\n","sx:      .res 2\n","sy:      .res 2\n","son:     .res 2\n","soy:     .res 2\n"]:
    rep(v,"")
rep('        .segment "BSS"\n','''        .segment "BSS"
bx:      .res 4             ; balas enemigas: x (centro), y, velocidades 8.8
bxf:     .res 4
by:      .res 4
bvx:     .res 4
bvxh:    .res 4
bon:     .res 4
boy:     .res 4
sx:      .res 3             ; disparos: 0 y 1 normales; en abanico 0 izquierda, 1 derecha, 2 centro
sy:      .res 3
son:     .res 3
soy:     .res 3
sdx:     .res 3             ; deriva x por cuadro (abanico)
''')
rep("cr:      .res 1\n","cr:      .res 1\nmrow0:   .res 1\nptr2:    .res 2\nsprd:    .res 1\npw1:     .res 1\npw2:     .res 1\n")
rep("TYP_HP: .byte 0,4,6,3,4","TYP_HP: .byte 0,4,6,3,4,0")
rep("TYP_FR: .byte 0,SP_TORR4,SP_TANQ0,SP_ANDA0,SP_TANHR0","TYP_FR: .byte 0,SP_TORR4,SP_TANQ0,SP_ANDA0,SP_TANHR0,SP_TABLETA")
rep("TYP_DY: .byte 0,0,0,0,4 ","TYP_DY: .byte 0,0,0,0,4,0 ")
rep("TYP_PT: .byte 0,$01,$02,$01,$02","TYP_PT: .byte 0,$01,$02,$01,$02,$05")
rep("TYP_PT2:.byte 0,$00,$00,$50,$00","TYP_PT2:.byte 0,$00,$00,$50,$00,$00")
rep("""        lsr tmp
        ror a
        and #31
        sta toprow
        rts""","""        lsr tmp
        ror a
        sta mrow0           ; fila del mapa que se ve arriba
        and #31
        sta toprow
        rts""")
a=s.index("@save:  ; guardar los códigos del terreno de las 9 celdas"); b=s.index("@comp:  ldx slot9")
s=s[:a]+"""@save:  ; terreno de las 9 celdas, leído del MAPA (nunca de la pantalla: ahí puede haber otro enemigo)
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
"""+s[b:]
rep("""        inc cr
        lda cr
        cmp #3
        bne @r
        lda #0
        sta opl,x
        rts""","""        inc cr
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
        rts""")
rep("""        jsr decode
@sp:    ldy #0""","""        jsr decode
        lda tmp+3
        cmp pw1
        beq @pw
        cmp pw2
        bne @sp
@pw:    jsr spawn_pw
@sp:    ldy #0""")
rep("""; crea el enemigo de (enep) y avanza el puntero""","""; tableta de power-up en la fila tmp+3, x al azar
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
        and #$7F
        clc
        adc #10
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

; crea el enemigo de (enep) y avanza el puntero""")
rep("""@sd:    lda #1
        sta lmsdirty
        lda #X0+72          ; nave en el centro, abajo""","""@sd:    lda RANDOM          ; dos tabletas por fase, en filas al azar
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
        lda #X0+72          ; nave en el centro, abajo""")
rep("""        cpy #4
        beq *+5
        jmp @anda
        jmp @tanh""","""        cpy #4
        bne @n4
        jmp @tanh
@n4:    cpy #5
        beq @n5
        jmp @anda
@n5:    jmp @tab""")
rep("""@th2:   jsr tryfire
@draw:""","""@th2:   jsr tryfire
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
@draw:""")
rep("""        ldy otyp,x
        sed                 ; score = cifras 1-2, score+1 = 3-4, score+2 = 5-6""","""        ldy otyp,x
addpts: sed                 ; score = cifras 1-2, score+1 = 3-4, score+2 = 5-6""")
rep("""@o:     lda ost,y
        cmp #1
        bne @nx""","""@o:     lda ost,y
        cmp #1
        bne @nx
        lda otyp,y
        cmp #5
        beq @nx""")
a=s.index("@g:     lda shipx\n        clc\n        adc #7\n        sta sx,x"); b=s.index("@r:     rts\n\n; disparos: suben")
s=s[:a]+"""@g:     lda shipx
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
        lda #8
        sta sfx1
        rts
@sp3:   ; láser triple en abanico: una ráfaga de 3 a la vez
        lda son
        ora son+1
        ora son+2
        bne @r
        ldx #2
@s3:    lda shipx
        clc
        adc #7
        sta sx,x
        lda shipy
        sec
        sbc #6
        sta sy,x
        lda #1
        sta son,x
        lda SPDX,x
        sta sdx,x
        dex
        bpl @s3
        lda #6
        sta cool
        lda #10
        sta sfx1
"""+s[b:]
rep("""        lda cool
        bne @r
        ldx #0
        lda son
        beq @g""","""        lda cool
        bne @r
        lda sprd
        bne @sp3
        ldx #0
        lda son
        beq @g""")
rep("; disparos: suben 6 líneas por cuadro y chocan con los enemigos de tierra\nshots:  ldx #1","""SPDX:   .byte <-2,2,0       ; abanico: izquierda, derecha, centro
; disparos: suben 6 líneas por cuadro (y derivan en el abanico) y chocan con los enemigos de tierra
shots:  lda sprd            ; tiempo del láser triple
        beq @t0
        lda frame
        and #3
        bne @t0
        dec sprd
@t0:    ldx #2""")
rep("""        cmp #4
        bcc @off
        sta sy,x
        jsr shothit""","""        cmp #4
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
        jsr shothit""")
rep("""@shots: ; disparos: misiles 0 y 1 (8 líneas). Se borran sus bits y se repintan
        ldx #1""","""@shots: ; disparos: misiles 0, 1 y 2 (8 líneas). Se borran sus bits y se repintan
        ldx #2""")
rep("MNOT:   .byte $FC,$F3","MNOT:   .byte $FC,$F3,$CF")
open('/home/claude/vcero/src/game.s','w').write(s)
print('ok')
