# VALET PARKING — AUDITORY LAB I
Utvecklings-ROM för isolerade perceptuella experiment. Inte integrerat i spelet.
4 096 byte, Atari VCS NTSC 4K. Inga externa samples, MIDI, melodier eller ljudsyntes.
SELECT går till nästa test (1–7), FIRE växlar CONTROL/ILLUSION.
Ingen CALM-inställning införs i själva spelet.

## Testernas egenskaper
| Test | CONTROL | ILLUSION |
|---|---|---|
| 1 Continuity | ton, tyst avbrott, ton | exakt samma tonavbrott fyllt av TIA poly9-brus |
| 2 Streaming | H–L–H–paus med närliggande frekvenser | samma timing, mycket större frekvensavstånd |
| 3 Flash | en fysisk liten grå flash, ett pip | identisk fysisk flash, två pip |
| 4 Looming | konstant tonhöjd, omvänd avtagande amplitudkurva | konstant tonhöjd, stigande amplitud |
| 5 Missing F0 | faktisk grundton ca 218 Hz | ca 437 Hz och 655 Hz, avsedd saknad grundton |
| 6 Shepard | en stegrad ton med hörbar återställning | två oktavseparerade toner, överlappande amplitudkurva |
| 7 Risset | ett accelererande klicklager, återställning | två klicklager i exakt 1:2-förhållande, crossfade och fasöverföring vid återställning |

Kontroll/illusion är hypoteser och fysiska stimuli. De sju upplevelserna kan inte bekräftas av emulatorn eller spektrumanalysen. Testa med mänskliga lyssnare på måttlig ljudnivå; flash är ett litet område, inte helskärmsflicker.

## Native resultat
- SHA-256: `5fe21327d333ae7e68e4839691828fe72d1be1734d75e255ac5051ba200b8fad`.
- Stella 10 179 kompletta frames, alla 262 raster; startup-fragment 36.
- Gopher2600 10 179 kompletta frames, alla 262 raster; startup-fragment 35.
- Samma test/mode i alla 10 180 callbacks mellan emulatorerna. Clock-epoch skiljer upp till en callback (Gopher kan ta RAM före ökning). Buslogg verifierar audio-schemat 10 179/10 179 kompletta updategrupper; sista ofullständiga grupp vid stopp exkluderas.
- Faktisk Gopher TIA AUDC/AUDF/AUDV-logg; högsta kombinerade AUDV 8/30. Stack högst 4 byte ($FC–$FF, SP=$FB). Inga bankbyten.
- Observer SHA-256 82a500026eb13e0c8e5df989b7aaf4b3d252a9b0ccb1bb4b587aa597488d9f9c.
- Faktisk PCM 31 440 Hz, 524 stereosamplingar per komplett frame, 5 333 796 samplingar; topp 13 796/32 768 (−7,5 dBFS), ingen klippning.
- 14 fristående faktiska 60 fps H.264/AAC MP4-klipp (720 frames/12 s vardera), samt FULL_LAB 10 179 frames/169,65 s. Ingen interpolation.
- Flash: 90-frame period (1,5 s), en fysisk enbildsflash med 16 native pixlar; exakt samma 128 pixlar i uppskalad 640×456 i båda lägen. Två pip separerade med en tyst frame (exakt startintervall 3 frames = 50 ms). Flash marker 4 rasterrader hög.
- Renderade bildhashar konstanta inom test/mode; exakt en alternativ hash för fysiska flashen.
- Missing F0: fysisk grundton 218 Hz; illusionens starkaste FFT peaks 654/437 Hz. Restenergi runt 218 Hz i mixen −25,05 dB mot illusionens största peak, alltså inte perfekt frånvarande. Test med volym 1/1 gav −33,1 dB men RMS 1451; 2/2 gav −27,8 dB, RMS 2732; 3/3 gav −24,6 dB, RMS 3872. Val 3/3 för hörbarhet mot kontroll. Rapportera skillnaden mellan TIA-registren (ingen explicit f0) och PCM (svag intermodulationsrest).
- Continuity: native brusprov med AUDF 1/3/7/11/15/21/31, RMS band 650–1050 Hz: 1223/1685/1986/2349/2693/2510/832 vid AUDV6. Val 15, volym8, tonvolym4 för starkare maskering. Ingen mänsklig lyssning verifierad.
- Shepard exakt oktav genom divisorer (32,30,…16) och (16,15,…8); endast nio möjliga monotona steg av denna exakta typ inom vald registerzon, amplitud i 8 steg. Approximativ effekt, inte fysisk kontinuerlig glissando.
- Risset fasackumulatorer med tempoinkrement 9,10,11,12,13,15,16,18 och exakt dubbla inkrement i det andra lagret; 240-frame/4 s period, låg fas överförs till hög puls vid gränsen. Kvantiserad 60 Hz trigger; inte kontinuerlig analog tempoacceleration.

## Reproduktion
Verifiera verktygsidentitet med gemensamma ATARI2600 TOOLCHAIN V1. Färsk SMOKE_PASS från aktuell gemensam körning ligger i evidence.
Bygg `python source/make.py` från source-katalog (DASM-sökvägen är lokal men kan anpassas till godkända binären). Verktyget genererar assembled.asm från lab.asm och statiska 40-cell PF-textpaneler. Samma ROM erhålls från DASM assembled.asm -f3 -olab.bin. Använd observer-final.so från den kvalificerade projektmiljön. Kör `record.py lab.bin final-recorded` där source/observer-final.so ligger och därefter clips.py; audit.py analyserar loggar. Gopherreplay byggs från gopher.go med gemensam källversion och körs `BUS=1 ./gopher lab.bin final-recorded/tape.bin final-gopher.tsv`. Ingen produkt-ROM förändras.
