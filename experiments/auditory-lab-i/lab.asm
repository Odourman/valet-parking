 processor 6502
test=$80
mode=$81 ; 0 control / 1 illusion
clock=$82
selectOld=$83
fireOld=$84
startRow=$85
endRow=$86
flashColor=$87
p0=$88
p1=$8a
p2=$8c
p3=$8e
p4=$90
p5=$92
loBeat=$94
hiBeat=$95
tempo=$96
 org $f000
Boot
 sei
 cld
 ldx #$ff
 txs
 lda #0
Clear
 sta 0,x
 dex
 bne Clear
 lda #2
 sta $01
Frame
 lda #2
 sta $00
 sta $02
 sta $02
 sta $02
 lda #0
 sta $00
 lda #45
 sta $296
 jsr Update
 ldx test
 lda Start,x
 sta startRow
 clc
 adc #30
 sta endRow
 ; all arrays page-aligned; high bytes selected by mode.
 lda mode
 beq Control
 lda #>I0
 bne Ptr
Control
 lda #>C0
Ptr
 sta p0+1
 clc
 adc #1
 sta p1+1
 adc #1
 sta p2+1
 adc #1
 sta p3+1
 adc #1
 sta p4+1
 adc #1
 sta p5+1
 lda #$ae
 sta $08
 lda #0
 sta $09
 sta $0a
 sta $0d
 sta $0e
 sta $0f
 ldy startRow
WaitV
 lda $284
 bne WaitV
 sta $01
Row
 ldx #6
Repeat
 sta $02
 lda (p0),y
 sta $0d
 lda (p1),y
 sta $0e
 lda (p2),y
 sta $0f
 nop
 nop
 nop
 nop
 nop
 lda (p3),y
 sta $0d
 lda (p4),y
 sta $0e
 lda (p5),y
 sta $0f
 dex
 bne Repeat
 iny
 cpy endRow
 bne Row
 ; bottom twelve fixed raster lines: low contrast eight-CC marker,
 ; only FLASH test, one actual frame per event.
 ldx #4
MarkerGap
 sta $02
 lda #0
 sta $0d
 sta $0e
 sta $0f
 dex
 bne MarkerGap
 ldx #4
Marker
 sta $02
 lda #0
 sta $0d
 sta $0e
 lda #$80
 sta $0f
 lda flashColor
 sta $08
 ; PF2 is repeated at right edge unless cleared before that beam region.
 lda #0
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 nop
 sta $0f
 dex
 bne Marker
 ldx #4
Blank
 sta $02
 dex
 bne Blank
 sta $02
 lda #2
 sta $01
 lda #35
 sta $296
WaitO
 lda $284
 bne WaitO
 jmp Frame

Update
 ; input edges: SELECT next test, FIRE change mode
 lda $282
 and #2
 eor #2
 cmp selectOld
 beq SelectSame
 sta selectOld
 cmp #0
 beq SelectSame
 inc test
 lda test
 cmp #7
 bcc NextTest
 lda #0
 sta test
NextTest
 lda #$ff
 sta clock
 lda #0
 sta loBeat
 sta hiBeat
SelectSame
 lda $0c
 and #$80
 eor #$80
 cmp fireOld
 beq FireSame
 sta fireOld
 cmp #0
 beq FireSame
 lda mode
 eor #1
 sta mode
 lda #$ff
 sta clock
 lda #0
 sta loBeat
 sta hiBeat
FireSame
 ldx test
 inc clock
 lda clock
 cmp Period,x
 bcc PhaseReady
 lda #0
 sta clock
PhaseReady
 ; safe, modest audio. Never > 8 summed TIA volume units by design.
 lda #0
 sta flashColor
 sta $19
 sta $1a
 lda #4
 sta $15
 sta $16
 txa
 asl
 tax
 lda Dispatch+1,x
 pha
 lda Dispatch,x
 pha
 rts
Dispatch
 word Continuity-1,Streaming-1,Flash-1,Looming-1,Missing-1,Shepard-1,Risset-1
Period
 byte 90,24,90,64,72,108,240
Start
 byte 0,30,60,90,120,150,180

Continuity
 lda #18
 sta $17
 lda clock
 cmp #20
 bcc ContTone
 cmp #27
 bcc ContGap
 cmp #50
 bcc ContTone
 rts
ContTone
 lda #4
 sta $19
 rts
ContGap
 lda mode
 beq ContDone
 lda #8 ; poly9 noise
 sta $16
 lda #15
 sta $18
 lda #8
 sta $1a
ContDone
 rts

Streaming
 lda clock
 cmp #18
 bcs StreamDone
 cmp #6
 bcc StreamA
 cmp #12
 bcs StreamA
 lda mode
 beq StreamNear
 lda #24
 bne StreamSet
StreamNear
 lda #10
 bne StreamSet
StreamA
 lda #8
StreamSet
 sta $17
 lda #5
 sta $19
StreamDone
 rts

Flash
 lda #6
 sta $17
 lda clock
 bne NoMarker
 lda #4
 sta flashColor
NoMarker
 lda clock
 cmp #2
 bcc FlashBeep
 lda mode
 beq FlashDone
 lda clock
 cmp #3
 bcc FlashDone
 cmp #5
 bcs FlashDone
FlashBeep
 lda #4
 sta $19
FlashDone
 rts

Looming
 lda #20
 sta $17
 lda clock
 lsr
 lsr
 lsr
 tax
 lda mode
 bne Approach
 txa
 eor #7
 tax
Approach
 lda Ramp,x
 sta $19
 rts
Ramp
 byte 1,1,2,2,3,4,5,7

Missing
 lda #$0c ; pure divide-by-3, lower fundamental
 sta $15
 sta $16
 lda clock
 cmp #48
 bcs MissingDone
 lda mode
 bne MissingHarmonics
 lda #23 ; 31.44kHz/(6*24) ~=218Hz
 sta $17
 lda #5
 sta $19
 rts
MissingHarmonics
 lda #11 ; exact octave
 sta $17
 lda #7 ; exact third harmonic
 sta $18
 lda #3
 sta $19
 sta $1a
MissingDone
 rts

Shepard
 lda clock
 ldx #0
FindStep
 cmp #12
 bcc StepFound
 sbc #12
 inx
 bne FindStep
StepFound
 cmp #9
 bcs ShepardQuiet
 lda ShepardLow,x
 sta $17
 lda mode
 bne ShepardMix
 lda #5
 sta $19
 rts
ShepardMix
 lda ShepardHigh,x
 sta $18
 lda Fade12,x
 sta $19
 eor #7
 sta $1a
ShepardQuiet
 rts
ShepardLow
 byte 31,29,27,25,23,21,19,17,15
ShepardHigh
 byte 15,14,13,12,11,10,9,8,7
Fade12
 byte 0,1,2,3,3,4,5,6,7

Risset
 ; Two accelerating click pulse trains, one exactly double the other.
 ; Phase transfer at octave boundary keeps the dominant tempo continuous.
 lda #8
 sta $15
 sta $16
 lda #2
 sta $17
 sta $18
 lda clock
 bne BeatReady
 lda loBeat
 sta hiBeat
 lsr
 sta loBeat
BeatReady
 lda clock
 lsr
 lsr
 lsr
 lsr
 lsr
 tax
 lda TempoSteps,x
 sta tempo
 clc
 adc loBeat
 sta loBeat
 bcc HighBeat
 lda mode
 beq BeatControl
 txa
 sta $19
 jmp HighBeat
BeatControl
 lda #5
 sta $19
HighBeat
 lda tempo
 asl
 clc
 adc hiBeat
 sta hiBeat
 bcc BeatDone
 lda mode
 beq BeatDone
 txa
 eor #7
 sta $1a
BeatDone
 rts
TempoSteps
 byte 9,10,11,12,13,15,16,18

CodeEnd
@TABLES
 org $fffa
 word Boot,Boot,Boot
