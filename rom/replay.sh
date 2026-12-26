#!/usr/bin/env bash
# From an unpacked evidence directory. Put the qualified kit/bin and kit/lib on PATH and LD_LIBRARY_PATH.
set -eu
export SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy
root=$PWD
(cd game && python3 build.py && python3 fixed.py && gcc -O2 -shared -fPIC fixed.c -o fixed.so -ldl && g++ -O3 audit.cpp -o audit)
for name in bright1 reduced5; do
 (cd "$name"
 xvfb-run -a timeout 120 env LD_PRELOAD="$root/game/fixed.so" stella -threads 0 -fullscreen 0 -vsync 0 -video software -autopause 0 -bs F6 -format NTSC -audio.enabled 1 -audio.preset 1 -audio.sample_rate 48000 -tia.zoom 2 -speed .5 -turbo 0 -plr.stats 1 -tv.filter 0 "$root/game/game.bin")
done
mkdir -p evidence
(cd game && REGISTERS=1 ./audit ../bright1/input 0 ../evidence/coords.csv && python3 target.py)
python3 game/verify.py
