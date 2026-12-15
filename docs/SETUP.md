# Setup: fresh machine → working dev environment

Two kinds of machine work on BOTOR:

- **Docs/scripts machine** (any OS): registry, mapping, K1 reference, text mod sources. Needs steps 1–3.
- **Toolkit machine** (where the BG3 Toolkit runs): everything, steps 1–6.

## Pinned versions

Do not update any of these without first testing the new version in a scratch project and logging the outcome in `RISKS.md`.

| Component | Pin | Source of the pin |
|---|---|---|
| Baldur's Gate 3 | Steam app 1086940, build **27290467**, main-menu version **4.1.1.7854485** (`Data/` contains `Patch8_HotFix11.pak`). Pinned by the owner 2026-12-16 | Steam `appmanifest_1086940.acf`; version string from the owner |
| BG3 Toolkit | Steam app 2934770, build **19988805**, `Glasses.exe` version **4.1.1.6931813**. Stock `EditorFramework.dll` sha256 `317c2fac6fa21e30321f8e4be584d44231a267f5c5f4b37f870f7267022c2734` (1,475,072 bytes) | Steam `appmanifest_2934770.acf`; version string read from `Glasses.exe`, 2026-12-16 |
| BG3 Toolkit Unlocked | **Not installed, not pinned.** Nexus Mods, Baldur's Gate 3 mod 12021. Record here: version, file name, sha256 of the downloaded archive and of its `EditorFramework.dll`, and the Toolkit version it states it supports | owner download (Nexus needs a login) |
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

Remote: `git@github.com:tealcofchulak/BOTOR.git` (private, GitHub, SSH). See `STATUS.md` for whether it has been created and pushed yet.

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

**Not done yet (M1.0).** What is known so far, from secondary sources only (the mod page could not be read by automation):

- It is Nexus Mods BG3 mod 12021. It ships a replacement `EditorFramework.dll` for the Toolkit folder; when active, the Toolkit's title bar shows "(Dev)".
- A replacement DLL is tied to a Toolkit build. One source lists a requirement of Toolkit 4.1.1.5854927, which is older than the installed 4.1.1.6931813. **Before installing, read the mod page for the Toolkit version the current file supports.** If it does not match the pinned Toolkit build, stop and log it in `RISKS.md`.

Procedure once the file is downloaded and the version matches:

1. Record the archive's sha256 and the mod version in the pins table.
2. Back up the stock DLL: copy `EditorFramework.dll` in the Toolkit folder to `EditorFramework.dll.stock` (its sha256 must equal the pin above).
3. Copy the mod's `EditorFramework.dll` into the Toolkit folder.
4. Launch the Toolkit; confirm "(Dev)" in the title bar and that level editing is available.
5. In Steam, set the Toolkit to update only on launch: a Toolkit update or "Verify integrity" restores the stock DLL.

### 5a. Running the Toolkit on Linux (this machine)

State on 2026-12-16:

- The Toolkit is a .NET Framework 4.7.1 (WPF) application. Its Proton prefix is `steamapps/compatdata/2934770`, created by Proton-CachyOS (`CachyOS-11.0-100`), using Wine Mono for .NET.
- **Test launch:** `Glasses.exe` started directly with that Proton build and no launch options stayed running for 100 seconds with no crash or unhandled exception in the Wine log. Whether the window is usable (project browser, viewport, saving) has **not** been checked by a human.
- **No Steam launch options are set and none are known to be required.** Do not add any until a concrete failure shows which one is needed; record the failure and the fix here.
- `protontricks` cannot currently target this prefix (it fails reading Steam's `appinfo.vdf`), so prefix tweaks would need another route.
- If the Toolkit misbehaves under Wine Mono (blank panels, crashes in WPF), the usual remedy is real .NET Framework 4.8 in the prefix. Not done; try only if needed and log the result.

### 6. Smoke test (Toolkit machine)

**To be written in M1.0:** create an empty scratch mod, load it in game, confirm vanilla is unaffected.

## Binary assets: Git LFS

Decision: binary mod assets (`.lsf`, `.dds`, `.gr2`, `.wem`, images, level data; full list in `.gitattributes`) are stored with Git LFS.

- Why LFS over a hash manifest: the repo is the only sync layer between machines. A hash manifest would need a second storage location and a fetch step that every chat has to remember; LFS keeps `git pull` sufficient.
- Cost: every machine needs `git-lfs`. The remote is GitHub, which supports LFS with a limited free storage and bandwidth quota; if BOTOR's binaries outgrow it, revisit this decision (logged in `RISKS.md`).
- Sources stay text wherever possible (LSX rather than LSF) so diffs and the registry checker can read them.
- Built `.pak` files are never committed.
- A machine without `git-lfs` must not commit binaries (they would be stored as plain Git objects). The checker prints a warning on such a machine.

## Known machine state

| Machine | OS | Role | Notes |
|---|---|---|---|
| owner's desktop | Linux (CachyOS) | everything: docs/scripts and the Toolkit (under Proton) | Steam library on `/mnt/4tb-NVME/SteamGames`. `git-lfs` 3.8.1 installed 2026-12-16. `gh` not installed. Toolkit starts under Proton-CachyOS; usability not yet confirmed by the owner |
