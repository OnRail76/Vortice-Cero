; Vórtice Cero · disco autoarrancable (sin DOS): 3 sectores de arranque con un cargador de XEX;
; el XEX va tal cual a partir del sector 4.
DSKINV  = $E453
DUNIT   = $0301
DCOMND  = $0302
DBUFLO  = $0304
DAUX1   = $030A
SDMCTL  = $022F
DMACTL  = $D400
PORTB   = $D301
BASICF  = $03F8
BUF     = $0900
bp      = $C0
sct     = $C1
rem     = $C3
pt      = $C5
en      = $C7
        .org $0700
        .byte 0, 3
        .word $0700
        .word nada
        jmp boot
XLEN:   .word 0             ; longitud del XEX (la pone mkatr.py)
boot:   lda #0
        sta SDMCTL
        sta DMACTL
        lda PORTB           ; fuera el BASIC: el juego usa la RAM de $A000-$BFFF
        ora #2
        sta PORTB
        lda #1
        sta BASICF
        lda XLEN
        sta rem
        lda XLEN+1
        sta rem+1
        lda #4
        sta sct
        lda #0
        sta sct+1
        lda #128
        sta bp
        jmp parse
gb:     ldy bp
        bpl @h
        lda #1
        sta DUNIT
        lda #$52
        sta DCOMND
        lda #<BUF
        sta DBUFLO
        lda #>BUF
        sta DBUFLO+1
        lda sct
        sta DAUX1
        lda sct+1
        sta DAUX1+1
        jsr DSKINV
        inc sct
        bne @s
        inc sct+1
@s:     ldy #0
@h:     lda BUF,y
        iny
        sty bp
        pha
        lda rem
        bne @d
        dec rem+1
@d:     dec rem
        pla
        rts
wr:     ldy #0
        sta (pt),y
        rts
fin:    lda #$22
        sta SDMCTL
        jmp (RUNAD)
        .include "xexparse.inc"
