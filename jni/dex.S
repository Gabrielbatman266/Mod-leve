    .section .rodata
    .global menu_dex
    .global menu_dex_end
    .balign 16
menu_dex:
    .incbin "build/dex/classes.dex"
menu_dex_end:
    .byte 0
    .section .note.GNU-stack,"",%progbits
