# FISHSPOTTING – BALANCE I

2026-12-29. Test candidate awaiting independent review. No release, merge, or promotion.

- Exact source commit from the complete Git bundle: `ea5796fec40f8a166905c1fe8e3a8d27d2d5a983` (local branch dot/balance-i).
- Reference source commit: `912eb2113fb9fb1f51712cea3bb91edf838d45c4`.
- ROM SHA-256: `984648eb42924b353c332b4036e3ae73ed35d0938018070656ba13c2e11e9127`.
- Reference ROM SHA-256: `42d6b7bcbfa399fbe619274709fb155a986094f82af1e113a7c3f06984b5138a`.
- [Drive delivery](https://drive.google.com/drive/folders/1uLgwxbT6DMd2PbuJjXrTM2rvUBPoEqJC)
- [Complete original Git history](https://drive.google.com/file/d/1naq1Ec5I21OFk66pqSl0xI4xapLev56y/view)
- [ROM](https://drive.google.com/file/d/1z1OiMm9_gzyQcPA-clfYZOmnGfcwknEa/view)
- [Gameplay (RAM-guided demonstration, 60 Hz)](https://drive.google.com/file/d/1C5OI50kjRLbKkBeww48ibKsxpC1wJzn5/view)
- [Evidence and source archive](https://drive.google.com/file/d/1-ZQEmfMxZeVv3PNLktyQDwrGtIzfb8j0/view)

GitHub's original source commit was unavailable. The GitHub branch is a publication snapshot based on main, with the ten source files byte-identical to the original Git-bundle commit. The bundle preserves original ancestry. Build from the branch root or exact bundle with official ATARI2600 TOOLCHAIN V1 after SMOKE_PASS, using `PATH=/path/to/kit/bin:$PATH python build.py`. Compare game.bin SHA-256.

## Changes

Enemy bolt speed 2.5 to 1.5 vertical units per field on average; longer attack and post-hit recovery intervals; Cafe Wall less aggressive targeting; live replacement for a dead selected attacker; restore one life at wave transition if only one remains (maximum three); reduced Footsteps protection bias at low enemy count; shared projectile bitmap modified; BEST recorded at fatal hit. No new warning sound.

Order: Cafe Wall, Diagonal, Duncker, Footsteps, Camouflage, Scintillating Grid, Hering (internal 3,2,1,0,5,6,4).

## Prior tests

Actual SMOKE_PASS. Two clean identical builds. Candidate 107,469 test fields across eight runs (including targeted reset test); no reported invariant failures. Paired input evidence: random steering deaths 34 to 22, game overs 11 to 5; dodge deaths 37 to 36, game overs 12 to 9; sweep deaths 3 to 3, game overs 1 to 1; sweep's first death nevertheless occurred earlier. All seven waves demonstrated with RAM-assisted steering. RESET during fatal explosion preserves BEST. Physical hardware and human difficulty remain unverified.

## Independent review assignment

Verify exact hashes, source, reproducibility, raster/CPU/stack/RAM timing, input and collisions, audio/optical effects, all wave transitions, attacker replacement, life restore limits, BEST/RESET, projectile shared bitmap and Footsteps shield selection. Compare to historical Atari shooters and use pixel-only / human-like play, including errors and limited reaction time. Judge order and Hering duration. Record reproducible defects and evidence. Preserve both ROMs; no modification or release during independent review.
