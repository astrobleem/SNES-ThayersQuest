.include "src/config/config.inc"
.base BSL
.bank 14 slot 0
.org 0
; Adventure records, conditional branches and colored strings for both HUD lines.
.section "Thayer's Quest records" force
cpSignature:
  .db "TQPLAY01"
cpData:
  .incbin "build/q-records.bin"
.ends
