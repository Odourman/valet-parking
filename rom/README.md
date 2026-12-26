# FALSE SIGNAL! RC2 – MAIN III
RC1 remains frozen at build 7cce98b9bed27991bf39a45e96c36abef13b3c58 (SHA-256 9c5bd8c922ff28ab9500f7c8f01d7da1eaa09f3f5e7b203ae1f4e76fa70857eb). RC2 is a development/playtest candidate, not an accepted release.

## Build
Use the shared V1 toolchain after fresh SMOKE_PASS. From rom, run PATH=.../kit/bin:$PATH python3 build.py; standard F6 NTSC, 16384 bytes expected SHA-256 e21af0ccb159c5f3f4d13e02b1bb2e932fdad4a69309d3adf7811d33b7b7fd1d.
Four banks: play, prep, title, field. Python generator generates the PF row tables, HUD, title and standard gateways. Only PF1, PF2, GRP and COLUPF tables are stored, aligned so the highest legal style index cannot cross a page. No cartridge RAM.

## Controls
Joystick 1. Left/right moves the car; FIRE fires upward, held FIRE continues (one shot at a time). SELECT on title/result toggles OPTIC/CALM; UP consumes one of two focus charges. RESET starts a new match. Three lives and repeat five waves at increasing speed. Boss cores require two hits; first damage changes core colour; destroy the core to remove its field. The line under the car is noncollidable.

## Actual emulator tests
The existing RC1 SDL scripts and original verify.py are historical and not valid for RC2. Use the new native.py and actual observer binary from the RC2 evidence package (SHA 82a500026eb13e0c8e5df989b7aaf4b3d252a9b0ccb1bb4b587aa597488d9f9c), plus fixture_frontend.py. Replay input format is RC1 bits 0..5 FIRE, left, right, UP, SELECT, RESET. Run python native.py game.bin tape OUT TAPE, CAPTURE=0 for stress. One startup fragment is not a mature frame. Output RAM, input, scanlines, actual raw BGRA SHA per frame; PCM 31440 Hz stereo 524 samples per mature frame. Natural RAM-informed strategies read RAM only; no RAM writes.
gopher.go is a controller-only harness for the qualified Gopher2600 upstream source 1b07252776ad92011bfcc3cb7a3fae524f5e1133; compile in that module with Go and run ./gopher game.bin TAPE TRACE. BUS=1 audio/timer registers, BUS=2 selected detailed TIA/input/collision I/O with CPU address and beam coordinate. The real controller API uses Fire with boolean data, separate stick direction events; not debugger STICK FIRE. No injected shots.
pixel_audit.py CAPTURE_DIR game.bin game.sym compares actual CALM/OPTIC frames and RAM then calculates visible geometry and collision overlap. audit.cpp is a separate approximate cycle model, not an emulator, and is not counted toward mature-emulator coverage.
See the RC2 report/evidence on Drive for actual results, exact hashes and test limitations. No physical hardware or human perceptual certification.
