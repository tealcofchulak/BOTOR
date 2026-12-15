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
| BG3 Toolkit Unlocked | **Not installed: version mismatch (see step 5).** Latest release is **0.2.0** (Nexus Mods BG3 mod 12021, file id 71054, uploaded 2024-09-14, author Siegfre), archive sha256 `8be2b8b0c80524fe5463fcbbcb48860cfa979bab2f6b91daf46a5e4723a0d1db` (1,177,222 bytes). Its page states it requires Toolkit 4.1.1.5854927 | Nexus API, 2026-12-16 |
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

**Blocked on an owner decision (2026-12-16).** Findings:

- Release 0.2.0 ships three whole replacement DLLs for the Toolkit folder: `EditorFramework.dll`, `DialogPlugin.dll`, `DialogPluginUI.dll`. When active, the title bar shows "(Dev)". Levels are loaded via "Show Inherited Levels" in the level browser.
- Those DLLs were built from Toolkit 4.1.1.5854927 (September 2024). The pinned Toolkit is 4.1.1.6931813. A comparison of the files (no code was run) shows the stock DLLs contain many types and members the unlock's copies lack: about 150 names in `EditorFramework.dll`, several hundred in each dialog DLL. Dropping the old DLLs into the newer Toolkit is therefore expected to break it, possibly only in specific panels. **They were not installed.**
- The archive also contains the author's own instructions and changed source for making the same edits to a current Toolkit: six methods and one field in `EditorFramework.IO.FileAccess`, one method in `DialogPlugin`'s `MDialog`, one class in `DialogPluginUI`. `EditorFramework.dll` is a pure .NET assembly; the two dialog DLLs are mixed-mode (C++/CLI) and harder to patch.

Options (owner to choose; see `STATUS.md`):

1. **Re-apply the author's documented edits to the pinned Toolkit's own DLLs**, `EditorFramework.dll` first (level/save write access), dialog DLLs when M7 needs dialogue saving. Recommended.
2. Try the 0.2.0 DLLs as they are on a scratch project, with the stock DLLs backed up. Quick, but a pass proves little.
3. Downgrade the Toolkit to the September 2024 build. Rejected unless 1 fails: it would no longer match the pinned game build.

Whatever is installed: keep the stock DLLs as `<name>.dll.stock` (stock `EditorFramework.dll` sha256 is in the pins table), record the hashes of the installed DLLs here, and remember that a Toolkit update or Steam "Verify integrity" restores the stock files.

### 5a. Running the Toolkit on Linux (this machine)

State on 2026-12-16:

- The Toolkit is a .NET Framework 4.7.1 (WPF) application running under Proton-CachyOS (`proton-cachyos-slr`, prefix version `CachyOS-11.0-100`) with Wine Mono.
- **The Toolkit must share Baldur's Gate 3's Proton prefix**, so it sees the game's `AppData/Local/Larian Studios/Baldur's Gate 3` folder (Mods, PlayerProfiles) and the same Documents folder. Steam gives each app its own prefix by default (`compatdata/2934770` for the Toolkit, `compatdata/1086940` for the game). Set this in Steam → Baldur's Gate 3 Toolkit → Properties → Launch Options:

  ```
  STEAM_COMPAT_DATA_PATH="/mnt/4tb-NVME/SteamGames/steamapps/compatdata/1086940" %command%
  ```

  Adjust the path to the Steam library that holds BG3 on other machines.
- Both apps must use the same Proton build, or the shared prefix gets converted back and forth. Today both resolve to `proton-cachyos-slr`: the game by an explicit setting, the Toolkit by Steam's default. Pin the Toolkit explicitly as well (Properties → Compatibility) so a change of default cannot split them.
- **Tests:** `Glasses.exe` run directly with that Proton build stayed up without a crash or unhandled exception for 100 s in its own prefix and for 75 s in the game's prefix, where it created `Larian Studios/Glasses` next to the game's folder; the prefix version was unchanged afterwards. Whether the window is usable has **not** been checked by a human.
- Do not run the Toolkit and the game at the same time until that has been tried deliberately: they would share one Wine server.
- Steam rewrites its config files when it exits, so set launch options in the Steam UI (or edit `localconfig.vdf` only while Steam is closed).
- `protontricks` cannot currently target these prefixes (it fails reading Steam's `appinfo.vdf`).
- If the Toolkit misbehaves under Wine Mono (blank panels, WPF crashes), the usual remedy is real .NET Framework 4.8 in the prefix. That would now change the game's prefix too, so back it up first. Not done.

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
