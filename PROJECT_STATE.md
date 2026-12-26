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
