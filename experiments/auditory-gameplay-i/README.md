# VALET PARKING — AUDITORY ILLUSIONS I
27 december 2026. Separat speltestexperiment, inte ny godkänd huvudversion. AUDIO CUES och EDGE AI bevarade.
- Illusion ROM SHA-256: 5721d09e156c3538673b72c1071e8d5184f8594a51449f5221fdf4494cf1dec9
- Kontroll-ROM SHA-256: fbb0a77ee63cfad03ef68a1c376846884999b427cab7c02103dfae23719dd05f
NTSC F6 16 384 byte. Exakt samma optik och spelmekanik. Endast ljud skiljer.

Källcommit illusion: 4d7d20d2b01cc1a6ca49a9ca141ee2194f716ac7
Källcommit control: 7b2fff20e581fa39373ac5dc31e6dee90f8ed2c1

## Urval från LAB I
Två lovande, kortvariga stimuli valdes, med varsin vetenskaplig kontroll i separat ROM (inget CALM-läge eller ändrad optik).
1. **Looming:** när en riktig spindel närmar sig golvet (dy 48→35) tillkommer kort ton med stigande amplitud. AUDC1=4, AUDF1=20 (ca 748,6 Hz), AUDV1 1→4. Kontroll har exakt samma rörelse, tonhöjd, durationsfönster, men fallande amplitud. Bara när FX-kanalen annars skulle vara ledig; original skott, träff, död och prioriterade FX förblir oförändrade. 1 232 native Gopher registerobservationer per variant: smart 700, idle 532. I verklig video stiger median RMS på kanal 1 från ca 1050 vid dy48 till 3852 vid dy35. En vanlig volymökning bevisar inte enligt Neuhoff att en verklig looming-bias upplevs; den fallande kontrollen är för jämförelsen.
2. **Missing fundamental:** efter den ordinarie Game Over-effekten, ett separat 12-frame (0,2 s) akustiskt efterslag. Inte bakgrundsmusik. Båda kanalerna AUDC12, AUDF11/7, AUDV2/2; kontroll en fysisk 218 Hz signal AUDC12, AUDF23, AUDV4. Native monomix: 436,6 och 654,8 Hz är starkast, rest vid 218 Hz −27,65 dB relativt starkaste linje; inga anspråk på fullständig fysisk frånvaro. Kontrollens starkaste peak 218,3 Hz. Native 108 2-kanals tail-rader och motsvarande 108 kontrollrader i smart/idle. Gamla dödssignalen hörs först, sedan den nya 0,2s-signalen. Vid omstart rensas tillstånd.
Välj dessa framför övriga experiment eftersom de inte behöver ändra gameplay, inte riskerar att vilseleda om synlig projektil, inte kontinuerligt upptar båda kanalerna och kan avbrytas av viktig FX. Continuity/streaming/Risset/Shepard är separata demonstratorer i labben; sound-induced flash bara liten isolerad labbmarkerare.
Inga påståenden om subjektivt upplevd illusion utan mänsklig testning. Ingen extern ljudkälla eller efterbearbetad syntes. All ljudgenerering sker i TIA.

## Teknik och verifiering
Färsk faktiskt SMOKE_PASS från LAB/EDGE AI gemensam toolchain. Båda experimenten byggdes två gånger byteidentiskt. Illusion: 133 986 mogna faktiska Stella/Gopher-frames ur sju olika styrband; separat control: 48 996 mogna frames ur två styrband. Samtliga 262 rasterrader. 67 000/67 000 Stella pixelhashar exakt lika AUDIO CUES, 24 500/24 500 control. RAM-delta $D4 (ny cue-timer i tidigare ledig byte), Stella stacksparad returadress. Existerande sound/points/tone/queuedThreat RAM identiskt. Samma gameplay och kollisioner. Gopher 3 bytes max stack. Kritisk wait före overscan-övergång på smart/idle: min INTIM 19 (inte överskriden timer; under just dessa observerade prov), bankväxlingar lagliga. Bank0 slut $F6CB (illusion), $F6C5 (kontroll); övriga tre banker identiska i renderings- och spelkod, men exakt ett byte per bank ändrat vid $FFDC (Boot-gatewayns måladress $F34D→$F351). Ingen extra RAM fysiskt, en tidigare oanvänd byte används. Ingen timerändring.
Fullständiga verkliga emulerade jämförelsevideor, 7 160 konsekutiva frames @60Hz, 119,333 s vardera, samma styrband, alla fem banor och faktiskt Game Over. Original TIA-PCM från respektive ROM, synkroniserat via callback och kumulativ samplingsräkning, inte efterhandsljud. Game Over tail f7155–7166 (videoindex 7115–7126). Inga pixelavvikelser mellan dessa replay-banor. INTEGRATION_PCM_AUDIT.json innehåller FFT/RMS från faktisk PCM. INTEGRATION_BUS_AUDIT.json innehåller verkliga TIA-write counts och min INTIM.
Fysisk RetroN 77/originalhårdvara, mänsklig lyssning och oberoende slutgranskning kvarstår. Ingen merge, release eller promotion. 

REV1: bankjämförelsen förtydligad med exakt binärdiff: illusion 1472/1/1/1, kontroll 1467/1/1/1 ändrade byte per bank mot AUDIO CUES. Ingen raster- eller spelgrafikskillnad.

Full delivery and evidence: https://drive.google.com/drive/folders/10G5I7M3uA1rWl78qZR94_Sv6-zvUvidn
Build illusion from this directory with `python build.py` using approved DASM. To build control, use `control-play.asm` as `play` in a separate directory. Do not merge this archive branch.
