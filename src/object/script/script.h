.include "src/config/config.inc"

;defines

.def NumOfHashptr 9




.struct vars
  _tmp ds 16
  currPC	dw	;current exec address in script
  buffFlags db	;flags.
  buffBank db		;bank. unused, just for convenience
  buffA	dw
  buffX	dw
  buffY	dw
  buffStack dw	;used to check for stack trashes
.endst

;zp-vars
.enum 0
  iterator INSTANCEOF iteratorStruct
  script INSTANCEOF scriptStruct
  this INSTANCEOF vars
  hashPtr INSTANCEOF oopObjHash NumOfHashptr
  zpLen ds 0
.ende

.def objBrightness hashPtr+12
.def irq.buffer.x this._tmp
.def irq.buffer.y this._tmp+2


;object class static flags, default properties and zero page
.define CLASS.FLAGS OBJECT.FLAGS.Present
.define CLASS.PROPERTIES OBJECT.PROPERTIES.isScript
.define CLASS.ZP_LENGTH zpLen


.base BSL
.bank 0 slot 0


.ramsection "Thayer's Quest game state" bank 0 slot 1
cpBegin ds 0
cpState dw
; Two contiguous five-word records, matching the current SRAM format.
cpRoom dw
cpCheckpoint dw
cpItems dw
cpLives dw
cpSpent dw
cpUndoRoom dw
cpUndoCheckpoint dw
cpUndoItems dw
cpUndoLives dw
cpUndoSpent dw
cpEmpty dw
cpRow dw
cpClock dw
cpButtons dw
cpPaused dw
cpCursor dw
cpMagic dw
cpPrevious dw
cpTop dw
cpBottom dw
cpDirty dw
cpHint dw
cpFlash dw
cpTicks dw
cpResume dw
cpSeconds dw
cpTemp dw
cpTimer dw
cpPending dw
cpRows dw
cpTake dw
cpPanel dw
cpAnim dw
cpVram dw
cpSource dw
cpBank dw
cpRowIndex dw
cpPage dw
cpCount dw
cpList ds 32
cpEndVars ds 0
.ends

.section "scripts"
.accu 16
.index 16

.include "src/main.script"
.include "src/none.script"


.ends
