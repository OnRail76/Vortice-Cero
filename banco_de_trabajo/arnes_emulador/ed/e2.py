s=open('/home/claude/vcero/src/game.s').read()
def rep(a,b,n=1):
    global s
    assert a in s, a[:100]; s=s.replace(a,b,n)
# --- tick lógico
rep("cr:      .res 1\n","cr:      .res 1\ntick:    .res 1\nrdc:     .res 1\nanyf:    .res 1\nsacc:    .res 1\nlas:     .res 1\nolh:     .res 1\n")
rep("""@play:  jsr input""","""@play:  inc tick
        lda #0
        sta rdc             ; composiciones de enemigos en esta vuelta
        jsr input""")
# --- scroll: 2 líneas cada 3 vueltas (40 líneas/s)
rep("""scroll: lda frame
        and #1
        bne @no
        lda camtop""","""scroll: lda sacc
        clc
        adc #171
        sta sacc
        bcc @no
        lda camtop""")
# --- objetos: empezar por un hueco distinto cada vuelta
rep("""objects:
        ldx #NSLOT-1
@l:     lda ost,x
        beq @n
        stx slot9
        jsr obj_one
        ldx slot9
@n:     dex
        bpl @l
        rts""","""objects:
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
        rts""")
# --- tanque vertical: 2 líneas cada 4 vueltas
rep("""        lda tmp+5
        cmp #90
        bcs @tq2
        lda frame
        and #1
        bne @tq2
        inc oyl,x
        bne @tq1
        inc oyh,x
@tq1:   lda frame""","""        lda tmp+5
        cmp #90
        bcs @tq2
        txa
        clc
        adc tick
        and #3
        bne @tq2
        lda oyl,x
        clc
        adc #2
        sta oyl,x
        bcc @tq1
        inc oyh,x
@tq1:   lda tick""")
# --- andador
rep("""@anda:  ; camina hacia la nave
        lda frame
        and #3""","""@anda:  ; camina hacia la nave
        txa
        clc
        adc tick
        and #3""")
rep("""@an1:   lda frame
        and #8""","""@an1:   lda tick
        and #8""")
# --- tanque horizontal: 2 px cada 4 vueltas
rep("""@tanh:  ; tanque por la calle: un píxel cada 2 cuadros; al salir del campo desaparece
        lda frame
        and #1
        bne @th2
        lda odir,x
        bne @thl
        inc ox,x
        lda ox,x
        cmp #149
        bcc @th1
        jmp @gone
@thl:   lda ox,x
        bne @thd
        jmp @gone
@thd:   dec ox,x
@th1:   lda frame""","""@tanh:  ; tanque por la calle: 2 píxeles cada 4 vueltas; al salir del campo desaparece
        txa
        clc
        adc tick
        and #3
        bne @th2
        lda odir,x
        bne @thl
        lda ox,x
        clc
        adc #2
        sta ox,x
        cmp #149
        bcc @th1
        jmp @gone
@thl:   lda ox,x
        cmp #2
        bcs @thd
        jmp @gone
@thd:   sec
        sbc #2
        sta ox,x
@th1:   lda tick""")
# --- torreta: giro con tick
rep("""@torr:  jsr aim8              ; dirección a la nave -> tmp+4
        txa                     ; gira un paso cada 8 cuadros (cada torreta en su momento)
        clc
        adc frame""","""@torr:  jsr aim8              ; dirección a la nave -> tmp+4
        txa                     ; gira un paso cada 8 vueltas (cada torreta en su momento)
        clc
        adc tick""")
# --- límite de composiciones por vuelta
rep("""@d:     jmp drawobj""","""@d:     lda rdc             ; como mucho 2 composiciones por vuelta: el resto, en la siguiente
        cmp #2
        bcs @skip
        inc rdc
        jmp drawobj
@skip:  rts""")
# --- celdas vacías: código del terreno directamente
rep("""        lda #0
        sta redf
        ldx #0
@p1:    txa""","""        lda #0
        sta redf
        sta anyf
        ldx #0
@p1:    txa""")
rep("""        lda (spt),y
        sta tmp
        lsr a
        and tmp
        and #$55
        ora redf
        sta redf
        jmp @nx1""","""        lda (spt),y
        sta tmp
        ora anyf
        sta anyf
        lda tmp
        lsr a
        and tmp
        and #$55
        ora redf
        sta redf
        jmp @nx1""")
rep("""        ; pasada 2: (terreno AND máscara) OR gráfico. Con LED, el terreno de valor 3 pasa a oscuro
        ldx #0""","""        lda anyf            ; celda sin nada del sprite: el carácter del terreno tal cual
        bne @hay
        lda tmp+3
        sta tmp+4
        lda #0
        sta redf
        jmp @wr
@hay:   ; pasada 2: (terreno AND máscara) OR gráfico. Con LED, el terreno de valor 3 pasa a oscuro
        ldx #0""")
rep("""        lda redf
        beq @nb7
        lda #$80
@nb7:   ora tmp+4""","""@wr:    lda redf
        beq @nb7
        lda #$80
@nb7:   ora tmp+4""")
# en la escritura se usa ldx slot9 antes: comprobar que @wr queda antes de eso
# --- balas más pequeñas (6 x 4)
for P in ('PM2','PM3'):
    rep(f"""        lda #$3C
        sta {P}+Y0,y
        sta {P}+Y0+5,y
        lda #$7E
        sta {P}+Y0+1,y
        sta {P}+Y0+4,y
        lda #$FF
        sta {P}+Y0+2,y
        sta {P}+Y0+3,y""",f"""        lda #$00
        sta {P}+Y0,y
        sta {P}+Y0+5,y
        lda #$38
        sta {P}+Y0+1,y
        sta {P}+Y0+4,y
        lda #$7C
        sta {P}+Y0+2,y
        sta {P}+Y0+3,y""")
# --- VECTOR LASER (sustituye al abanico)
a=s.index("@sp3:   ; láser triple en abanico"); b=s.index("@r:     rts\n\n")
s=s[:a]+"""@sp3:   ; VECTOR LASER: rayo continuo mientras se mantiene FIRE
        lda #1
        sta las
        lda #2
        sta sfx1
"""+s[b:]
rep("""        lda cool
        bne @r
        lda sprd
        bne @sp3""","""        lda #0
        sta las
        lda sprd
        beq @nl
        lda trig
        beq @sp3
@nl:    lda cool
        bne @r""")
# cool decrement occurs before; the 'trig' test for normal shots remains after @nl
rep("""shots:  lda sprd            ; tiempo del láser triple
        beq @t0
        lda frame
        and #3
        bne @t0
        dec sprd
@t0:    ldx #2""","""shots:  lda sprd            ; tiempo del VECTOR LASER
        beq @t0
        lda tick
        and #3
        bne @t0
        dec sprd
@t0:    lda las
        beq @t1
        jsr laserhit
@t1:    ldx #2""")
rep("; ¿el disparo X da a algún enemigo vivo?","""; VECTOR LASER: atraviesa todo lo que hay en su columna por encima de la nave; quita 1 cada 2 vueltas
laserhit:
        lda tick
        and #1
        bne @r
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

; ¿el disparo X da a algún enemigo vivo?""")
# dibujo del rayo con M0+M1
rep("""@shots: ; disparos: misiles 0, 1 y 2 (8 líneas). Se borran sus bits y se repintan
        ldx #2""","""@shots: ; VECTOR LASER: M0+M1 desde arriba hasta la nave (solo se tocan las líneas que cambian)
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
        lda frame           ; el rayo vibra de color
        and #2
        beq @lc
        lda #$0E
        bne @lc2
@lc:    lda #$9E
@lc2:   sta PCOLR1
        jmp @balls
@nolas: ldy olh             ; apagar el rayo
        beq @nl0
        lda #0
@lcl:   dey
        sta PMM+Y0,y
        bne @lcl
        sty olh
        lda #$98
        sta PCOLR1
@nl0:   ; disparos: misiles 0, 1 y 2 (8 líneas). Se borran sus bits y se repintan
        ldx #2""")
rep("""@sn:    dex
        bpl @s
        ; balas: bolas rosas""","""@sn:    dex
        bpl @s
@balls: ; balas: bolas rosas""")
open('/home/claude/vcero/src/game.s','w').write(s)
print('ok')
