; Keep all eight background palettes available for the film.
cp.ui.init:
  php
  rep #$31

  sep #$20
  ; core.oam.clearAll fills the upload flag with the same byte as the
  ; entries. Don't let core.oam.play wipe our persistent layout on tick 1.
  stz.w GLOBAL.oamUploadFlag
  stz.w GLOBAL.oamClearFlag
  lda #OBJSEL_BASE_C000 | OBJSEL_SPRITES_8X8_16X16
  sta.w ObjSel
  lda.w MainScreen
  ora #T_OBJ_ENABLE
  sta.w MainScreen

  ; Both MSU pattern tables end before $c000. Upload the tile atlas and
  ; six color variants using the same forced-blank DMA queue as the video.
  tsx
  lda #DMA_TRANSFER.VRAM
  pha
  pea cp.ui.tiles
  lda #:cp.ui.tiles
  pha
  pea $c000
  pea cp.ui.tiles.end-cp.ui.tiles
  jsr core.dma.registerTransfer
  txs

  lda #DMA_TRANSFER.CGRAM
  pha
  pea cp.ui.colors
  lda #:cp.ui.colors
  pha
  pea $0100
  pea cp.ui.colors.end-cp.ui.colors
  jsr core.dma.registerTransfer
  txs

  ; Initialize all 128 Y positions and both size/X bits per OBJ. Subsequent
  ; frames change the low table only, leaving unused objects off screen.
  lda #DMA_TRANSFER.OAM
  pha
  pea cp.ui.oam
  lda #:cp.ui.oam
  pha
  pea 0
  pea 544
  jsr core.dma.registerTransfer
  txs
  plp
  rts

; Bank 14 holds two-byte tile/attribute pairs. Prepare exactly 30 OBJs
; on each of two scanlines, leaving the picture itself unobstructed.
cp.ui.draw:
  php
  rep #$31
  lda.w cpDirty
  bne +
  plp
  rts
+ jsr cp.ui.rows
  ldy #0
  ldx.w cpTop
  jsr cp.ui.line
  ldx.w cpBottom
  jsr cp.ui.line
  lda.w cpPaused
  bne cp.ui.upload
  lda.w cpState
  cmp #2
  bne cp.ui.upload
  lda.w cpLives
  cmp #3
  beq cp.ui.upload
  lda #$3a7e
  sta.w GLOBAL.oamBuffer&$ffff+118
  ldx.w cpLives
  cpx #1
  bne cp.ui.upload
  sta.w GLOBAL.oamBuffer&$ffff+114
cp.ui.upload:
  sep #$20
  tsx
  lda #DMA_TRANSFER.OAM
  pha
  pea GLOBAL.oamBuffer
  lda #RAM
  pha
  pea 0
  pea 240
  jsr core.dma.registerTransfer
  txs
  bcc +
  stz.w cpDirty
+ plp
  rts

cp.ui.line:
  .ACCU 16
  lda #30
  sta.w cpTemp
- phx
  tyx
  lda.l cp.ui.oam,x
  sta.w GLOBAL.oamBuffer&$ffff,y
  plx
  lda.l cpData,x
  sta.w GLOBAL.oamBuffer&$ffff+2,y
  inx
  inx
  iny
  iny
  iny
  iny
  dec.w cpTemp
  bne -
  rts

cp.ui.rows:
  lda.w cpPaused
  beq +
  lda #TQ.PAUSE
  ldx #TQ.RETURN
  bra cp.ui.set
+ lda.w cpState
  asl a
  tax
  jmp (cp.ui.states,x)
cp.ui.states:
  .dw cp.ui.intro,cp.ui.title,cp.ui.movie,cp.ui.choose
  .dw cp.ui.bag,cp.ui.hint,cp.ui.continue,cp.ui.win
cp.ui.title:
  lda.w cpResume
  beq cp.ui.intro
  lda #TQ.LOGO
  ldx #TQ.NEW
  ldy.w cpCursor
  beq cp.ui.set
  ldx #TQ.RESUME
  bra cp.ui.set
cp.ui.intro:
  lda #TQ.LOGO
  ldx #TQ.ATTRACT
  bra cp.ui.set
cp.ui.win:
  lda #TQ.DONE
  ldx #TQ.TITLE
  bra cp.ui.set
cp.ui.continue:
  lda #TQ.CONT
  ldx #TQ.DECIDE
  bra cp.ui.set
cp.ui.hint:
  ldx.w cpRow
  lda.l cpData+62,x
  tax
  lda #TQ.HINT
cp.ui.set:
  sta.w cpTop
  stx.w cpBottom
  rts
cp.ui.movie:
  ldx.w cpRow
  lda.l cpData+52,x
  sta.w cpTop
  lda.w cpFlash
  beq +
  ldx #TQ.BONUS
  lda.w cpHint
  beq cp.ui.bottom
  ldx #TQ.LOSS
  bra cp.ui.bottom
+ ldx #TQ.PLAY
cp.ui.bottom:
  stx.w cpBottom
  rts
cp.ui.bag:
  lda.w cpMagic
  asl a
  tax
  lda.l cpData+TQ.MAGIC,x
  tax
  lda #TQ.BAG
  ldy.w cpFlash
  beq cp.ui.set
  lda #TQ.WRONG
  bra cp.ui.set
cp.ui.choose:
  ldx.w cpRoom
  cpx #TQ.ID.DOORS
  bne +
  lda.w cpTimer
  asl a
  tax
  lda.l cpData+TQ.TRIAL,x
  bra cp.ui.options
+
  lda.w cpFlash
  beq +
  lda #TQ.EMPTY
  bra cp.ui.options
+ ldx.w cpRow
  lda.l cpData+6,x
  beq cp.ui.normal
  bit.w cpItems
  bne cp.ui.normal
  ldx #0
- lsr a
  bcs +
  inx
  inx
  bra -
+ lda.l cpData+TQ.PICK,x
  bra cp.ui.options
cp.ui.normal:
  lda #TQ.EXPLORE
cp.ui.options:
  sta.w cpTop
  ldx.w cpRow
  lda.l cpData+10,x
  bne +
  ldx #TQ.PUZZLE
  bra cp.ui.bottom
+ lda.w cpCursor
  asl a
  clc
  adc.w cpRow
  tax
  lda.l cpData+54,x
  sta.w cpBottom
  rts
.ACCU 16
.INDEX 16
