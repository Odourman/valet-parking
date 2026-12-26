# FALSE SIGNAL! – FOOTSTEPS PERIODIC
26 december 2026. **Speltestkandidat, utvecklarverifierad. Ingen merge, release eller produktpromotion.**

Ägarbeslut: den bild med blått rutmönster och gröna ögon var våg 2 (Drift Frame), som ska bevaras exakt. Ägaren gav därefter mandat att fortsätta med våg 1, Footsteps. Ingen ändring av övriga vågor eller spellogik.

## Identitet
- Fryst referens: RC2 OPTIC ONLY, SHA-256 `600a9f25746c73694372f975eaa5ae8947b763de4ecee26e1fda86508b0f45aa`, commit 7409557bcfb29d25fdb88ac54506370f2d1af776. Fryst arkiv på Drive: 1sBRONXIKfzefrCvgNt3DEg96fMikfEB9.
- Kandidat: `FALSE_SIGNAL_FOOTSTEPS_PERIODIC_NTSC.bin` (NTSC F6, exakt 16384 byte), SHA-256 `b9e70fbc6be28070a27aff5c699f783da2f8358b40738909952e2eda7a1fb8b0`.
- Byggcommit **29a67afcb1750c1337b836ab0bf6d329488b5600**, separat branch dot/footsteps-periodic-rc2. Två rena DASM-byggen + tredje exakt återbyggnad från GitHub på detta commit. Byteidentiska.
- Godkänd gemensam toolchain ZIP b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b; X11-helper 9f9ea24ba4455e2def84802a656775fabded7c90c19975fad296593804427c37. Ny faktisk SMOKE_PASS. Stella-observer exakt tidigare kvalificerad binär 82a500026eb13e0c8e5df989b7aaf4b3d252a9b0ccb1bb4b587aa597488d9f9c. Gopher2600 upstream 1b07252776ad92011bfcc3cb7a3fae524f5e1133.

## Vetenskaplig mekanism
Anstis, Footsteps/Inchworms: https://pubmed.ncbi.nlm.nih.gov/11515952/ och https://pubmed.ncbi.nlm.nih.gov/15183684/. Korrekt Footsteps-geometri har två lika snabbt rörliga mål vars bredd är en hel svart/ljus period. Fram- och bakkant möter då samma luminansfas; kontrasten växlar i motsats för ljusa och mörka mål. Basen blandade 4/8 färgklockors ränder för 8-klockors mål samt speglade ett 20-celligt playfield vid mittlinjen. 8-klockors ränder skapar i stället olika kantförhållanden. Den speglade skarven skapade en extra bred rand.

Kandidaten använder ett kontinuerligt 4+4 cc-raster, 20 lika periodiska celler per halva, inklusive PF0; andra halvan upprepar första endast i Footsteps. Målbredd 8 cc, positioner, rörelseschema, form, träffmask, attack och styrning exakt bevarade. Gul TIA $2E (#EAC254), ljusgrå PF $0C (#D2D2D1), svart $00 oförändrade. Mörkblå $82 (#12139D) -> $80 (#00008A) för lägre luminans mot svart. RGB från faktiska Stella-bilder; fysisk komposit kan ge andra värden.

Efter utvärdering av uniform, stagger, deep, deep-stagger, bright-seam, bright-seam-deep, seamless och seamless-deep med/utan sidpadding: uniform 4 cc förbättrade mätvillkor men hade kvar spegelsöm. Deep mörkblå förstärker kontrastmodulation. Fullt upprepat PF eliminerade sömmen; ett första försök flyttade ShipPos-grenen över en 256-bytegräns, vilket ändrade bilens faktiska X. Avvisat. Fyra överhoppade paddingbyte flyttade loopen till samma sida och återställde exakt position; nästa råbildsanalys fann dock åtta cyanpixlar i y28 från HUD-ink i första positioneringsluckan. Avvisat. Slutlig extra COLUPF-nollställning före första luckan: noll sådana pixlar och noll andra färg- eller positionsavvikelser. Försöken och råa 1200-callbacksprover finns i archive.

## Faktiska mätningar
Hel video 9 599 mogna 60 Hz-bildrutor, samma controller-only inputband som fryst referens, 2 932 Footsteps-frames. 5 475 rena kantobservationer per kandidat; 7 prov undantagna eftersom den synliga projektilen täckte en av mätpunkterna. Geometrin följande:
| Mätning | Före | Efter |
|---|---:|---:|
| Samma bakgrundsfas på motsvarande sidor av båda målkanterna | 3547/5475 (64,8 %) | 5475/5475 (100 %) |
| Mål utan någon punkt >= 2:1 kontrast mot underliggande bakgrund | 82/5482 | 0/5482 |
| Min antal av åtta färgklockor med >= 2:1 kontrast | 0 | 4 |
| Samtidigt levande par med exakt samma X | 2344/2344 | 2344/2344 |
Mätningarna är geometriska och fotometriska, inte mänskliga perceptuella betyg. Inga påståenden om verifierad illusionsstyrka på fysisk bildskärm.

## Regression
8 återspelningar á totalt 84 200 callbacks i Stella och 84 200 i Gopher (168 384 kompletta mogna frames, startup-fragment exkluderade). 84 192 mogna par; inga 261/263/andra avvikande hela frames. Gopher och Stella matchar alla RAM-fält utom tidigare kända HUD-scratch (91,92) och stack (125–127); inga guardavvikelser $E2–$FC. Max stack 3 byte, enbart etablerade bankgateways. Inga nya permanenta RAM-byte. Jämfört med exakt fryst Stella-bas under samma inputs: endast ink-offset 45,47,49 ändras $82->$80, även stale färgscratch vid titel/övergång. Samtliga 8 råa PCM-filer byteidentiska. 41 357 bilder utanför våg 1 pixelidentiska i de åtta testbanden, bland annat varje renderad Drift Frame-bild med ny ROM. Hel film: varje raw frame SHA verifierad, noll ändrade bildpixlar utanför Footsteps övre band y29–148; inom bandet endast grå/svarta mönstret och den avsiktliga blå nyansen, inga förflyttningar av aktiva objekt. 9599 dekodade MP4-frames kontrollerade mot råa data, RGB-medelfel 0,174/255, högsta per-frame medelfel 0,474/255. All TIA PCM oförändrad; video AAC komprimerad. Full video 159,983 s, 60/1, H.264 + AAC; före/efter 720 frames och 12 s, ljud från kandidatens faktiska emulering.

ROM-byteskillnad per bank 0/464/0/807 (kod- och tabellrelokering), oförändrad storlek. Bank 3 tabell PF0Style vid F3E7, 24 byte, slutar före Zero F400, endast en byte kvar i lokala utrymmet; slutet av tabellbanken fortfarande Ff60 (96 byte före FFC0). I prep används en redan faslokal temp-byte för CTRLPF, 12 extra CPU-cykler före väntan; ytterligare PF0-inställning 7 cykler per band i tom positioneringsrad och COLUPF-rensning 3 cykler i lucka, första HUD-städning 4 extra cykler. Inga extra instruktioner i de aktiva 16 rasterraderna per band. Gopher riktad registertrace f90: PF0 $50 för laddad rand på föregående svart gaprad, COLUPF svart innan inställning; PF1 på beam 4/7 och PF2 25/28, exakt ursprunglig tidsposition. GRP1 beam -59. TIA- och kollisionsevidens i logg. Två först avvisade versioner med verkliga pixelavvikelser bevaras.

## Reproduktion
Från source/ med godkänd DASM i PATH: python build.py, jämför SHA med kandidat. Kör native.py game.bin tape OUT TAPE. Rå BGRA 160x228, callback f = videoframe f-1 efter startup. Se fryst RC2-arkivs REPRODUCE.txt för observer och Gopher-kompilering. qualify.py, raw_audit.py och paired_audit.py i detta arkiv återanvänder referensunderlaget, som kan hämtas från frysta arkivet ovan. H.264-videon är faktiskt native-replay, inga interpolerade bilder. 
## Begränsningar och nästa steg
Mänsklig upplevelse av fartillusionen kräver speltest, helst användarens RetroN 77. Inget fysiskt hårdvarutest eller oberoende slutverifiering. Ingen ny attackbalans, inget CALM. Drift Frame låst enligt ägaren; om ägaren gillar Footsteps-kandidaten bör nästa avgränsade grafiska uppgift vara Phantom Contours (våg 3), där Kanizsa-mekanismen behöver tydligare inåtpassade hörn. Tidigare frysta versioner bevaras.
