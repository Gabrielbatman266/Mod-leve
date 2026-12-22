    .section .rodata
    .global menu_dex
    .global menu_dex_end
    .balign 16
menu_dex:
    .incbin "build/dex/classes.dex"
menu_dex_end:
    .byte 0

    .global packs_zip
    .hidden packs_zip
    .global packs_zip_end
    .hidden packs_zip_end
    .balign 16
packs_zip:
    .incbin "build/packs.zip"
packs_zip_end:

    .section .note.GNU-stack,"",%progbits
