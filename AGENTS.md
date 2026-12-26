# Valet Parking — project instructions

## Authority and roles

- The project owner's explicit decisions govern game design and scope.
- MAIN maintains the current project state, records accepted decisions, defines authorized work orders, and reviews evidence.
- Research explores alternatives and reports recommendations. Implementation follows authorized scope. Verification independently checks delivered results where practical.
- Preserve approved versions and their evidence. Record the source commit and SHA-256 for each delivered ROM.
- Do not infer game mechanics from the project name or from another project.

## Atari 2600 toolchain

Use the shared ATARI2600 TOOLCHAIN V1 and check the currently approved version before development or verification. Restore missing tools using the established bootstrap and shared Drive archive. Require an actual SMOKE_PASS before ROM implementation or verification. Prefer local tools; use GitHub Actions if needed. Qualify project-specific emulator instrumentation separately.

For ImageMagick/X11 problems, use the shared atari2600-x11-bootstrap.sh to qualify a functioning X11 backend and run the original bootstrap. Avoid redundant installation and troubleshooting.

## Deliveries

- Keep source code, decisions, build instructions and issues in GitHub.
- Store ROMs, gameplay recordings, research and verification evidence in the designated project Drive folder.
- Document the exact commit, toolchain version, build command, relevant tests and known limitations with each delivery.
- Keep project state current and distinguish proposals from accepted decisions.
- Avoid deleting material until a matching copy, version, destination and access have been verified.

## Current scope

Project infrastructure only. No game design or ROM implementation has been approved in this initial setup. Await the owner's next design or implementation order.
