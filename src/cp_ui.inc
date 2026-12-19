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

  ; Both MSU pattern tables end before $c000. The HUD and static menu
  ; tiles share the first OBJ page and use six HUD and two menu palettes.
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
  jmp q.ui.idle
+ lda.w cpPaused
  bne cp.ui.hud
  lda.w cpState
  cmp #3
  bcc cp.ui.hud
  cmp #6
  bcs cp.ui.hud
  jmp q.ui.draw
cp.ui.hud:
  jsr cp.ui.rows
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
  ldy #240
  lda.w cpPanel
  beq cp.ui.commit
  ; Clear all large sprites once on leaving a panel. Subsequent movie
  ; frames retain the original small 240-byte HUD transfer.
  ldx #240
  lda #$ef00
- sta.w GLOBAL.oamBuffer&$ffff,x
  inx
  inx
  inx
  inx
  cpx #512
  bcc -
  ldy #512
cp.ui.commit:
  sep #$20
  tsx
  lda #DMA_TRANSFER.OAM
  pha
  pea GLOBAL.oamBuffer
  lda #RAM
  pha
  pea 0
  phy
  jsr core.dma.registerTransfer
  txs
  bcc +
  rep #$20
  stz.w cpDirty
  stz.w cpPanel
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
  ldx.w cpUndoRoom
  beq ++
  lda #TQ.UNDO
++ ldx #TQ.RETURN
  bra cp.ui.set
+ lda.w cpState
  asl a
  tax
  jmp (cp.ui.states,x)
cp.ui.states:
  .dw cp.ui.intro,cp.ui.title,cp.ui.movie,cp.ui.intro
  .dw cp.ui.intro,cp.ui.intro,cp.ui.continue,cp.ui.win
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
  lda.w cpUndoRoom
  beq cp.ui.bottom
  ldx #TQ.SPENT
cp.ui.bottom:
  stx.w cpBottom
  rts
.ACCU 16
.INDEX 16
.include "src/q_overlay.inc"
