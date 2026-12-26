# Current project state

Date: 2026-12-26

## Owner decisions

- MAIN coordinates this Atari 2600 project in the existing repository (Odourman/valet-parking).
- The owner requests an original fixed-screen shooter inspired by the genre, with optical illusions as the highest design priority, and a 16 KiB ROM.
- The owner requests a single continuous ROM Development assignment covering the whole game.
- The common ATARI2600 TOOLCHAIN requirements apply.

## MAIN implementation scope

- Working title: **FALSE SIGNAL!** (provisional; repository name unchanged).
- **Active work order:** [MAIN 02 — Full Game Development I](https://github.com/Odourman/valet-parking/issues/2).
- MAIN authorizes the internal experiment, development, integration, refinement and verification phases defined in MAIN 02 to proceed autonomously after their gates. The implementation target is a complete standard-F6 NTSC product candidate, not an already accepted release.
- The work order is the applicable design/technical scope. Its proposed detailed choices (including control scheme, illusions, waves, normal/reduced effects, and hardware profile) are MAIN design decisions within the owner's delegation, subject to the work order's stated flexibility. Research remains advisory.
- [Research I — optical illusion and 30 tricks](https://drive.google.com/open?id=1wiOYFVEYNx9gQlh_-4VBwfapQBzdGBsw)
- [Research II — historical shooters](https://drive.google.com/open?id=1_2p0misOcgC8CWaAob3QgxBJisQEPzG5)
- [Drive project folder](https://drive.google.com/drive/folders/1tjZQY3Em4-CSyzhzPWYWNePTYhtgbk_m)

## RC1 — submitted for MAIN and independent Verification

[Review PR #3](https://github.com/Odourman/valet-parking/pull/3) · [Verification report and handoff](https://drive.google.com/file/d/1yjSjIkTUkBnGui5Pd8VUpuoRrCEsebid/view) · [ROM](https://drive.google.com/file/d/1tEvbpwz3NAdWN_PA6u1idHGu2pnSZuF8/view) · [Gameplay with audio](https://drive.google.com/file/d/1VihPA5-X1wLojI7f7KwVmPZETs7vwFj5/view) · [Controls comparison](https://drive.google.com/file/d/11llup6G00YnmIY0_kHtBhb2R5EcZf4sD/view) · [Evidence](https://drive.google.com/file/d/1FscuwbHXZ6cJnA9w7B__PKaAOjzlV6Od/view)

Build source 7cce98b9bed27991bf39a45e96c36abef13b3c58. ROM SHA-256 `9c5bd8c922ff28ab9500f7c8f01d7da1eaa09f3f5e7b203ae1f4e76fa70857eb`. Two fresh identical DASM builds. Standard F6, 16384 bytes NTSC, 128 bytes RIOT. V1 SMOKE_PASS via the shared helper and Xorg dummy adapter. See rom/README.md and rom/matrix.md.

Stella reported 262 lines on 110090 post-startup samples. The separate cycle model stepped 110100 intervals. Gopher recorded 4572 debugger frames of 262 lines with three sync lines. Gopher's STICK FIRE command failed. Its full-cycle test supplied initial coordinates for 70 shots. Stella exercised joystick FIRE with no RAM injection. The physical console, perceptual strength and independent review remain open. No release decision or merge.


## RC2 – MAIN III, submitted for playtest and independent Verification (2026-12-26)
RC1 stays frozen. Separate branch `dot/false-signal-rc2-holistic`; build commit `cdb72847ca3172c4f815ad28e8f43e4bb27d699c`; ROM SHA-256 `e21af0ccb159c5f3f4d13e02b1bb2e932fdad4a69309d3adf7811d33b7b7fd1d`.

[ROM](https://drive.google.com/uc?export=download&id=1ogIHwViTB5dbiyq878d2EwXjOBVxtNKW) · [gameplay](https://drive.google.com/file/d/1FkP9D6sDErHYBC0sK1VspBJxmsnLly0u/view) · [report](https://drive.google.com/file/d/1lYu-gjGm2jlMyDfxWSmhrbNFRpRCZc2U/view) · [complete evidence ZIP](https://drive.google.com/file/d/11xWMjNJ9bNIgXNI-k_pBGx-cQIK-Gn-W/view) SHA `f5dd8b865bf8b57b1f3cfa40db6fce5bf26263c43a447bc020e918ef74b9e869`.

Actual SMOKE_PASS, 201982 mature 262-line emulator frames, 100991 stable-state matched pairs. Native controller FIRE qualified; actual full 9599-frame 60Hz video and matching OPTIC/CALM frame audit, no sprite geometry or collision mismatch in 9489 game frames; boss two hits per core, car and straight ground. Footsteps, Drift, Phantom, Ponzo replaces Tilt Grid, False Giant. Human perception (especially Phantom), physical console and independent Verification remain NOT TESTED. No merge or release.


## RC2 – single fixed optical mode, audit follow-up (2026-12-26)
Owner explicitly removed CALM. SELECT inert; PRESS/FIRE title and game-over screens; limited UP focus remains a gameplay resource. No other changes. Build `7409557bcfb29d25fdb88ac54506370f2d1af776`; ROM SHA `600a9f25746c73694372f975eaa5ae8947b763de4ecee26e1fda86508b0f45aa`. Original RC2 remains frozen. Active playtest candidate: [ROM](https://drive.google.com/uc?export=download&id=1TMGasNWgNYXvTFBW88cXdU2Y_cYGDLMJ), [video](https://drive.google.com/file/d/1en8fNWso_3HpOLjbW3VMsQKZezwQ8QyW/view), [deep audit](https://drive.google.com/file/d/16bO8iHNE2WqE_HxZmLEsxaniTFe0UXnd/view), [frame CSV](https://drive.google.com/file/d/1ASQdHwgkoRKKFzvGrcWy0weKJYo8-jMn/view), [evidence ZIP](https://drive.google.com/file/d/1sBRONXIKfzefrCvgNt3DEg96fMikfEB9/view) SHA `2bff296cb87171e126f6f3f13291d88ef64c8206e03c8b1f5cdffdaf175d6331`.
Fresh SMOKE_PASS, 149186 mature frames/74593 paired stable states, no raster errors; all 128 RAM bytes, native PCM, 9489 game images exact against RC2 on identical 9600 input callbacks. SELECT test 58 held frames, no visual/audio change. RC2 deep audit identified 70.91% threat-free time, 52 diver discontinuities in upper-to-lower transition, 8/94 missed attack cues, weak Phantom illusion. Suggestions for attack choreography, rhythm and perceptual redesign are advisory only, no implementation outside mode removal. Human perception and physical hardware pending; no merge or release.

## RC2 – Footsteps Periodic selective playtest candidate (2026-12-26)
Owner explicitly approved the **wave 2 Drift Frame** blue grid / green eyes picture and requested work on wave 1 instead. Preserve wave 2 exactly. Wave 1 uses uniform 4-clock stripes and non-reflected repeating PF, with dark blue $80. No gameplay, controls, audio, or other wave changes. Build 29a67afcb1750c1337b836ab0bf6d329488b5600, SHA-256 `b9e70fbc6be28070a27aff5c699f783da2f8358b40738909952e2eda7a1fb8b0`; branch `dot/footsteps-periodic-rc2`. Prior single-mode RC2 frozen for rollback. Fresh SMOKE_PASS, 168384 mature native emulator frames, 84192 pairs, all 41357 non-wave-1 image hashes and PCM equivalent, 5475/5475 matched edge backgrounds vs 3547/5475 previously. Human perception and physical Atari still not tested. No merge or release.
[ROM](https://drive.google.com/uc?export=download&id=1vLy8lt8DCOY0xPSQp_io-XLKEf4iEaMt) · [gameplay](https://drive.google.com/file/d/1hI2NoaEeqjEnrz8Gx3WfxmaPe8LbhOdz/view) · [side-by-side](https://drive.google.com/file/d/1-RYBsW1lDne36sBVE_YLSfLwjc9QFUDn/view) · [complete evidence ZIP](https://drive.google.com/file/d/1xjBC89wpLGSexdXkWVkkiQXbx-SUf7ef/view) SHA `b43cbf7f77bf01e20f671603d4e31300b583d6959807c004fb85905b2de147e8`.


## RC2 – Chromatic Drift & Phantom (2026-12-26)
User selected Kanizsa B, requested a chromatically clashing background for wave 3 and slower reference frames only in Wave 2. New standalone playtest candidate: build df8285b7bdf45dd32c880d1981716b53f1aff52b; ROM SHA `375c5a3c31ef64a3af0db755e738c35c7f84db22bffd89bd2ca45a3832591a3a`; branch dot/chromatic-drift-phantom. Deep violet $64 / green $C8, yellow eyes unchanged; Drift reference shift every 16 rather than 4 updates, all eye coordinates exact. Footsteps, Ponzo and False Giant visually preserved. Page-contained loop renderer frees 789 bytes in bank3; 8791 bytes unallocated across ROM, 7593 used/reserved. Fresh SMOKE_PASS, 168384 complete 262-line emulator frames, 65261 protected images bit-identical, PCM identical, 3-byte stack. Actual 60Hz video. Prior Footsteps frozen; independent/physical and perceptual testing pending. No merge or release.
[ROM](https://drive.google.com/uc?export=download&id=199OpVzgFvKwX5jIVMgk2pNbCkIPsxsIj) · [gameplay](https://drive.google.com/file/d/1Bw4uacnfm3rYKkebAIzTwdRxrszLcpOr/view) · [comparison](https://drive.google.com/file/d/1EknAG2pKO7XI3IVJLZiJtnRRXAMEZAsd/view) · [evidence ZIP](https://drive.google.com/file/d/1McKNyn7FBzjmiqXQTgfhhEW8O16LxyPB/view) SHA `0ce959c8d48b055e46f2c964cdb3847cd2156b4f3a28f4c4f530f13a1492a129`.


## Inverted Phantom / Drift 8x (2026-12-26)
User requested inverse palette and still slower reference frame only. Green $C8 / violet $64 exact swap, yellow eyes unchanged; 32 ticks per phase. Build 9d4177d318f0aea78804f01593ad5d347b0911fc, ROM SHA `f4263a7b840d022fd520f0b412fa103e301aa3dc74ae297cc0462d78c13b8d8e`. 168384 complete native frames, 65261 protected images and exact PCM; fresh SMOKE_PASS. All exact identities and actual palette inventory in [archive](https://drive.google.com/drive/folders/1pU1kw7diudc784mg3MkgaG9tEXLaN_pk), evidence SHA `084fb550c4db5487f33a069894baf4de2f5a877ac00ba294f59cf69fdfdbbee1`. User subsequently requested five seconds per phase; this candidate is preserved for rollback, not promoted.
[ROM](https://drive.google.com/uc?export=download&id=1NpuF1OWhkkVk5cksfiHg0IQggKyEBzjm) · [video](https://drive.google.com/file/d/1nwp2aH0gpSWqz1TySNJR67bSv9zqNLLm/view) · [palette](https://drive.google.com/file/d/1n8bvQdUyfkV_2DFj4hIp7CA-plwLST1_/view).


## Drift Frame – five seconds (2026-12-26)
User directed exact five-second reference movement and reiterated purple/green inversion in Phantom. Independent 300-rendered-frame phase clock; 4 phases period 1200 frames. Two new visual-only RAM bytes $E2/$E3, 41 code bytes, 8749 ROM bytes free. Inverted Phantom green $C8 / violet $64 remains pixel-identical. Build 0923ea1ce111c40a564fee107ee7c352b38d7e27, ROM SHA `ffa11175ec2ef1ad2e25f134bc1c199021d9000cad90afa2ad5926ce2467141e`, branch dot/drift-five-seconds. 174382 mature callbacks in nine Stella/Gopher pairs; 76889 protected images bit-identical, PCM and eye positions exact. Natural cadence demo records six transitions 1438,1738,2038,2338,2638,2938, 300 apart. V1 actual SMOKE_PASS from same unchanged active workspace. No merge/release/promotion; Inverted 8x and Chromatic preserved. [ROM](https://drive.google.com/uc?export=download&id=1T8WwrjG221_jiMl0nbNMVXbSs782SDrY) · [31s demonstration](https://drive.google.com/file/d/1HVyZz-3ju-EYXxy6DnutT9AKwjpm_0Ku/view) · [gameplay](https://drive.google.com/file/d/1sWyjPhRCYMIIagMLLp2DP1r2J8kXBxIA/view) · [archive](https://drive.google.com/file/d/1Z7EzGQTBU5Y4BSC-XntvXsyEwJ77hz8n/view) SHA `89615fb8b7a9b1bd7950a9fbc80e1727dd0f6da0f45aedb5171873247458ed2a`.


## Drift Frame – eight seconds / violet Phantom (2026-12-26)
User directed exact eight-second phase cadence and explicitly violet background, green contours. Wave2 timer 480 rendered frames/phase, full cycle 1920 frames. Wave3 exact rollback to original Chromatic color rendering (2127 observed hashes identical); yellow eyes unchanged. Build c439e4f1b01191bb4c1e857ed8125cf669e62a56, ROM SHA `3256108b84297d9351c9f96970d7790ce2937a8e78199dbddebc457681c18351`, branch dot/drift-eight-seconds. 176382 mature callbacks across nine pairs, 65261 protected images bit-identical, exact PCM on eight regression tapes, no raster errors, max stack 3; natural 47s demo transitions 1618,2098,2578,3058,3538. Two clean builds and GitHub readback identical, prior actual SMOKE_PASS in same unchanged workspace. 8749 available ROM bytes, same two timer scratch bytes. Five-second and Inverted 8x candidates frozen; no merge/release/promotion. [ROM](https://drive.google.com/uc?export=download&id=1heghrA78jGXMjIA0-Nz0ebVaw3nRJOpJ) · [demo](https://drive.google.com/file/d/14tTm1kRVsTto3F9NgqyfrNlV6jTU3yJ_/view) · [gameplay](https://drive.google.com/file/d/1XEwPoMKW88NZ3FcKpA6DLh2AH_2NAs-S/view) · [archive](https://drive.google.com/file/d/1DL_XDIgDfw-BjIeRqTQtHASMIh2dtktF/view) SHA `32797ee49dedf37ee8563fce809ca1c62d733f43deabbe2cc5f123784f046036`.


## Phantom Pulse (2026-12-26)
User requested diagonal inward/outward animated green corners as rapidly as possible. Eight native poses, phase ping-pong 16 frames (3.75 cycles/s); authentic capture at phase0 has four components, closed pose phase7 one connected component. Two motifs preserve purple $64 backdrop, green $C8 corners, yellow eye art and positions. Eight-second Drift Frame preserved. Build 876baaf758556861215119029b3c816386b150c5, ROM SHA `c62a8272b21b435ee34e1b75bdcaeae70d8c2c903ecdb6b031ca2fae86710bba`, branch dot/phantom-pulse. 176382 complete native callbacks, 76563 protected image hashes exact, PCM exact, zero raster errors, max stack3, fresh SMOKE_PASS. Four visual pointer bytes, 8109 ROM bytes free, 244 in bank3. Data audit shows no unexpected pixels; one intentionally blank positioning row per band clips 4.65% of ideal contour pixels during some intermediate poses, not a physical raster error. Prior eight-second ROM frozen. [ROM](https://drive.google.com/uc?export=download&id=18SBsnD2QheP8F2Wvfx2khUdMvT9DgTrQ) · [demo](https://drive.google.com/file/d/1yTfFRLSs4a-QR-BJmmIk0Sswoh8cXD9n/view) · [gameplay](https://drive.google.com/file/d/1JoY9Dm02MD424RCBeELVMshnFwKdSgYS/view) · [evidence](https://drive.google.com/file/d/1u22ilzqZYPPrNe3opFSTVqeaKx-iv1yl/view) SHA `4c0d5cfbf6e5a9702a8ab4d741790577e601b1652f7e9c811c2c7f4b67b29601`. Human perception/physical independent verification pending. No merge/release/promotion.
