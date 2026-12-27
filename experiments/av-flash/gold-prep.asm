; Bank 1. Render state and status display.
 lda hi
 jsr Split
 stx digits
 sty digits+1
 lda lo
 jsr Split
 stx digits+2
 sty digits+3
@digits
 lda state
 cmp #1
 beq Running
 jmp jump2
Running
 lda ry
 beq CurrentShotHue
 lda side
 cmp #6
 bcs CurrentShotHue
 tax
 lda ink,x ; still the completed image, before PrepRow overwrites it
 and #$fe
 bne CaptureShotHue
 lda #$0e
CaptureShotHue
 sta side
CurrentShotHue
PulsePointersReady
 ; Optical frame is linked to the true eye movement phase.
 lda wave
 cmp #1
 beq DriftExisting
 cmp #0
 bne DriftReset
 jmp FlashSchedule
DriftExisting
 lda #0
 sta driftLo
 sta driftPhaseHi
 sta rev
 jmp DriftReady
 ds 12,$ea
DriftReset
 cmp #2
 bne DriftZero
 jmp MonoPhaseClock
DriftZero
 lda #0
 sta driftLo
 sta driftPhaseHi
 sta rev
 lda wave
 cmp #4
 bne DriftReady
 jmp BossThreatPlan
DriftReady
 lda #$3c
 ldx shield
 beq Orange
 lda #$2e
Orange
 sta shipcolor
 ldx #5
PrepRow
 lda phase
 sta temp
 lda wave
 beq Steps
 cmp #1
 beq Induced
 cmp #2
 beq Phantom
 cmp #3
 beq Tilt
 jmp BossMotion
 ds 37,$ea
Steps
 lda phase
 ldy dir
 beq StepForward
 eor #$ff
StepForward
 clc
 adc Pair,x
 jsr TriangleX
 sta temp
EvenStep
 txa
 ora #$80
 cmp driftPhaseHi
 bne StepsWhite
 lda #15
 jmp Stamp
StepsWhite
 lda #1
 jmp Stamp
Induced
 lda phase
 ldy dir
 beq InducedForward
 eor #$ff
InducedForward
 clc
 adc DriftX,x
 jsr TriangleX
 and #$7c
 sta temp
 lsr
 lsr
 sta temp2
 txa
 clc
 adc temp2
 and #3
 clc
 adc #3
 jmp Stamp

Phantom
 jmp HunterRow
 ds 12,$ea
Tilt
 jmp CafeCounterflow
 ds 11,$ea
Stamp
 sta style,x

Vivid
 lda live,x
 bne VividAlive
 jmp CheckDeathFlash
VividAlive
 lda entry
 beq Fixed
 sec
 sbc Lag,x
 bcc Fixed
 cmp #20
 bcs Empty
 sta temp2
 txa
 and #1
 bne FromRight
 lda temp
 sec
 sbc temp2
 bcs Arrive
 lda #0
 beq Arrive
FromRight
 lda temp
 clc
 adc temp2
 cmp #129
 bcc Arrive
 lda #128
Arrive
 sta temp
 jmp Fixed
Empty
 lda wave
 cmp #3
 beq EmptyCafe
 ; All five waves preserve their backdrop independently of the visible core.
 ; Footsteps uses its formerly identical style 2, now zero sprite.
 ; Duncker uses unchanged tile style and a black sprite in the black eye channel.
 ; Phantom uses style 0: the dynamic contour comes from its own pointer.
 ; Hering uses unchanged band style and parks the black sprite in a proven black gap.
 cmp #4
 beq EmptyHering
 cmp #2
 beq EmptyPhantom
 cmp #1
 beq EmptyPaint
 lda #2
 bne EmptyStyle
EmptyCafe
 jmp OpticalEmpty
EmptyPhantom
 lda DeadPark,x
 sta nx,x
 lda #0 ; black sprite parked in always-black render margin
 sta ink,x
 jmp PrepNext
EmptyStyle
 sta style,x
EmptyPaint
 lda temp
 sta nx,x
 lda #0
 sta ink,x
 jmp PrepNext
EmptyHering
 lda #17
 sta nx,x
 lda #0
 sta ink,x
 jmp PrepNext
Fixed
 lda temp
 sta nx,x
 lda #$ae
 ldy wave
 bne Hue
 txa
 and #1
 beq Bright
 lda #$80
 bne Color
Bright
 lda #$2e
 bne Color
Hue
 lda Palette,y
 cpy #2
 beq MonoHue
 cpy #4
 bne Color
 txa
 eor tick
 and #1
 tay
 lda BossColor,y
 jmp Color
 nop
 nop
MonoHue
 lda rev
 cmp #30
 bcs MonoBlack
 lda #$0e
 bne Color
MonoBlack
 lda #1 ; actual TIA black, bit zero tags visible live object for collision gate
Color
 sta ink,x
PrepNext
 dex
 bmi Positioned
 jmp PrepRow
Positioned
 lda #0
 sta $2b
 ldx #0
 lda dy
 beq ShotX
 lda dx
 jmp PositionP0
ShotX
 lda rx
PositionP0
 jsr PlaceEnemyShot
 lda wave
 cmp #1
 bne RedPosDone
 ; Phase quantized in exactly the same way as the moving PF tiles.
 lda #54
 sec
 sbc nx
 bcs RedFirstReady
 adc #112
RedFirstReady
 ldx #3
 jsr Place
RedPosDone
 ldx #2
 lda sx
 jsr Place
 sta $02
 sta $2a
 lda #180
 sec
 sbc shot
 sta bolt
 lda #$f5
 sta bolt+1
 lda #180
 sec
 sbc ry
 sta alien
 lda #$f5
 sta alien+1
 lda #0
 sta $0b
 sta $0c
 sta renderReflect
 sta spriteTemp
 sta $2b
 ldx wave
 cpx #1
 bne RedMotionReady
 lda #$40
 sta $23
RedMotionReady
 jsr PrepareThreatMask
 sta $06
 lda #$10
 sta $04
 ldx wave
 cpx #1
 bne RedSizeDone
 lda #$30
RedSizeDone
 sta $05
 lda shot
 bne HaveBeam
 lda #$f4
 sta bolt+1
 lda #0
 sta bolt
HaveBeam
 lda ry
 bne HaveEnemy
 lda #$f4
 sta alien+1
 lda #0
 sta alien
HaveEnemy
 ; upper field always uses the shot pointer; Bay normally mirrors it.
 lda alien
 sta drop
 lda alien+1
 sta drop+1
 lda dy
 beq HaveBayArt
 ; P0 sprite uses one safe padded art table. Select upper and bay pointer only for overlapping spans.
 lda #<(HighSpider-1)
 sec
 sbc dy
 sta drop
 lda #>(HighSpider-1)
 sbc #0
 sta drop+1
 lda dy
 cmp #49
 bcc NoUpperSpider
 lda drop
 sta alien
 lda drop+1
 sta alien+1
NoUpperSpider
 lda dy
 cmp #58
 bcc SpiderGait
 lda #0
 sta drop
 lda #$f4
 sta drop+1
SpiderGait
 ; Mirroring asymmetric leg poses gives the second gait with unchanged body and width.
 lda tick
 lsr
 lsr
 eor spiderSide
 and #1
 asl
 asl
 asl
 sta renderReflect
 sta $0b
 lda wave
 and #1
 beq WideSpider
 lda #$10
 bne SpiderSize
WideSpider
 lda #$15
SpiderSize
 sta $04
HaveBayArt
 lda #0
 sta $0a
 sta band
 sta hit
 sta danger
 lda wave
 cmp #3
 lda #0
 adc #0
 sta temp
 ; Only Phantom swaps its background and contour colors, at actual frame parity.
 lda #0
 sta phantomBG
 lda wave
 cmp #2
 bne StaticInk
 lda #$0e
 bne SaveContour
StaticInk
 lda #0
SaveContour
 sta temp2
 jmp jump3
Place
 sta $02
 sec
PlaceLoop
 sbc #15
 bcs PlaceLoop
 eor #7
 asl
 asl
 asl
 asl
 sta $20,x
 sta $10,x
 rts
PlaceEnemyShot
 sta $02
 sec
EnemyPlaceLoop
 sbc #15
 bcs EnemyPlaceLoop
 eor #7
 asl
 asl
 asl
 asl
 sta $20 ; direct HMP0 write preserves exact enemy-shot origin
 sta $10,x
 rts
Split
 pha
 and #15
 tay
 pla
 lsr
 lsr
 lsr
 lsr
 tax
 rts
Reflect
 lda #96
 sec
 sbc temp
 sta temp
 rts
Palette
 byte $2e,$ce,$48,$2e,$1e
Lag
 byte 30,24,18,12,6,0
DriftX
 byte 0,42,84,128,170,212
BossX
 byte 29,45,20,50,29,45
BossStyle
 byte 11,22,12,14,23,13
ArchX
 byte 3,16,44,32,6,36
PonzoX
 byte 37,50,24,46,29,37
Pair
 byte 0,0,84,84,168,168

PhantomStyles
 byte 7,8,9,10,18,21

OpticalEmpty
 lda style,x
 clc
 adc #3
 sta style,x
 lda #0
 sta ink,x
 lda #49
 sta nx,x
 jmp PrepNext
OpticalStyle
 byte 16,17,16,17,16,17

BossMotion
 lda BossTrackLo,x
 sta temp
 lda BossTrackHi,x
 sta temp2
 ldy tick
 lda (temp),y
 sta temp
 jmp BossAdaptive
BossColor
 byte $48,$98
BossTrackLo
 byte <BossTrack0,<BossTrack1,<BossTrack2,<BossTrack3,<BossTrack4,<BossTrack5
BossTrackHi
 byte >BossTrack0,>BossTrack1,>BossTrack2,>BossTrack3,>BossTrack4,>BossTrack5
BossTrack0
 byte 45,43,40,37,35,32,29,27,24,21,19,16,13,11,8,5
 byte 3,0,0,0,0,0,0,0,0,0,3,5,7,9,12,15
 byte 12,15,12,15,12,12,13,16,19,21,24,25,27,28,25,28
 byte 31,33,36,39,40,40,37,40,41,44,47,49,52,55,55,52
 byte 55,57,60,63,65,68,69,72,75,76,77,80,80,80,80,83
 byte 85,87,85,87,88,88,91,93,95,97,100,103,104,107,109,112
 byte 115,116,117,120,120,119,120,123,123,125,127,128,128,128,128,128
 byte 128,128,128,128,128,127,125,123,121,119,119,116,113,112,109,108
 byte 105,103,100,103,100,97,96,93,92,89,88,85,84,81,80,77
 byte 76,73,71,71,73,73,72,69,67,65,65,64,61,59,56,55
 byte 55,52,51,48,47,48,47,45,44,43,40,39,36,33,32,29
 byte 29,28,25,23,20,19,19,17,15,12,11,8,5,3,0,0
 byte 0,0,0,0,0,0,0,0,0,0,0,3,5,5,5,7
 byte 8,11,13,16,19,21,24,27,29,32,35,37,40,43,45,48
 byte 51,53,56,59,61,64,67,69,72,75,77,80,77,76,73,72
 byte 69,71,68,68,65,68,65,65,65,63,61,59,56,53,51,48
BossTrack1
 byte 71,68,67,67,64,61,63,60,59,61,64,61,60,57,55,52
 byte 55,52,52,49,47,49,49,48,45,44,43,40,37,35,32,29
 byte 27,24,21,19,16,13,11,8,5,3,0,0,0,0,0,0
 byte 0,0,0,1,3,5,8,9,12,15,16,19,17,19,20,20
 byte 20,21,24,27,29,31,31,33,36,33,35,37,40,37,37,37
 byte 37,40,41,43,43,44,45,48,49,49,52,55,56,53,56,57
 byte 60,63,65,67,69,72,75,77,80,83,85,88,91,93,96,99
 byte 101,104,107,109,112,115,117,120,123,125,128,128,128,128,128,128
 byte 128,128,128,128,128,127,125,124,123,120,117,119,116,115,113,112
 byte 109,108,111,111,108,105,103,100,97,95,93,91,88,85,84,83
 byte 80,79,77,79,76,77,75,72,69,68,65,63,61,60,59,59
 byte 57,55,53,51,48,45,43,41,40,37,36,35,32,29,27,24
 byte 23,21,19,16,13,11,8,5,3,0,0,0,0,0,0,0
 byte 0,0,0,0,0,0,0,0,3,4,1,4,3,5,7,9
 byte 9,12,12,15,17,20,21,23,24,25,25,28,31,33,36,39
 byte 41,44,47,49,52,55,57,60,63,65,68,71,73,76,73,71
BossTrack2
 byte 0,0,0,0,0,1,4,5,5,8,9,11,13,16,19,21
 byte 23,25,25,24,25,25,28,29,31,31,33,33,36,36,39,37
 byte 40,39,39,40,43,43,44,47,47,45,43,44,43,44,47,48
 byte 49,51,48,51,52,53,56,59,61,64,67,69,72,75,77,80
 byte 83,85,88,91,93,96,99,101,104,107,109,112,115,117,120,123
 byte 125,128,128,128,128,128,128,128,128,128,128,128,125,123,121,119
 byte 119,119,117,116,113,111,111,108,105,103,101,99,100,99,96,93
 byte 92,93,92,89,87,85,87,89,88,91,88,87,89,88,87,84
 byte 83,81,80,77,75,73,71,69,67,64,61,59,56,53,51,48
 byte 45,43,40,37,35,32,29,27,24,21,19,16,13,11,8,5
 byte 3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
 byte 1,4,7,8,9,11,11,12,13,16,19,19,21,21,24,27
 byte 29,32,35,37,40,43,45,48,51,53,56,59,61,64,67,69
 byte 72,75,77,75,72,73,71,69,68,68,67,64,65,63,60,57
 byte 56,53,51,48,47,45,44,41,39,36,33,31,29,29,27,24
 byte 23,20,17,20,17,15,13,11,8,7,4,1,0,0,0,0
BossTrack3
 byte 49,52,55,57,60,63,65,64,63,63,61,59,56,55,53,56
 byte 57,55,57,56,55,52,52,52,49,47,45,44,44,43,40,37
 byte 35,32,29,27,24,21,19,16,13,11,8,5,3,0,0,0
 byte 0,0,0,0,0,0,0,0,1,0,0,0,0,0,3,3
 byte 5,8,11,13,16,16,16,19,21,24,27,27,29,32,33,36
 byte 33,36,36,39,40,43,45,48,49,51,52,53,52,55,57,57
 byte 57,59,61,64,65,68,71,73,76,79,77,77,80,83,85,88
 byte 91,93,96,99,101,104,107,109,112,115,117,120,123,125,128,128
 byte 128,128,128,128,128,128,128,128,128,128,125,123,120,123,121,119
 byte 117,115,112,111,108,105,103,101,104,107,105,103,100,99,96,96
 byte 95,95,93,92,89,88,85,83,80,77,75,73,73,75,72,69
 byte 68,68,69,69,68,68,65,64,61,59,56,53,51,49,49,51
 byte 48,48,47,45,43,40,43,40,37,35,32,35,32,29,27,24
 byte 21,19,16,13,11,8,5,3,0,0,0,0,0,0,0,0
 byte 0,0,0,0,0,0,0,0,0,0,0,0,1,3,5,7
 byte 9,11,13,16,19,21,24,25,28,31,33,36,39,41,44,47
BossTrack4
 byte 128,128,128,128,128,128,128,128,128,128,128,128,128,128,127,125
 byte 124,121,119,116,113,111,111,109,107,105,103,100,99,96,97,95
 byte 93,91,89,92,89,88,85,83,80,79,76,73,76,73,71,73
 byte 71,68,65,63,63,64,61,59,56,53,51,48,45,43,40,37
 byte 35,32,29,27,24,21,19,16,13,11,8,5,3,0,0,0
 byte 0,0,0,0,0,0,0,0,0,0,0,0,3,5,8,11
 byte 9,12,15,16,19,20,23,24,27,29,27,29,28,29,29,28
 byte 29,28,28,25,27,28,29,27,29,28,27,28,25,27,29,27
 byte 24,21,20,17,16,16,13,11,9,11,8,5,3,0,1,0
 byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
 byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
 byte 0,0,1,4,7,9,12,15,16,19,21,21,21,23,25,25
 byte 28,31,28,31,33,36,37,40,40,40,43,45,47,45,47,48
 byte 51,53,56,55,52,52,53,53,55,57,59,61,64,65,67,68
 byte 69,69,72,75,77,80,83,85,88,88,85,88,89,92,95,97
 byte 97,97,100,101,104,107,108,107,109,112,115,117,120,123,125,128
BossTrack5
 byte 32,29,31,28,31,33,36,37,39,41,44,47,49,51,49,52
 byte 53,55,57,60,61,64,63,64,65,68,71,72,75,77,76,75
 byte 77,80,83,85,88,91,93,96,99,101,104,107,109,112,115,117
 byte 120,123,125,128,128,128,128,128,128,128,128,128,125,124,123,120
 byte 117,116,113,112,111,108,105,104,101,99,96,93,92,89,87,85
 byte 83,83,81,84,83,80,77,75,72,71,69,67,64,64,63,63
 byte 60,59,56,55,53,55,52,51,48,47,48,45,43,43,40,40
 byte 39,37,35,32,29,27,24,21,19,16,13,11,8,5,3,0
 byte 0,0,0,0,0,0,0,0,0,0,0,3,5,5,8,9
 byte 9,12,13,16,19,21,24,21,23,24,24,27,29,32,35,37
 byte 35,37,39,36,36,39,36,37,35,37,36,37,35,36,36,36
 byte 37,36,33,33,31,29,27,24,21,19,16,17,16,13,12,12
 byte 11,8,8,8,9,7,4,3,0,0,0,0,0,0,0,0
 byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
 byte 0,0,0,1,1,3,3,5,7,9,11,13,16,17,19,21
 byte 23,23,25,23,25,27,29,31,28,28,29,29,29,31,33,31

; Footsteps only: $E3 is a render-side latch (bit7 active, low bits prior row).
; $E2 remains zero so Duncker's collision latch cannot leak into this wave.
FlashSchedule
 lda #0
 sta driftLo
 lda entry
 ora rest
 bne FlashReset
 lda count
 beq FlashReset
 lda clock
 cmp #48
 bcc FlashNormal
 lda driftPhaseHi
 bmi FlashDone
 ; 8-bit maximal LFSR in formerly unused $DA. Choose an approximately
 ; uniform rank among eligible live rows, excluding the previous row if possible.
 lda rev
 lsr
 bcc FlashRng
 eor #$b8
FlashRng
 sta rev
 eor lo
 eor ship
 and #15
 sta temp2
 lda count
 ldx driftPhaseHi
 cpx #6
 bcs FlashRankCount
 ldy live,x
 beq FlashRankCount
 cmp #1
 beq FlashRankCount
 sec
 sbc #1
FlashRankCount
 sec
 sbc #1
 asl
 asl
 asl
 asl
 ora temp2
 tay
 lda FlashRank,y
 tay
 ldx #0
FlashFind
 lda live,x
 beq FlashNext
 cpx driftPhaseHi
 bne FlashEligible
 lda count
 cmp #1
 bne FlashNext
FlashEligible
 dey
 bmi FlashPick
FlashNext
 inx
 cpx #6
 bcc FlashFind
 ; Defensive fallback only for impossible inconsistent count/live states.
 jmp FlashReset
FlashPick
 txa
 ora #$80
 sta driftPhaseHi
FlashDone
 jmp DriftReady
FlashReset
 lda tick
 ora #1
 sta rev
 lda #7
 sta driftPhaseHi
 jmp DriftReady
FlashNormal
 lda driftPhaseHi
 and #7
 sta driftPhaseHi
 jmp DriftReady

FlashRank
 byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
 byte 0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1
 byte 0,0,0,0,0,0,1,1,1,1,1,2,2,2,2,2
 byte 0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3
 byte 0,0,0,0,1,1,1,2,2,2,3,3,3,4,4,4
 byte 0,0,0,1,1,1,2,2,3,3,3,4,4,4,5,5

; Color only bands intersecting the actual enemy shot, including two-raster
; boundary margins. P0 and M0 share COLUP0: both may share hue within these bands.
PrepareThreatMask
 lda #0
 sta threatMask
 lda ry
 beq TintWhite
 lda side
 bne TintScan
TintWhite
 lda #$0e
 sta side
TintScan
 lda ry
 beq TintDone
 ldx #5
TintLoop
 lda ry
 cmp TintLower,x
 bcc TintNext
 cmp TintUpper,x
 bcs TintNext
 lda TintBits,x
 ora threatMask
 sta threatMask
TintNext
 dex
 bpl TintLoop
TintDone
 lda #$0e
 lsr threatMask ; preload first band before visible field begins
 bcc FirstTint
 lda side
FirstTint
 rts
TintLower
 byte 153,133,113,93,73,53
TintUpper
 byte 183,163,143,123,103,83
TintBits
 byte 1,2,4,8,16,32

DeadPark
 byte 65,77,23,9,65,13

; Wave 3: stalking eyes. Every other tick per row, track one of two flank
; positions around the actual player. Stagger switching epochs per rank.
; Same position range as the old formation, no extra RAM.
HunterRow
 lda entry
 beq HuntActive
 lda phase
 lsr
 clc
 adc ArchX,x
 sta temp
 jmp HuntStyle
HuntActive
 lda nx,x
 sta temp
 lda live,x
 bne HuntAlive
 jmp HuntStyle
HuntAlive
 lda tick
 eor HuntPhase,x
 and #$80
 beq HuntStalk
 txa
 eor routeCycle
 and #1
 beq HuntRoamLeft
 lda #128
 bne HuntTargetJump
HuntRoamLeft
 lda #0
HuntTargetJump
 jmp HuntTarget
HuntStalk
 txa
 eor tick
 and #1
 beq HuntUpdate
 jmp HuntStyle
HuntUpdate
 cpx driftPhaseHi
 bne HuntNormal
 ; Only the threatened eye can dodge, and only during half the
 ; alternating decision windows. No perfectly evasive invulnerability.
 lda tick
 and #8
 beq HuntNormal
 lda sx
 sec
 sbc #17
 sec
 sbc temp
 cmp #9
 bcc HuntEvadeLeft
 cmp #$f8
 bcc HuntNormal
 lda temp
 cmp #128
 bcs HuntNormal
 inc temp
 jmp HuntStyle
HuntEvadeLeft
 lda temp
 beq HuntNormal
 dec temp
 jmp HuntStyle
HuntNormal
 lda ship
 sec
 sbc #10
 sta temp2
 lda rev
 cmp #30
 bcc HuntFlank
 lda tick
 eor HuntPhase,x
 and #$40
 beq HuntDirect
HuntFlank
 txa
 and #1
 bne HuntRight
 lda temp2
 sec
 sbc #26
 bcs HuntClamp
 lda #0
 beq HuntClamp
HuntRight
 lda temp2
 clc
 adc #26
 jmp HuntClamp
HuntDirect
 ; Ambush from the edge of the fish's body, rather than crowding
 ; directly beneath its central shot column. Still a legal hit lane.
 txa
 and #1
 bne HuntDirectRight
 lda temp2
 sec
 sbc #6
 bcs HuntClamp
 lda #0
 beq HuntClamp
HuntDirectRight
 lda temp2
 clc
 adc #5
HuntClamp
 cmp #128
 bcc HuntTarget
 lda #128
HuntTarget
 cmp temp
 beq HuntStyle
 bcc HuntLeft
 inc temp
 jmp HuntStyle
HuntLeft
 dec temp
HuntStyle
 lda PhantomStyles,x
 jmp Stamp
HuntPhase
 byte 0,128,48,176,96,224

; Reuse $DA (otherwise Footsteps RNG) for exactly 60 rendered fields.
; The first rendered wave-3 field has entry=48. Every subsequent
; rendered field increments once, including transition pause.
MonoPhaseClock
 lda #0
 sta driftLo
 ldy shot
 lda BossThreatBand,y
 sta driftPhaseHi
 lda entry
 cmp #48
 beq MonoPhaseReset
 inc rev
 lda rev
 cmp #60
 bcc MonoPhaseReady
MonoPhaseReset
 lda #0
 sta rev
MonoPhaseReady
 jmp DriftReady

; Café Wall patrols in coherent, opposed ranks. The first stage
; is readable, coordinated, and its bracket shooting differs from all others.
CafeCounterflow
 lda clock
 cpx #2
 bcs CafeMiddle
 lsr
 ldy routeCycle
 tya
 and #1
 beq CafeSlowLow
 lda clock
 lsr
 ora #$80
 bne CafeStep
CafeSlowLow
 lda clock
 lsr
 beq CafeStep
 bne CafeStep
CafeMiddle
 cpx #4
 bcc CafeStep
 asl
CafeStep
 clc
 adc CafeBase,x
 jsr TriangleX
 sta temp
 lda OpticalStyle,x
 jmp Stamp

CafeBase
 byte 0,128,24,152,48,176
TriangleX
 bpl TriangleDone
 eor #$ff
TriangleDone
 rts

; Compute the one most imminent threatened band. Limit reaction to one
; eye per field, original continuous tracked paths otherwise. $DA is reused.
BossThreatPlan
 ldy shot
 lda BossThreatBand,y
 sta rev
 jmp DriftReady
BossAdaptive
 lda entry
 bne BossStyleOnly
 lda live,x
 beq BossStyleOnly
 cpx rev
 bne BossApproach
 ; Evasion is deliberately intermittent to leave attack opportunities.
 lda tick
 and #$10
 beq BossApproach
 lda sx
 sec
 sbc #17
 sec
 sbc nx,x
 cmp #9
 bcc BossEvadeLeft
 cmp #$f8
 bcc BossApproach
 lda nx,x
 cmp #127
 bcs BossApproach
 clc
 adc #2
 sta temp
 jmp BossStyleOnly
BossEvadeLeft
 lda nx,x
 cmp #2
 bcc BossApproach
 sec
 sbc #2
 sta temp
 jmp BossStyleOnly
BossApproach
 ; Unsigned comparison avoids 0→128 signed-difference wrap.
 lda temp
 cmp nx,x
 beq BossStyleOnly
 bcc BossBack
 sec
 sbc nx,x
 cmp #3
 bcc BossStyleOnly
 lda nx,x
 clc
 adc #2
 sta temp
 jmp BossStyleOnly
BossBack
 lda nx,x
 sec
 sbc temp
 cmp #3
 bcc BossStyleOnly
 lda nx,x
 sec
 sbc #2
 sta temp
BossStyleOnly
 lda BossStyle,x
 jmp Stamp
BossThreatBand
 byte 255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255
 byte 255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255
 byte 255,255,255,255,255,255,255,255,255,255,255,255,255,255,5,5
 byte 5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5
 byte 5,5,4,4,4,4,4,4,4,4,4,4,4,4,4,4
 byte 4,4,4,4,4,4,3,3,3,3,3,3,3,3,3,3
 byte 3,3,3,3,3,3,3,3,3,3,2,2,2,2,2,2
 byte 2,2,2,2,2,2,2,2,2,2,2,2,2,2,1,1
 byte 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
 byte 1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0
 byte 0,0,0,0,0,0,255,255,255,255,255,255,255,255,255,255
 byte 255,255,255,255

CheckDeathFlash
 txa
 ora #$50
 cmp flashMark
 beq ShowDeath
 jmp Empty
ShowDeath
 lda wave
 cmp #1
 bne DeathFlashHue
 lda temp
 sta nx,x
DeathFlashHue
 lda #$2a ; moderate warm flash, local P1 only, no playfield color change
 sta ink,x
 jmp PrepNext
