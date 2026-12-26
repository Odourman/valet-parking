# FALSE SIGNAL! RC2 – enkelspel (OPTIC-only)
Owner decision 2026-12-26: CALM is removed. There is only one game. The titles say PRESS FIRE; SELECT does not select a mode. The existing limited UP focus pulse remains an independent gameplay resource, unchanged. RC2 is frozen as reference; no merge or release.

Build with official Atari V1 after actual SMOKE_PASS. From rom, run python3 build.py with DASM in PATH. Standard F6 16,384 bytes NTSC, SHA-256 600a9f25746c73694372f975eaa5ae8947b763de4ecee26e1fda86508b0f45aa.

Bank0 SELECT path no longer has a mode assignment; six deliberate assembly padding bytes retain gameplay branch placement for exact sound timing. The former RAM byte $81 is reserved zero after cold clear; used only as cycle-neutral OR with pulse in prep. Bank2 has only two title panel tables, title and result, with centered PRESS/FIRE. All gameplay including UP, all optical waves, attack behavior, scoring, collision, car and audio preserved. 
Use native.py and gopher.go as described in RC2 source/verification. Archived CALM input and comparison are historical verification evidence, not a feature. For same input (no SELECT), actual 9600 callbacks: all RAM, raw PCM and every gameplay image identical to RC2. 110 non-game images differ. Fresh paired native runs and SELECT inertness in evidence.
