# Setup: fresh machine → working dev environment

Two kinds of machine work on BOTOR:

- **Docs/scripts machine** (any OS): registry, mapping, K1 reference, text mod sources. Needs steps 1–3.
- **Toolkit machine** (where the BG3 Toolkit runs): everything, steps 1–6.

## Pinned versions

Do not update any of these without first testing the new version in a scratch project and logging the outcome in `RISKS.md`.

| Component | Pin | Source of the pin |
|---|---|---|
| Baldur's Gate 3 | Steam app 1086940, build **27290467** (`Data/` contains `Patch8_HotFix11.pak`). In-game version string: **TO RECORD in M1.0** | Steam `appmanifest_1086940.acf` on the owner's Linux machine, 2026-12-15 |
| BG3 Toolkit | Steam app 2934770, build **19988805** | Steam `appmanifest_2934770.acf`, same machine |
| BG3 Toolkit Unlocked | **NOT PINNED: open question.** Record version, download source, and file hash here | owner |
| KOTOR 1 | Steam app 32370, build 4143502; `swkotor.exe` hash in `docs/kotor-reference/manifest.json` | extraction run 2026-12-15 |
| Python | 3.10 or newer (developed on 3.14) | |
| PyYAML | 6.x (`requirements.txt`) | |

To stop Steam moving the pins: in Steam, set BG3 and the Toolkit to "Only update this game when I launch it" and launch through the executable rather than Steam, or keep a backup copy of both install folders.

## Steps

### 1. Tools

- Git 2.40+ and **Git LFS** (`git lfs install` once per machine).
- Python 3.10+ available as `python` on PATH (the commit hook calls `python`). On Windows install from python.org with "Add to PATH"; on Debian/Ubuntu install `python-is-python3`.
- Claude Code (the hook and the `/check` and `/handoff` commands live in `.claude/` and load automatically; approve the project hook when Claude Code asks).

### 2. Repository

```bash
git clone <remote-url> BOTOR
```

```bash
cd BOTOR && python -m pip install -r requirements.txt
```

On Arch-based systems install the package instead: `sudo pacman -S python-yaml`.

The remote URL is **not set up yet** (open question in `STATUS.md`). Until it is, the repo exists only on the owner's Linux machine.

### 3. Verify

```bash
python scripts/check_registry.py
```

Expected: `registry OK: ...`. Then:

```bash
python scripts/hooks/precommit_check.py --self-test
```

Expected: `self-test: 30/30 ok`.

### 4. Games (Toolkit machine)

- Install Baldur's Gate 3 and the BG3 Toolkit from Steam at the pinned builds.
- Install KOTOR 1 only if the reference data needs re-extracting (`docs/kotor-reference/EXTRACTION.md`); the extracted tables are already in the repo.

### 5. BG3 Toolkit Unlocked (Toolkit machine)

**To be written and verified in M1.0.** The unlock's version and install procedure have not been confirmed on any BOTOR machine yet, and this document does not guess them. M1.0 records: where it was downloaded, the exact version and file hash, the install steps as actually performed, and how to confirm it is active (level/save/custom-campaign write access available in the Toolkit).

### 6. Smoke test (Toolkit machine)

**To be written in M1.0:** create an empty scratch mod, load it in game, confirm vanilla is unaffected.

## Binary assets: Git LFS

Decision: binary mod assets (`.lsf`, `.dds`, `.gr2`, `.wem`, images, level data; full list in `.gitattributes`) are stored with Git LFS.

- Why LFS over a hash manifest: the repo is the only sync layer between machines. A hash manifest would need a second storage location and a fetch step that every chat has to remember; LFS keeps `git pull` sufficient.
- Cost: every machine needs `git-lfs`, and the remote must support LFS with enough quota. If the chosen host cannot, revisit this decision (it is logged in `RISKS.md`).
- Sources stay text wherever possible (LSX rather than LSF) so diffs and the registry checker can read them.
- Built `.pak` files are never committed.
- A machine without `git-lfs` must not commit binaries (they would be stored as plain Git objects). The checker prints a warning on such a machine.

## Known machine state

| Machine | OS | Role | Notes |
|---|---|---|---|
| owner's desktop | Linux (CachyOS) | docs/scripts; games installed via Steam | `git-lfs` and `gh` not installed as of 2026-12-15. Whether the Toolkit runs here (Proton) is unknown: open question |
