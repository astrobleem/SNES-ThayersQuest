; SRAM $30:6000. Legacy: signature, campaign ID, room, checkpoint, items,
; lives, checksum. Current: signature, campaign ID, two five-word records
; (room, checkpoint, held, lives, spent), checksum. Record 2 is empty
; unless Release was spent on an encounter before obtaining the crystal.
.def Q.SLOT_SIZE 10
.def Q.SAVE_SIZE 20
q.validate:
  stz.w cpResume
  lda.l $306000
  cmp #$5154
  bne q.invalid
  lda.l $306002
  cmp #TQ.SAVE_LEGACY
  beq q.validateOld
  cmp #TQ.SAVE
  bne q.invalid
  jsr q.currentSum
  cmp.l $306018
  bne q.invalid
  ldx #0
  jsr q.checkSpent
  bcc q.invalid
  lda.l $30600e
  beq q.validateCurrent
  cmp #TQ.ID.W_MIST
  beq +
  cmp #TQ.ID.W_GUARD
  bne q.invalid
+ lda.l $306012
  bit #TQ.BIT.RELEASE
  beq q.invalid
  lda.l $30600c
  bit #TQ.BIT.RELEASE
  beq q.invalid
  ldx #Q.SLOT_SIZE
  jsr q.checkSpent
  bcc q.invalid
  jsr q.checkRoom
  bcc q.invalid
  bra q.validateCurrent
q.validateOld:
  ldy #8
  jsr q.sum
  cmp.l $30600c
  bne q.invalid
q.validateCurrent:
  ldx #0
  jsr q.checkRoom
  bcc q.invalid
  inc.w cpResume
q.invalid:
  rts

q.checkSpent:
  lda.l $30600c,x
  and #$ffff-TQ.CONSUMABLES
  bne q.badSlot
  lda.l $30600c,x
  and.l $306008,x
  bne q.badSlot
  sec
  rts
q.checkRoom:
  lda.l $306004,x
  cmp #TQ.ID.DOORS
  bcc q.badSlot
  cmp #TQ.COUNT
  bcs q.badSlot
  lda.l $306006,x
  cmp #TQ.ID.DOORS
  bcc q.badSlot
  cmp #TQ.COUNT
  bcs q.badSlot
  lda.l $30600a,x
  beq q.badSlot
  cmp #4
  bcs q.badSlot
  sec
  rts
q.badSlot:
  clc
  rts

; Fold the last rotate carry into the new checksum as well.
q.currentSum:
  ldy #Q.SAVE_SIZE
  jsr q.sum
  bcc +
  eor #$ffff
+ rts

; Y is the payload size in bytes. Preserve the original rotate through
; carry between words so a previous ROM's checksum can still be verified.
q.sum:
  ldx #0
  lda.l $306002
  clc
- eor.l $306004,x
  dey
  dey
  beq +
  rol a
  inx
  inx
  bra -
+ rts
q.save:
  lda #0
  sta.l $306000
  lda #TQ.SAVE
  sta.l $306002
  ldx #Q.SAVE_SIZE-2
- lda.w cpRoom,x
  sta.l $306004,x
  dex
  dex
  bpl -
  jsr q.currentSum
  sta.l $306018
  lda #$5154
  sta.l $306000
  rts

q.load:
  lda.l $306002
  cmp #TQ.SAVE_LEGACY
  beq q.import
  ldx #Q.SAVE_SIZE-2
- lda.l $306004,x
  sta.w cpRoom,x
  dex
  dex
  bpl -
  rts

; Older saves recorded acquisitions only. Infer uses proved by the
; saved room, relics or checkpoint. Keep uncertain scrolls available.
q.import:
  jsr q.clearUndo
  ldx #6
- lda.l $306004,x
  sta.w cpRoom,x
  dex
  dex
  bpl -
  stz.w cpSpent
  lda.w cpItems
  bit #TQ.BIT.CRYSTAL
  beq +
  lda #TQ.BIT.RELEASE
  sta.w cpSpent
+ lda.w cpItems
  bit #TQ.BIT.MACE
  bne q.gaveStaff
  lda.w cpCheckpoint
  cmp #TQ.ID.W_HALL
  beq q.gaveStaff
  cmp #TQ.ID.W_ENTRANCE
  beq q.gaveStaff
  lda.w cpRoom
  cmp #TQ.ID.W_GIFT
  beq q.gaveStaff
  cmp #TQ.ID.W_DESERTED
  beq q.gaveStaff
  ; The castle chapters are contiguous from the Familiars to Lost.
  cmp #TQ.ID.W_GUARD
  bcc +
  cmp #TQ.ID.W_LOST+1
  bcc q.gaveStaff
+ cmp #TQ.ID.W_SEEN
  bne q.importSpell
  lda.w cpSpent
  ora #TQ.BIT.SEE
  sta.w cpSpent
  bra q.importSpell
q.gaveStaff:
  lda.w cpSpent
  ora #TQ.BIT.SEE | TQ.BIT.STAFF
  sta.w cpSpent
q.importSpell:
  lda.w cpRoom
  cmp #TQ.ID.W_HEAL
  beq +
  cmp #TQ.ID.I_DISTRACT
  bne ++
+ lda.w cpSpent
  ora #TQ.BIT.UNDERSTAND
  sta.w cpSpent
++ lda.w cpSpent
  and.w cpItems
  sta.w cpSpent
  eor.w cpItems
  sta.w cpItems
  ; The two early Release results identify the exact preceding choice.
  bit #TQ.BIT.RELEASE
  beq q.importDone
  lda.w cpRoom
  cmp #TQ.ID.W_ESCAPE
  beq +
  cmp #TQ.ID.W_SCROLLS
  bne q.importDone
  jsr q.remember
  lda #TQ.ID.W_GUARD
  bra ++
+ jsr q.remember
  lda #TQ.ID.W_MIST
++ sta.w cpUndoRoom
  lda.w cpItems
  eor #TQ.BIT.RELEASE
  sta.w cpItems
  lda.w cpSpent
  ora #TQ.BIT.RELEASE
  sta.w cpSpent
q.importDone:
  rts

; Rewind the whole decision, including lives and items gained since
; the mistake. Never award a second copy of Release in the same timeline.
q.remember:
  ldx #Q.SLOT_SIZE-2
- lda.w cpRoom,x
  sta.w cpUndoRoom,x
  dex
  dex
  bpl -
  rts
q.clearUndo:
  ldx #Q.SLOT_SIZE-2
- stz.w cpUndoRoom,x
  dex
  dex
  bpl -
  rts
q.undo:
  ldx #Q.SLOT_SIZE-2
- lda.w cpUndoRoom,x
  sta.w cpRoom,x
  dex
  dex
  bpl -
  jsr q.clearUndo
  stz.w cpMagic
  lda.w cpRoom
  jmp q.enter
