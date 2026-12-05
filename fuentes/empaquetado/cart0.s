; Vórtice Cero · banco 0 del cartucho: copia el cargador a $0700 y lo lanza
        .org $A000
inicio: ldx #0
@c:     lda stub,x
        sta $0700,x
        lda stub+256,x
        sta $0800,x
        inx
        bne @c
        jmp $0700
nada:   rts
stub:   .incbin "/tmp/stub.bin"
        .res $BFFA - *, $FF
        .word inicio        ; CARTCS
        .byte 0             ; hay cartucho
        .byte $04           ; arrancar el cartucho, sin disco
        .word nada          ; CARTAD
