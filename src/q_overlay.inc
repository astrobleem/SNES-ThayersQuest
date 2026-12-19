; Menu assets live in OBJ VRAM at $e000-$ffff. The movie's two BG
; pages and all 128 BG colors stay intact. Called under cp.ui.draw's PHP.
.ACCU 16
.INDEX 16
q.ui.idle:
  lda.w cpState
  cmp #3
  beq +
  cmp #4
  bne q.ui.done
+ lda.w cpPaused
  bne q.ui.done
  inc.w cpAnim
  lda.w cpAnim
  and #7
  bne q.ui.done
  jsr q.ui.bob
  ; Only the sword (OBJ 60, OAM word 120) moves between inputs.
  sep #$20
  tsx
  lda #DMA_TRANSFER.OAM
  pha
  pea GLOBAL.oamBuffer&$ffff+240
  lda #RAM
  pha
  pea 120
  pea 4
  jsr core.dma.registerTransfer
  txs
q.ui.done:
  plp
  rts

.ACCU 16
q.ui.bob:
  lda.w cpAnim
  lsr a
  lsr a
  lsr a
  and #3
  tax
  sep #$20
  lda.l q.ui.bobX,x
  sta.w GLOBAL.oamBuffer&$ffff+240
  rep #$20
  rts
q.ui.bobX:
  .db 40,41,42,41

q.ui.draw:
  lda #$e000
  sta.w cpVram
  lda.w cpState
  cmp #4
  bne +
  jmp q.ui.pack
+ cmp #5
  bne +
  jmp q.ui.hint
+
  ; cpRow = room * 64, menu records are two 16-byte views per room.
  lda.w cpRow
  lsr a
  ldx.w cpTake
  beq +
  ora #16
+ sta.w cpRowIndex
  cmp.w cpPanel
  beq q.ui.highlight
  sta.w cpPanel
  tax
  lda.l qMenuRecords+6,x
  tax
  jsr q.ui.layout
  ldx.w cpRowIndex
  lda.l qMenuRecords+4,x
  tay
  lda.l qMenuRecords+2,x
  sta.w cpBank
  lda.l qMenuRecords,x
  jsr q.ui.tiles
q.ui.highlight:
  lda.w cpCursor
  asl a
  asl a
  asl a
  asl a
  asl a
  clc
  adc #qMenuBars
  sta.w cpSource
  sep #$20
  tsx
  lda #DMA_TRANSFER.CGRAM
  pha
  rep #$20
  lda.w cpSource
  pha
  sep #$20
  lda #:qMenuBars
  pha
  pea $01c0
  pea 32
  jsr core.dma.registerTransfer
  txs
  rep #$20
  bcs +
  jmp q.ui.retry
+ lda.w cpRoom
  cmp #TQ.ID.DOORS
  bne +
  lda.w cpTimer
  ora #$3030
  sta.w GLOBAL.oamBuffer&$ffff+206
+ lda.w cpRowIndex
  clc
  adc.w cpCursor
  tax
  lda.l qMenuRecords+8,x
  jmp q.ui.sword

; A framed hint uses one 24-character strip. Its frame is shared by
; every scene and uses the remaining large sprites, including the header.
q.ui.hint:
  lda #5
  sta.w cpPanel
  ldx #512
  jsr q.ui.layout
  lda.w cpEmpty
  beq +
  ldx #:qEmptyTip
  stx.w cpBank
  lda #qEmptyTip
  bra q.ui.message
+ lda.w cpRoom
  cmp #TQ.ID.W_ROCK
  bne q.ui.normalHint
  ldx.w cpUndoRoom
  beq q.ui.normalHint
  ldx #:qUndoTip
  stx.w cpBank
  lda #qUndoTip
  bra q.ui.message
q.ui.normalHint:
  asl a
  asl a
  tax
  lda.l qMenuHints+2,x
  sta.w cpBank
  lda.l qMenuHints,x
q.ui.message:
  ldy #768
  jsr q.ui.tiles
  lda #$e400
  sta.w cpVram
  ldx #:qHintFrame
  stx.w cpBank
  lda #qHintFrame
  ldy #3072
  jsr q.ui.tiles
  jmp q.ui.lives

; Build a compact list of owned items. Entries are byte offsets in the
; item atlas. Offset 0 is a blank row. Each selected variant follows
; the ordinary row by 1024 bytes. Keep cpMagic as the actual item ID.
q.ui.pack:
  lda #4
  sta.w cpPanel
  ldx #0
  jsr q.ui.layout
  ldx #:qMenuHeads
  stx.w cpBank
  lda #qMenuHeads
  ldx.w cpFlash
  beq +
  clc
  adc #2048
+ ldy #2048
  jsr q.ui.tiles
  ldx #0
  ldy #0
  lda #2048
  sta.w cpTemp
q.ui.scan:
  lda.l q.bits,x
  bit.w cpItems
  beq q.ui.next
  lda.w cpTemp
  sta.w cpList,y
  txa
  lsr a
  cmp.w cpMagic
  bne +
  sty.w cpRowIndex
  lda.w cpTemp
  ora #1024
  sta.w cpList,y
+ iny
  iny
q.ui.next:
  lda.w cpTemp
  clc
  adc #2048
  sta.w cpTemp
  inx
  inx
  cpx #32
  bcc q.ui.scan
  sty.w cpCount
  tya
  dec a
  lsr a
  lsr a
  lsr a
  clc
  adc #$3031
  sta.w GLOBAL.oamBuffer&$ffff+10
  lda.w cpRowIndex
  and #$fff8
  sta.w cpPage
  lsr a
  lsr a
  lsr a
  clc
  adc #$3031
  sta.w GLOBAL.oamBuffer&$ffff+2
  lda #$e800
  sta.w cpVram
  ldx #:qMenuItems
  stx.w cpBank
q.ui.row:
  ldx.w cpPage
  lda #0
  cpx.w cpCount
  bcs +
  lda.w cpList,x
+ clc
  adc #qMenuItems
  ldy #1024
  jsr q.ui.tiles
  inc.w cpPage
  inc.w cpPage
  lda.w cpVram
  clc
  adc #1024
  sta.w cpVram
  cmp #$f800
  bcc q.ui.row
  lda.w cpRowIndex
  and #6
  asl a
  asl a
  asl a
  clc
  adc #103
q.ui.sword:
  sep #$20
  sta.w GLOBAL.oamBuffer&$ffff+241
  rep #$20
  lda #$3ee0
  sta.w GLOBAL.oamBuffer&$ffff+242
  jsr q.ui.bob
q.ui.lives:
  lda.w cpLives
  cmp #3
  beq q.ui.present
  lda #$3a7e
  sta.w GLOBAL.oamBuffer&$ffff+202
  ldx.w cpLives
  cpx #1
  bne q.ui.present
  sta.w GLOBAL.oamBuffer&$ffff+198
q.ui.present:
  sep #$20
  tsx
  lda #DMA_TRANSFER.OAM
  pha
  pea GLOBAL.oamBuffer
  lda #RAM
  pha
  pea 0
  pea 512
  jsr core.dma.registerTransfer
  txs
  rep #$20
  bcc q.ui.retry
  stz.w cpDirty
  plp
  rts
q.ui.retry:
  stz.w cpPanel
  plp
  rts

q.ui.layout:
  ldy #0
- lda.l qMenuLayouts,x
  sta.w GLOBAL.oamBuffer&$ffff,y
  inx
  inx
  iny
  iny
  cpy #512
  bcc -
  rts

; A = source offset, cpBank = source bank, Y = bytes, cpVram = destination.
; On a full queue discard the return to the panel builder and redraw next tick.
q.ui.tiles:
  sta.w cpSource
  tsx
  sep #$20
  lda #DMA_TRANSFER.VRAM
  pha
  rep #$20
  lda.w cpSource
  pha
  sep #$20
  lda.w cpBank
  pha
  rep #$20
  lda.w cpVram
  pha
  phy
  jsr core.dma.registerTransfer
  txs
  bcs +
  pla
  bra q.ui.retry
+ rts
