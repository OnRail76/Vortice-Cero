; Vórtice Cero · cartucho AtariMax 1 Mbit (CAR tipo 41, 16 bancos de 8 KB en $A000-$BFFF).
; Este cargador se copia a $0700 desde el banco 0 y lee el XEX guardado a partir del banco 1.
; Lo que va a $A000-$BFFF (bajo el cartucho) se deja en $0A00+ y se coloca al apagar el cartucho.
SDMCTL  = $022F
DMACTL  = $D400
PORTB   = $D301
NMIEN   = $D40E
TRIG3   = $D013
GINTLK  = $03FA
BASICF  = $03F8
TMP     = $0A00             ; destino - $A800 (los datos altos empiezan en $B200)
cp      = $C0
bank    = $C2
rem     = $C3
pt      = $C5
en      = $C7
tp      = $C9
        .org $0700
        jmp boot
XLEN:   .word 0             ; longitud del XEX (la pone mkcar.py)
boot:   lda #0
        sta SDMCTL
        sta DMACTL
        lda XLEN
        sta rem
        lda XLEN+1
        sta rem+1
        lda #0
        sta cp
        lda #$A0
        sta cp+1
        lda #1
        sta bank
        sta $D501
        jmp parse
gb:     ldy #0
        lda (cp),y
        inc cp
        bne @d
        inc cp+1
        ldy cp+1
        cpy #$C0
        bne @d
        ldy #$A0
        sty cp+1
        inc bank
        ldy bank
        sta $D500,y         ; (la escritura solo cambia de banco)
@d:     pha
        lda rem
        bne @r
        dec rem+1
@r:     dec rem
        pla
        rts
wr:     ldy pt+1
        cpy #$A0
        bcs @hi
        ldy #0
        sta (pt),y
        rts
@hi:    pha
        lda pt
        sta tp
        lda pt+1
        sec
        sbc #$A8
        sta tp+1
        pla
        ldy #0
        sta (tp),y
        rts
fin:    lda #0              ; fuera el cartucho (sin NMI: la VBI del SO vigila TRIG3)
        sta NMIEN
        sei
        sta $D510
        lda TRIG3
        sta GINTLK
        lda PORTB           ; y fuera el BASIC
        ora #2
        sta PORTB
        lda #1
        sta BASICF
        ldx #0              ; $0A00-$17FF -> $B200-$BFFF
@p:     lda TMP,x
@d1:    sta $B200,x
        inx
        bne @p
        inc @p+2
        inc @d1+2
        lda @d1+2
        cmp #$C0
        bne @p
        lda #$40
        sta NMIEN
        cli
        jmp (RUNAD)
        .include "xexparse.inc"
