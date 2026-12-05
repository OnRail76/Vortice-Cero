s=open('/home/claude/vcero/src/game.s').read()
def rep(a,b,n=1):
    global s
    assert a in s, a[:100]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
rep("TYP_HP: .byte 0,4,6,3,4,0","TYP_HP: .byte 0,4,6,3,4,0,1")
rep("TYP_FR: .byte 0,SP_TORR4,SP_TANQ0,SP_ANDA0,SP_TANHR0,SP_TABLETA","TYP_FR: .byte 0,SP_TORR4,SP_TANQ0,SP_ANDA0,SP_TANHR0,SP_TABLETA,SP_JET0")
rep("TYP_DY: .byte 0,0,0,0,4,0 ","TYP_DY: .byte 0,0,0,0,4,0,0 ")
rep("TYP_PT: .byte 0,$01,$02,$01,$02,$05","TYP_PT: .byte 0,$01,$02,$01,$02,$05,$01")
rep("TYP_PT2:.byte 0,$00,$00,$50,$00,$00","TYP_PT2:.byte 0,$00,$00,$50,$00,$00,$50")
rep("""@n4:    cpy #5
        beq @n5
        jmp @anda
@n5:    jmp @tab""","""@n4:    cpy #5
        beq @n5
        cpy #6
        beq @n6
        jmp @anda
@n5:    jmp @tab
@n6:    jmp @jet""")
rep("""@tab:   ; tableta: se recoge pasando por encima""","""@jet:   ; jet: en picado (2 líneas cada 2 vueltas), corrige hacia la nave cada 8 y dispara al pasar
        txa
        clc
        adc tick
        and #1
        bne @jf
        lda oyl,x
        clc
        adc #2
        sta oyl,x
        bcc @j1
        inc oyh,x
@j1:    lda ofr,x
        eor #1
        sta ofr,x
        txa
        clc
        adc tick
        and #7
        bne @jf
        lda tmp+5           ; solo mientras está por encima de la nave
        cmp shipy
        bcs @jf
        lda ox,x
        clc
        adc #X0+4
        sec
        sbc shipx
        sbc #8
        bcc @jr
        lda ox,x
        cmp #2
        bcc @jf
        dec ox,x
        dec ox,x
        jmp @jf
@jr:    lda ox,x
        cmp #147
        bcs @jf
        inc ox,x
        inc ox,x
@jf:    jsr tryfire
        jmp @draw
@tab:   ; tableta: se recoge pasando por encima""")
# ---- jefe genérico
rep('        .segment "BSS"\n','''        .segment "BSS"
BB7:     .res 72            ; jefe: bit 7 y núcleo de cada celda (copiados de BOSS_* o RODAS_*)
BCORE:   .res 72
cth:     .res 4             ; vida a la que se rompe cada núcleo
bfz:     .res 1             ; la fase acelera el fuego
''',1)
rep("BHP0     = 112\n","")
a=s.index("bossini:"); b=s.index("        lda #14\n        sta bcol")
s=s[:a]+"""bossini:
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
"""+s[b:]
rep("""        lda #BHP0
        sta bhp
""","")
s=s.replace("BOSS_B7,x","BB7,x").replace("BOSS_CORE,x","BCORE,x")
rep("CORETH: .byte BHP0/4, BHP0*3/4, BHP0/2, 0   ; núcleo 1, 2, 3 y 4 se rompen con esta vida","""JCH:    .word BOSS_CH,RODAS_CH
JB7:    .word BOSS_B7,RODAS_B7
JCO:    .word BOSS_CORE,RODAS_CORE
JHP:    .byte 112,132,152,172,200
JFZ:    .byte 0,6,12,18,20""")
rep("        cmp CORETH,x","        cmp cth,x")
s=s.replace("        cpx #BHP0/2\n","        cpx cth+2\n")
rep("        cmp #BHP0*2/3","        cmp cth+1")
# cadencia: restar bfz
rep("""        lda #45
@c0:    sta bf1""","""        lda #45
@c0:    sec
        sbc bfz
        sta bf1""")
rep("""        lda #70
@c1:    sta bf2""","""        lda #70
@c1:    sec
        sbc bfz
        sta bf2
        lda fase            ; RODAS II: ráfaga en abanico desde el ojo
        cmp #5
        bcc @spr
        jmp rodasburst
@spr:""")
rep("; bala dirigida a la nave desde fbx, fby (baja 2 líneas por cuadro)","""; RODAS II: 5 balas desde el ojo (derecha, abajo-derecha, abajo, abajo-izquierda, izquierda)
rodasburst:
        lda bx0
        clc
        adc #24
        sta fbx
        lda by0
        clc
        adc #26
        sta fby
        ldx #2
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

; bala dirigida a la nave desde fbx, fby (baja 2 líneas por cuadro)""")
open('/home/claude/vcero/src/game.s','w').write(s)
print('ok')
