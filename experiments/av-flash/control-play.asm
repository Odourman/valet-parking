; Bank 0. Sample once in overscan. Collision bytes refer to the completed image.
Update
 lda flashMark
 and #$f0
 beq FlashAdvanceDone
 lda flashMark
 sec
 sbc #$10
 sta flashMark
FlashAdvanceDone
 inc tick
 lda $282
 eor #$ff
 and #3
 tax
 eor prior
 stx prior
 and prior
 sta temp
 and #1
 beq NoReset
 jmp NewGame
NoReset
 lda state
 cmp #1
 beq InGame
 lda temp
 and #0
 beq NoSelect
 ; Deliberate six-byte padding to keep all gameplay branch locations and sound phases.
 ds 4,$ea
NoSelect
 lda oldfire
 bit $0c
 bmi Released
 ldx #1
 stx oldfire
 cmp #0
 beq NewGame
 jmp Done
Released
 lda #0
 sta oldfire
 jmp Done
NewGame
 ldx #3
 stx wave
 lda #0
 sta level
 sta lo
 sta hi
 sta shield
 sta delay
 sta sound
 sta points
 sta shepardPhase
 sta flashMark
 sta spiderTarget
 sta pattern
 sta fishFacing
 lda tick
 and #1
 sta spiderSide
 lda #1
 sta state
 sta oldfire
 lda #3
 sta lives
 lda #76
 sta ship
 jsr Setup
 jmp Done
InGame
 lda rest
 beq Active
 dec rest
 bne Resting
 ldx wave
 lda NextWave,x
 sta wave
 ds 5,$ea
Next
 lda level
 cmp #12
 bcs Capped
 inc level
Capped
 jsr Setup
Resting
 jmp Done
Active
 lda shield
 beq Mortal
 dec shield
 jmp Resolve
Mortal
 lda danger
 beq Resolve
 dec lives
 lda #0
 sta dy
 sta ry
 sta shot
 sta spiderTarget
 sta queuedThreat
 sta flashMark
 lda #104
 sta shield
 lda #116
 sta attack
 lda #28
 sta sound
 lda #8
 sta tone
 lda lives
 bne Hurt
 lda #2
 sta state
 lda #12
 sta virtualCue
 lda #1
 sta oldfire
Hurt
 jmp Done
Resolve
 lda driftLo
 beq NoWallThreat
 lda ry
 beq NoWallThreat
 lda #0
 sta ry
NoWallThreat
 jsr CheckSpiderShot
 ldx hit
 bne ResolveHit
 jmp Move
ResolveHit
 cpx #8
 bne NotRed
 lda #0
 sta shot
 sta hit
 jmp Move
NotRed
 cpx #7
 bne Node
 lda #0
 sta shot
 sta dy
 lda #$25
 jsr Score
 jmp DiveChime
Node
 dex
 lda live,x
 beq IgnoreNode
 lda ink,x
 beq IgnoreNode
 lda style,x
 cmp #15 ; red Footsteps row was visibly shielded in completed raster
 beq IgnoreNode
 lda #0
 sta shot
 lda live,x
 cmp #2
 bne DestroyNode
 dec live,x
 lda #$05
 jsr Score
 lda #8
 sta sound
 lda #9
 sta tone
 jmp Move
IgnoreNode
 lda #0
 sta hit
 jmp Move
DestroyNode
 txa
 ora #$50
 sta flashMark
 lda #0
 sta live,x
 cpx source
 bne Standard
 lda attack
 cmp #32
 bcs Standard
 lda #$20
 bne Award
Standard
 lda #$10
Award
 jsr Score
 dec count
 bne Chime
 lda #$50
 jsr Score
 lda #0
 sta dy
 sta ry
 sta spiderTarget
 sta queuedThreat
 sta shepardPhase
 lda #24
 sta rest
 lda #26
 sta sound
 lda #12
 sta tone
 jmp Done
DiveChime
 lda #16
 sta sound
 lda #10
 sta tone
 jmp Move
Chime
 lda #10
 sta sound
 lda #4
 sta tone
Move
 lda $280
 asl
 bcs NotRight
 lda ship
 cmp #127
 bcs NotRight
 inc ship
 inc ship
 lda #0
 sta fishFacing
NotRight
 lda $280
 and #$40
 bne NotLeft
 lda ship
 cmp #30
 bcc NotLeft
 dec ship
 dec ship
 lda #8
 sta fishFacing
NotLeft
Firing
 lda delay
 beq Ready
 dec delay
Ready
 lda shot
 beq CanFire
 clc
 adc #5
 cmp #179
 bcc StoreShot
 lda #0
StoreShot
 sta shot
 jmp Fly
CanFire
 bit $0c
 bmi Fly
 lda delay
 bne Fly
 lda ship
 clc
 adc #6
 sta sx
 lda #32
 sta shot
 lda #12
 sta delay
 lda #18
 sta points
Fly
 lda entry
 beq March
 dec entry
 jmp Done
March
 inc clock
 bne RouteStable
 inc routeCycle
RouteStable
 lda clock
 and #1
 beq Step
 lda wave
 beq FootOdds
 lda level
 cmp #6
 bcs Step
 lda wave
 cmp #4
 bne Lower
 lda count
 cmp #4
 bcs Lower
 jmp Step
FootOdds
 lda count
 cmp #4
 bcs Lower
 lda driftPhaseHi
 bpl Lower ; slow exposed rank, faster protected formation

Step
 lda dir
 bne Back
 inc phase
PhaseForward
 lda wave
 cmp #2
 bcs PhaseStandard
 lda phase
 cmp #128
 jmp PhaseBound
PhaseStandard
 lda phase
 cmp #96
PhaseBound
 bcc Lower
 inc dir
 bne Lower
Back
 dec phase
PhaseBackward
 lda phase
 bne Lower
 dec dir
Lower
 ; A real core-origin shot and a side spider never share the active P0 slot.
 lda ry
 beq MoveSpider
 lda tick
 lsr
 lda ry
 sbc #2
 bcs StoreEnemyShot
 lda #0
StoreEnemyShot
 sta ry
MoveSpider
 ; Side-running spider: approach the fixed entry target, never track live ship.
 lda dy
 beq Threat
 inc spiderAge
 lda spiderAge
 cmp #8
 bcc SpiderSeek
 lda dy
 cmp #49
 bcc LowSpider
 sec
 sbc #4
 cmp #48
 bcs StoreHighSpider
 lda #48
StoreHighSpider
 sta dy
 jmp SpiderSeek
LowSpider
 lda dy
 cmp #35
 bcc SpiderCommit
 lda tick
 and #1
 bne SpiderSeek
 dec dy
SpiderSeek
 ldx wave
 lda SpiderSpeed,x
 tax
SpiderStep
 lda dx
 cmp spiderTarget
 beq Threat
 bcc SpiderRight
 dec dx
 jmp SpiderNext
SpiderRight
 inc dx
SpiderNext
 dex
 bne SpiderStep
 jmp Threat
 ; Preserve all downstream addresses (no cycles, unreachable after JMP).
 ds 2,$ea
SpiderCommit
 dec dy
Threat
 dec attack
 beq AttackNow
 jmp Done
AttackNow
 lda ry
 ora dy
 beq FreeThreat
 lda #8
 sta attack
 jmp Done
FreeThreat
 jmp TacticalThreat
 ds 6,$ea
LiveSource
 ; Two real shots, then an occasional side-entry spider. Keep the shot's origin and speed intact.
 inc pattern
 lda pattern
 cmp #3
 bcc ShotNow
 lda #0
 sta pattern
 jmp DiveNow
ShotNow
 stx side ; X already holds source: same size and cycles as redundant LDX source.
 ; Bank 1 resolves this tagged 0..5 index against the old displayed inks.
 ; nx is the same rendered core position from the just-completed frame.
 lda nx,x
 clc
 adc #14
 sta rx
 lda EnemyY,x
 ldy wave
 cpy #1
 bne EnemyOriginReady
 clc
 adc #4
EnemyOriginReady
 sta ry
 lda #9
 ldx #2
 jsr ThreatSound
 jmp Reload
DiveNow
 ; Alternate from actual visible left/right screen edge. No interior spawn.
 lda spiderSide
 eor #1
 sta spiderSide
 beq SpiderSpawnLeft
 ldx wave
 lda SpiderRightEdge,x
 bne SpiderSpawn
SpiderSpawnLeft
 lda #0
SpiderSpawn
 jmp CaptureSpiderTarget
 ds 3,$ea
SpiderSpawnContinue
 lda #170
 sta dy
 lda #14
 ldx #7
 jsr ThreatSound
Reload
 ldx wave
 lda Tempo,x
 sec
 sbc level
 sbc level
 ldx count
 cpx #3
 bcs Enough
 sbc #10
Enough
 sta attack
Choose
 ldx source
 inx
 cpx #6
 bcc Valid
 ldx #0
Valid
 stx source
 lda live,x
 beq Choose
Done
 jsr Audio
 lda flashMark
 and #$f0
 cmp #$50
 beq DeathBeep
 jmp WaitO
DeathBeep
 lda #12
 sta $16
 lda #5
 sta $18
 lda #3
 sta $1a
WaitO
 lda $284
 bne WaitO
Frame
 lda #2
 sta $02
 sta $00
 sta $02
 sta $02
 sta $02
 lda #0
 sta $00
 lda #45
 sta $296
 jmp jump1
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
 jmp Frame
Setup
 lda #0
 sta shot
 sta dy
 sta ry
 sta rest
 sta clock
 sta dir
 sta source
 sta spiderTarget
 sta pattern
 sta routeCycle
 sta queuedThreat
 sta virtualCue
 lda #48
 sta phase
 lda #48
 sta entry
 lda #6
 sta count
 lda #1
 ldx wave
 cpx #4
 bne InitCores
 lda #2
InitCores
 ldx #5
Fill
 sta live,x
 dex
 bpl Fill
 ldx wave
 lda Tempo,x
 cpx #4
 bne SetupAttack
 lda #44
SetupAttack
 sta attack
 lda #48
 sta sound
 lda #11
 sta tone
 rts
WaveTone
 byte 6,7,9,12,3
Tempo
 byte 112,101,72,92,75
EnemyY
 byte 160,140,120,100,80,60
SpiderSpeed
 byte 3,3,4,3,4
SpiderAim
 byte $ff,4,$ff,4,$ff
SpiderRightEdge
 byte 143,152,143,152,143
Score
 sed
 clc
 adc lo
 sta lo
 lda hi
 adc #0
 sta hi
 bcc Exact
 lda #$99
 sta hi
 sta lo
Exact
 cld
 rts
ThreatSound
 ldy sound
 bne SoundBusy
 sta sound
 stx tone
 rts
SoundBusy
 stx queuedThreat
 rts
Audio
 lda #0
 sta $19
 sta $1a
 lda points
 beq MaxFx
 dec points
 ldx points
 lda ShotPitch,x
 sta $17
 lda #12
 sta $15
 lda #2
 sta $19
MaxFx
 lda sound
 bne MaxPlayFx
 ldx queuedThreat
 beq MaxIdleJump
 lda #0
 sta queuedThreat
 lda dy
 ora ry
 beq MaxDone
 stx tone
 lda #9
 cpx #2
 beq MaxDeferred
 lda #14
MaxDeferred
 sta sound
MaxPlayFx
 dec sound
 lda tone
 cmp #2
 bne MaxNotBolt
 jmp BoltCue
MaxNotBolt
 cmp #7
 bne MaxNotSpider
 jmp SpiderContinuity
MaxNotSpider
 cmp #11
 beq MaxShepard
 cmp #12
 bne MaxHarmonic
MaxShepard
 jmp ShepardCue
MaxHarmonic
 jmp HarmonicCue
MaxIdleJump
 jmp MaxIdle
MaxDone
 rts

BoltCue
 lda #12
 sta $16
 lda #6
 sta $18
 lda sound
 lsr
 lsr
 clc
 adc #1
 sta $1a
 rts

SpiderContinuity
 lda sound
 cmp #9
 bcs SpiderTone
 cmp #5
 bcc SpiderTone

 lda #8
 sta $16
 lda #15
 sta $18
 lda #5
 sta $1a
 rts

SpiderTone
 lda #4
 sta $16
 lda #18
 sta $18
 lda #2
 sta $1a
 rts

HarmonicCue
 ldx #0
 lda tone
 cmp #8
 bne HarmNotDeath
 ldx #3
 jmp HarmIndex
HarmNotDeath
 cmp #9
 bne HarmNotChip
 ldx #1
 jmp HarmIndex
HarmNotChip
 cmp #10
 bne HarmIndex
 ldx #2
HarmIndex
 lda #12
 sta $16

 lda HarmonicHigh,x
 sta $18
 lda HarmonicAmp,x
 sta $1a
 lda points
 cmp #16
 bcs MaxHarmDone
 lda #12
 sta $15
 lda HarmonicLow,x
 sta $17
 lda HarmonicAmp,x
 sta $19
MaxHarmDone
 rts

ShepardCue
 ldx shepardPhase
 inx
 cpx #45
 bcc ShepardPhaseOK
 ldx #0
ShepardPhaseOK
 stx shepardPhase
 lda #12
 sta $16

 lda ShepardHigh,x
 sta $18
 lda ShepardHighVol,x
 sta $1a
 lda points
 cmp #16
 bcs ShepardDone
 lda #12
 sta $15
 lda ShepardLow,x
 sta $17
 lda ShepardLowVol,x
 sta $19
ShepardDone
 rts

MaxIdle
 lda state
 cmp #2
 beq EndTail
 cmp #1
 bne IdleDone
 lda dy
 cmp #35
 bcc CheckBoltLoom
 cmp #49
 bcs CheckBoltLoom
 sec
 sbc #35
 tax
 lda #4
 sta $16
 lda #20
 sta $18
 lda LoomRamp,x
 sta $1a
 rts
CheckBoltLoom
 lda ry
 cmp #17
 bcc IdleDone
 cmp #51
 bcs IdleDone
 sec
 sbc #17
 lsr
 lsr
 tax
 lda #12
 sta $16
 lda #8
 sta $18
 lda BoltRamp,x
 sta $1a
IdleDone
 rts
EndTail
 lda virtualCue
 beq IdleDone
 dec virtualCue
 lda #12
 sta $15
 sta $16

 lda #11
 sta $17
 lda #7
 sta $18
 lda #2
 sta $19
 sta $1a
 rts
ShotPitch
 byte 8,8,8,8,8,8,24,24,24,24,24,24,8,8,8,8,8,8
HarmonicLow
 byte 11,8,5,14
HarmonicHigh
 byte 7,5,3,9
HarmonicF0
 byte 23,17,11,29
HarmonicAmp
 byte 2,2,2,3
ShepardLow
 byte 31,31,31,31,31,29,29,29,29,29,27,27,27,27,27,25,25,25,25,25,23,23,23,23,23,21,21,21,21,21,19,19,19,19,19,17,17,17,17,17,15,15,15,15,15
ShepardHigh
 byte 15,15,15,15,15,14,14,14,14,14,13,13,13,13,13,12,12,12,12,12,11,11,11,11,11,10,10,10,10,10,9,9,9,9,9,8,8,8,8,8,7,7,7,7,7
ShepardLowVol
 byte 0,0,0,0,0,1,1,1,1,0,1,1,1,1,0,2,2,2,2,0,3,3,3,3,0,4,4,4,4,0,5,5,5,5,0,5,5,5,5,0,6,6,6,6,0
ShepardHighVol
 byte 6,6,6,6,0,5,5,5,5,0,5,5,5,5,0,4,4,4,4,0,3,3,3,3,0,2,2,2,2,0,1,1,1,1,0,1,1,1,1,0,0,0,0,0,0
ShepardControlVol
 byte 4,4,4,4,0,4,4,4,4,0,4,4,4,4,0,4,4,4,4,0,4,4,4,4,0,4,4,4,4,0,4,4,4,4,0,4,4,4,4,0,4,4,4,4,0
LoomRamp
 byte 4,4,3,3,3,2,2,2,2,1,1,1,1,1
BoltRamp
 byte 4,4,3,3,2,2,1,1,1

CheckSpiderShot
 lda dy
 beq SpiderCheckDone
 lda shot
 beq SpiderCheckDone
 lda wave
 and #1
 bne NarrowHitMask
 lda sx
 clc
 adc #2
 sec
 sbc dx
 bcc SpiderCheckDone
 cmp #17
 bcs SpiderCheckDone
 tax
 lda renderReflect
 beq WideHitPlain
 lda WideHitRev,x
 jmp MaskReady
WideHitPlain
 lda WideHit,x
 jmp MaskReady
NarrowHitMask
 lda sx
 clc
 adc #3
 sec
 sbc dx
 bcc SpiderCheckDone
 cmp #9
 bcs SpiderCheckDone
 tax
 lda renderReflect
 beq NarrowHitPlain
 lda NarrowHitRev,x
 jmp MaskReady
NarrowHitPlain
 lda NarrowHit,x
MaskReady
 sta temp
 lda shot
 clc
 adc #6
 sta temp2
 ldx #9
SpiderHitRow
 txa
 clc
 adc dy
 clc
 adc #1
 cmp shot
 bcc SpiderHitNext
 cmp temp2
 bcc SpiderTestMask
 beq SpiderTestMask
 bcs SpiderHitNext
SpiderTestMask
 lda SpiderArt,x
 and temp
 bne SpiderHitFound
SpiderHitNext
 dex
 bpl SpiderHitRow
SpiderCheckDone
 rts
SpiderHitFound
 lda #7
 sta hit
 rts
SpiderArt
 byte $82,$45,$ba,$7c,$3e,$fb,$5c,$26,$41,$82
WideHit
 byte $80,$80,$c0,$40,$60,$20,$30,$10,$18,$08,$0c,$04,$06,$02,$03,$01,$01
WideHitRev
 byte $01,$01,$03,$02,$06,$04,$0c,$08,$18,$10,$30,$20,$60,$40,$c0,$80,$80
NarrowHit
 byte $80,$c0,$60,$30,$18,$0c,$06,$03,$01
NarrowHitRev
 byte $01,$03,$06,$0c,$18,$30,$60,$c0,$80

; Spawn-only gateway uses unused ROM, no extra stack or bank switch.
CaptureSpiderTarget
 sta dx
 ldx wave
 lda ship
 clc
 adc SpiderAim,x
 sta spiderTarget
 lda #0
 sta spiderAge
 jmp SpiderSpawnContinue

NextWave
 byte 4,2,0,1,3 ; physical IDs: Cafe,Duncker,Camouflage,Footsteps,Hering

; AI decisions run in overscan, not the visible raster.
; All five waves preserve one real threat slot and original projectile origin.
TacticalThreat
 lda pattern
 cmp #2
 beq ExistingSource           ; fixed-target spider remains a separate threat
 lda wave
 beq ShieldAttack
 cmp #1
 beq LeadAttack
 cmp #2
 beq ShadowAttack
 cmp #3
 beq FormationAttack
 jmp WoundedAttack
ExistingSource
 ldx source
 lda live,x
 beq ExistingReload
 jmp TacticalCommit
ExistingReload
 jmp Reload
ShieldAttack
 ; First shot in a pair comes from a visibly protected rank if it exists.
 lda pattern
 bne ExistingSource
 lda driftPhaseHi
 bpl ExistingSource
 and #7
 tax
 cpx #6
 bcs ExistingSource
 lda live,x
 beq ExistingSource
 lda style,x
 cmp #15
 bne ExistingSource
 jmp TacticalCommit
ShadowAttack
 ; Camouflaged hunters strike during the dark half of their real 30/30 cycle.
 ; Do not make them freeze or alter the visible color schedule.
 lda rev
 cmp #30
 bcs DirectAttack
 lda #4
 sta attack
 jmp Done
FormationAttack
 ; Coordinated bracket: first shot left of the player, second one right.
 lda ship
 sec
 sbc #8
 ldy pattern
 bne FormationRight
 sec
 sbc #12
 bcs RangeClamp
 lda #0
 beq RangeClamp
FormationRight
 clc
 adc #12
 jmp RangeClamp
LeadAttack
 ; Duncker retains precisely synchronized true movement and background.
 ; Predict 20 clocks in direction of actual held joystick, not last facing.
 lda ship
 sec
 sbc #8
 sta temp
 lda $280
 and #$80
 beq LeadRight
 lda $280
 and #$40
 beq LeadLeft
 lda temp
 jmp LeadClamp
LeadRight
 lda temp
 clc
 adc #20
 jmp LeadClamp
LeadLeft
 lda temp
 sec
 sbc #20
 bcs LeadClamp
 lda #0
 beq LeadClamp
DirectAttack
 lda ship
 sec
 sbc #8
RangeClamp
 cmp #128
 bcc RangeReady
 lda #128
RangeReady
 sta temp
 lda #$ff
 sta temp2
 ldy source
 ldx #5
RangeLoop
 lda live,x
 beq RangeNext
 lda nx,x
 sec
 sbc temp
 bpl RangePositive
 eor #$ff
 clc
 adc #1
RangePositive
 cmp temp2
 bcs RangeNext
 sta temp2
 txa
 tay
RangeNext
 dex
 bpl RangeLoop
 tya
 tax
 jmp TacticalCommit
WoundedAttack
 ; A wounded Hering core receives 20-clock counterattack priority.
 ; Candidate score still depends on real position, not merely HP.
 lda ship
 sec
 sbc #8
 sta temp
 lda #$ff
 sta temp2
 ldy source
 ldx #5
WoundedLoop
 lda live,x
 beq WoundedNext
 lda nx,x
 sec
 sbc temp
 bpl WoundedPositive
 eor #$ff
 clc
 adc #1
WoundedPositive
 pha
 lda live,x
 cmp #1
 bne WoundedUnhurt
 pla
 sec
 sbc #20
 bcs WoundedCompare
 lda #0
 jmp WoundedCompare
WoundedUnhurt
 pla
WoundedCompare
 cmp temp2
 bcs WoundedNext
 sta temp2
 txa
 tay
WoundedNext
 dex
 bpl WoundedLoop
 tya
 tax
TacticalCommit
 stx source
 jmp LiveSource

LeadClamp
 cmp #128
 bcc LeadTarget
 lda #128
LeadTarget
 sta temp
 lda #$ff
 sta temp2
 ldy source
 ldx #5
LeadLoop
 lda live,x
 beq LeadNext
 lda nx,x
 sec
 sbc temp
 bpl LeadPositive
 eor #$ff
 clc
 adc #1
LeadPositive
 pha
 ; Avoid a shot lane if the closest red tile immediately beneath
 ; that eye overlaps the true launch column within eight clocks.
 lda RedStart,x
 sec
 sbc nx,x
 bcs LeadNoWrap
 adc #112
LeadNoWrap
 cpx #0
 beq LeadFirstRed
 clc
 adc #26
 bne LeadActualRed
LeadFirstRed
 sec
 sbc #6
LeadActualRed
 sec
 sbc nx,x
 sec
 sbc #14
 cmp #9
 bcc LeadBlocked
 cmp #$f8
 bcs LeadBlocked
 pla
 jmp LeadCompare
LeadBlocked
 pla
 clc
 adc #32
LeadCompare
 cmp temp2
 bcs LeadNext
 sta temp2
 txa
 tay
LeadNext
 dex
 bpl LeadLoop
 tya
 tax
 jmp TacticalCommit
RedStart
 byte 54,98,62,106,38,82
