; Vórtice Cero · intérprete de XEX común al disco y al cartucho.
; Necesita: gb (siguiente byte -> A, decrementa rem), wr (escribe A en (pt)), rem (bytes que quedan).
; Ejecuta los INITAD de cada bloque y al final salta a RUNAD.
INITAD  = $02E2
RUNAD   = $02E0
parse:  jsr gb              ; $FF $FF
        jsr gb
@seg:   lda rem
        ora rem+1
        beq @run
        jsr gb
        sta pt
        jsr gb
        sta pt+1
        and pt
        cmp #$FF
        beq @seg            ; otra cabecera $FFFF
        jsr gb
        sta en
        jsr gb
        sta en+1
        lda #<nada
        sta INITAD
        lda #>nada
        sta INITAD+1
@cp:    jsr gb
        jsr wr
        lda pt
        cmp en
        bne @in
        lda pt+1
        cmp en+1
        beq @dn
@in:    inc pt
        bne @cp
        inc pt+1
        jmp @cp
@dn:    jsr @ini
        jmp @seg
@ini:   jmp (INITAD)
@run:   jmp fin
nada:   rts
