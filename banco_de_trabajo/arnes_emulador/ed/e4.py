s=open('/home/claude/vcero/src/game.s').read()
def rep(a,b,n=1):
    global s
    assert a in s, a[:100]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
# ---- zp: fuera lix/anyf; punteros de la fase
rep("lix:     .res 8\n","")
rep("anyf:    .res 1\n","")
rep("cr:      .res 1\n","cr:      .res 1\npmap:    .res 2\nprlo:    .res 2\nprhi:    .res 2\npgv:     .res 2\ndst2:    .res 2\n")
rep('        .segment "BSS"\n','''        .segment "BSS"
fase:    .res 1             ; 1-5
ftm:     .res 1             ; vueltas que queda el nombre de la fase en el marcador
pnom:    .res 2
drow:    .res 1
gvb:     .res 1
rcode:   .res 1
rcnt:    .res 1
ry:      .res 1
''',1)
rep("RING     = $A000            ; 32 filas x 64 bytes","RING     = $A000            ; 32 filas x 64 bytes\nTRING    = $AB00            ; copia limpia del terreno: 32 filas x 40 (lo que hay debajo de los enemigos)")
rep("""LMSHI:  .repeat 32,i
        .byte >(RING+i*64)
        .endrep""","""LMSHI:  .repeat 32,i
        .byte >(RING+i*64)
        .endrep
TRLO:   .repeat 32,i
        .byte <(TRING+i*40)
        .endrep
TRHI:   .repeat 32,i
        .byte >(TRING+i*40)
        .endrep
CC24:   .byte 0,24,48""")
# ---- decode con RLE y copia limpia
a=s.index("; A = fila del mapa (0-255) -> su fila del anillo\ndecode:"); b=s.index("; ---------------------------------------------------------------\n; SCROLL")
s=s[:a]+"""; A = fila del mapa (0-255) -> su fila del anillo y de la copia limpia.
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

"""+s[b:]
# ---- guardar terreno: de la copia limpia
a=s.index("@save:  ; terreno de las 9 celdas, leído del MAPA"); b=s.index("@comp:  ldx slot9")
s=s[:a]+"""@save:  ; terreno de las 9 celdas, leído de la copia limpia (nunca de la pantalla: ahí puede haber otro enemigo)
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
"""+s[b:]
# ---- bosscol: de la copia limpia
a=s.index("bosscol:"); b=s.index("bossupd:")
s=s[:a]+"""bosscol:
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

"""+s[b:]
# ---- composición con bloques de 12 líneas
rep("""        lda cc
        asl a
        asl a
        adc #96
        tay""","""        lda cc
        asl a
        asl a
        adc #72
        tay""")
rep("""@p0:    lda #0
        sta lmin
        lda #15
        sec
        sbc sl0""","""@p0:    lda #0
        sta lmin
        lda #11
        sec
        sbc sl0""")
rep("""        lda cc              ; gpt = spt + cc*32 + sl0 (sl0 con signo)
        asl a
        asl a
        asl a
        asl a
        asl a
        clc
        adc spt""","""        ldy cc              ; gpt = spt + cc*24 + sl0 (sl0 con signo)
        lda CC24,y
        clc
        adc spt""")
rep("""@g2:    lda gpt             ; mpt = gpt + 16
        clc
        adc #16""","""@g2:    lda gpt             ; mpt = gpt + 12
        clc
        adc #12""")
# tableta alineada a carácter
rep("""        lda RANDOM
        and #$7F
        clc
        adc #10
        sta ox,x
        lda #5
        sta otyp,x""","""        lda RANDOM
        and #$7C
        clc
        adc #12
        sta ox,x
        lda #5
        sta otyp,x""")
# ---- fase_ini con la tabla de fases
rep("""        ldx #4
@c:     lda F1_COL,x
        sta pcol,x
        dex
        bpl @c
        lda pcol
        sta pcolsav""","""        ; punteros de la fase (FASE_TAB: COL, GV, CH, RLO, RHI, MAPA, ENE, NOM)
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
        lda #150
        sta ftm""")
rep("""        ; lista de enemigos: saltar los que ya quedaron por debajo
        lda #<F1_ENE
        sta enep
        lda #>F1_ENE
        sta enep+1
        lda tmp+2""","""        ; lista de enemigos: saltar los que ya quedaron por debajo
        lda tmp+2""")
# partida: fase 1
rep("""        lda #3
        sta lives
        lda #0
        sta trigp
        jsr fase_ini""","""        lda #3
        sta lives
        lda #0
        sta trigp
        lda #1
        sta fase
        jsr fase_ini""")
# fin de fase: siguiente o final
rep("""        jmp final           ; (cuando estén las 5 fases: siguiente fase o final)""","""        lda fase
        cmp #NFASES
        bcc @sig
        jmp final
@sig:   inc fase
        jmp fase_ini""")
# nombre de la fase en el marcador
rep("""        lda gstate
        cmp #5
        bne @nbb""","""        lda ftm             ; nombre de la fase al empezar
        beq @nft
        ldy #21
@fn:    lda (pnom),y
        sta HUD+9,y
        dey
        bpl @fn
        rts
@nft:   lda gstate
        cmp #5
        bne @nbb""")
rep("""@play:  inc tick""","""@play:  lda ftm
        beq @pf
        dec ftm
        bne @pf
        lda #1
        sta hudd
@pf:    inc tick""")
open('/home/claude/vcero/src/game.s','w').write(s)
print('ok')
