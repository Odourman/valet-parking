# Current project state

## 2026-12-29 – FISHSPOTTING BALANCE I

**Latest test candidate, awaiting independent Verification and owner playtest. No merge or release approval.**

- [Candidate branch dot/balance-i](https://github.com/Odourman/valet-parking/tree/dot/balance-i) ([publication commit 4b9ff09](https://github.com/Odourman/valet-parking/commit/4b9ff09ca63e10c66ab261a445fe206a65a8a893)). The ten source blobs match the original local commit `ea5796fec40f8a166905c1fe8e3a8d27d2d5a983` byte for byte. Original ancestry is in the Drive bundle.
- [Delivery report and independent review assignment](https://github.com/Odourman/valet-parking/blob/dot/balance-i/FISHSPOTTING_BALANCE_I.md).
- [Drive delivery folder](https://drive.google.com/drive/folders/1uLgwxbT6DMd2PbuJjXrTM2rvUBPoEqJC) with ROM, video, evidence ZIP, Git bundle and patch.
- Candidate ROM SHA-256 `984648eb42924b353c332b4036e3ae73ed35d0938018070656ba13c2e11e9127`, verified on Drive. 16 KiB F6 NTSC.
- Previous HEALTH OPTIMIZATION I retained unchanged at [Drive](https://drive.google.com/drive/folders/12CYK5nmRl9XgAfqBmsXczdEWg35rWSo2), ROM SHA-256 `42d6b7bcbfa399fbe619274709fb155a986094f82af1e113a7c3f06984b5138a`.
- Actual toolchain SMOKE_PASS, reproducible candidate build, paired input test evidence and complete seven-wave demo. Independent verification and physical/human testing outstanding. Candidate is intended to be more forgiving than typical classic Atari shooters. No new warning audio.

## Historical authorization and initial state (2026-12-26)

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

## Baseline and outstanding gates

- Initial repository infrastructure. No source code or ROM accepted as of this authorization.
- Shared toolchain V1 identity checked against the frozen documentation. The downloaded archive and bootstrap SHA-256 matched. The local bootstrap stopped because xvfb-run is missing (exit 69). No fresh SMOKE_PASS, project-specific test infrastructure or gameplay evidence recorded.
- Resolve using the shared X11 helper/original bootstrap or qualified Actions route before ROM work. Actual SMOKE_PASS remains mandatory.
- No optical effect, full-game playability, timing, physical console compatibility or human perceptual response has yet been established by candidate evidence.

## Next steps

Execute MAIN 02 end-to-end. Record actual test evidence, reproducible build, exact commit and ROM SHA-256, upload verified artifacts to the designated Drive folders, and deliver to MAIN/independent Verification. MAIN release approval remains outstanding.
