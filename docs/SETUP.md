# Setup: fresh machine → working dev environment

Two kinds of machine work on BOTOR:

- **Docs/scripts machine** (any OS): registry, mapping, K1 reference, text mod sources. Needs steps 1–3.
- **Toolkit machine** (where the BG3 Toolkit runs): everything, steps 1–6.

## Pinned versions

Do not update any of these without first testing the new version in a scratch project and logging the outcome in `RISKS.md`.

| Component | Pin | Source of the pin |
|---|---|---|
| Baldur's Gate 3 | Steam app 1086940, build **27290467**, main-menu version **4.1.1.7854485** (`Data/` contains `Patch8_HotFix11.pak`). Pinned by the owner 2026-12-15 | Steam `appmanifest_1086940.acf`; version string from the owner |
| BG3 Toolkit | Steam app 2934770, build **19988805**, `Glasses.exe` version **4.1.1.6931813**. Stock `EditorFramework.dll` sha256 `317c2fac6fa21e30321f8e4be584d44231a267f5c5f4b37f870f7267022c2734` (1,475,072 bytes) | Steam `appmanifest_2934770.acf`; version string read from `Glasses.exe`, 2026-12-15 |
| Toolkit unlock | **BOTOR's own patch of the pinned `EditorFramework.dll`** (`tools/toolkit-unlock/`), installed 2026-12-15 on the owner's desktop. Installed `EditorFramework.dll` sha256 `17560938215cc86511d70113dce07f07ffc588456321b324f61a8eb9c491605a`; `BotorToolkitUnlock.dll` sha256 `a87166be84ef2afc5b6e17c1d12fd9396318dd9e3d15f8f6baac525e1f14691d` (rebuilt 2026-12-15 with the configuration fix); stock kept as `EditorFramework.dll.stock` | `tools/toolkit-unlock/README.md` |
| BG3 Toolkit Unlocked (reference only) | Release 0.2.0, Nexus Mods BG3 mod 12021, file id 71054, by Siegfre; archive sha256 `8be2b8b0c80524fe5463fcbbcb48860cfa979bab2f6b91daf46a5e4723a0d1db`. **Not installed**: built from Toolkit 4.1.1.5854927. Its documented edits are what BOTOR's patch re-applies | Nexus API, 2026-12-15 |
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
- **Install the game's "Baldur's Gate 3 Toolkit Data" DLC** (Steam app 2956320): Steam → Baldur's Gate 3 → Properties → DLC → tick it. It puts the editor data into the game's `Data` folder, including `Data\Editor`. Without it the Toolkit rejects the game's data path ("Please enter a valid data path for the game!"): its settings check is literally "does `<data path>\Editor` exist". The Toolkit application (app 2934770) does not include this data. If the DLC is not listed, add it to the account from its store page first.
- Data path to enter in the Toolkit on the owner's desktop: `S:\steamapps\common\Baldurs Gate 3\Data` (the prefix maps `S:` to `/mnt/4tb-NVME/SteamGames`).
- Installing the DLC must not move the game off its pinned build: check the build id in `appmanifest_1086940.acf` before and after.
- Install KOTOR 1 only if the reference data needs re-extracting (`docs/kotor-reference/EXTRACTION.md`); the extracted tables are already in the repo.

### 5. Toolkit unlock (Toolkit machine)

Owner's decision (2026-12-15): do not install the "BG3 Toolkit Unlocked" 0.2.0 DLLs, because they were built from an older Toolkit and do not match the pinned one. Instead, re-apply the mod author's documented edits to the pinned Toolkit's own `EditorFramework.dll`.

1. Close the Toolkit.
2. Run:

   ```bash
   tools/toolkit-unlock/patch.sh install "<Toolkit folder>" "<empty work folder>"
   ```

   It checks the stock DLL against the pinned hash, keeps it as `EditorFramework.dll.stock`, and installs the patched DLL plus `BotorToolkitUnlock.dll`.
3. Record the two printed hashes in the pins table (they differ per build).
4. Launch the Toolkit. Expected: "(Dev)" in the title bar; levels listed after "Show Inherited Levels" in the level browser.
5. To undo: `tools/toolkit-unlock/patch.sh restore "<Toolkit folder>"`.

What the patch changes, what it does not (the dialogue DLLs, needed at M7), and what to do after a Toolkit update: `tools/toolkit-unlock/README.md`. A Toolkit update or Steam "Verify integrity" silently restores the stock DLL.

### 5a. Running the Toolkit on Linux (this machine)

State on 2026-12-15:

- The Toolkit is a .NET Framework 4.7.1 (WPF) application running under Proton-CachyOS (`proton-cachyos-slr`, prefix version `CachyOS-11.0-100`) with Wine Mono.
- **The Toolkit must share Baldur's Gate 3's Proton prefix**, so it sees the game's `AppData/Local/Larian Studios/Baldur's Gate 3` folder (Mods, PlayerProfiles) and the same Documents folder. Steam gives each app its own prefix by default (`compatdata/2934770` for the Toolkit, `compatdata/1086940` for the game). Set this in Steam → Baldur's Gate 3 Toolkit → Properties → Launch Options:

  ```
  PROTON_ENABLE_WAYLAND=0 PROTON_ENABLE_HDR=0 STEAM_COMPAT_DATA_PATH="/mnt/4tb-NVME/SteamGames/steamapps/compatdata/1086940" %command%
  ```

  Adjust the path to the Steam library that holds BG3 on other machines.
- Both apps must use the same Proton build, or the shared prefix gets converted back and forth. Today both resolve to `proton-cachyos-slr`: the game by an explicit setting, the Toolkit by Steam's default. Pin the Toolkit explicitly as well (Properties → Compatibility) so a change of default cannot split them.
- **Tests:** `Glasses.exe` run directly with that Proton build stayed up without a crash or unhandled exception for 100 s in its own prefix and for 75 s in the game's prefix, where it created `Larian Studios/Glasses` next to the game's folder; the prefix version was unchanged afterwards. Whether the window is usable has **not** been checked by a human.
- Do not run the Toolkit and the game at the same time until that has been tried deliberately: they would share one Wine server.
- Steam rewrites its config files when it exits, so set launch options in the Steam UI (or edit `localconfig.vdf` only while Steam is closed).
- `protontricks` cannot currently target these prefixes (it fails reading Steam's `appinfo.vdf`).
- **Wayland is switched off for the Toolkit** (owner's instruction). This machine sets `PROTON_ENABLE_WAYLAND=1` and `PROTON_ENABLE_HDR=1` globally; Proton-CachyOS drops its Wayland driver again when the variable is `0`, so the launch option above puts the Toolkit on X11 (XWayland). Applied by the owner in Steam on 2026-12-15.
- **Black menus fix.** Under Wine Mono the Toolkit's WPF menus and popups stayed black until the mouse passed over them (owner's report, 2026-12-15). WPF hardware acceleration is switched off in the shared prefix, which Wine Mono's WPF renderer honours:

  ```
  wine reg add "HKCU\Software\Microsoft\Avalon.Graphics" /v DisableHWAcceleration /t REG_DWORD /d 1 /f
  ```

  run with Proton's Wine and `WINEPREFIX=<compatdata>/1086940/pfx` while the game and Toolkit are closed. It only affects WPF user interface drawing (the Toolkit's panels and Larian's launcher), not the 3D viewport or the game. Undo by deleting the value. If menus are still black, the next thing to try is adding `WINEDLLOVERRIDES="d3d9=b"` to the Toolkit's launch options (Wine's own Direct3D 9 instead of DXVK for WPF).
- **.NET in the prefix.** The Toolkit asks for .NET Framework 4.7.1 (`Glasses.exe.config`); 4.8 is its in-place replacement. Out of the box the prefix has Wine Mono 11.3 instead. The owner wants Microsoft's .NET Framework (2026-12-15).
  - **Why the installer fails on this machine:** Proton-CachyOS is installed system-wide in `/usr/share` (root-owned). In the prefix, files under `drive_c/windows/Microsoft.NET` (`fusion.dll`, `ngen.exe`, `diasymreader.dll`, ...) are symlinks into that read-only install. Microsoft's installer cannot overwrite them: its MSI log shows `Failed to extract cabinet: netfx_core.mzz`, Wine logs `err:msi:extract_cabinet FDICopy failed`, and winetricks reports installer status 67.
  - **Working procedure (verified on a copy of the prefix, 2026-12-15: result `Version 4.8.03761`, Wine Mono gone, `mscoree` set to native):**
    1. Close the game and the Toolkit. Copy `compatdata/1086940` as a backup.
    2. Set `WINEPREFIX=<compatdata>/1086940/pfx`, `WINE=<proton>/files/bin/wine`, `WINESERVER=<proton>/files/bin/wineserver`, `PROTON_ENABLE_WAYLAND=0`.
    3. `winetricks -q remove_mono win7`
    4. Replace every symlink under `drive_c/windows/Microsoft.NET` with a real, writable copy of its target.
    5. Run `dotNetFx40_Full_x86_x64.exe /q /c:"install.exe /q"` (from `~/.cache/winetricks/dotnet40`).
    6. Run `ndp48-x86-x64-allos-enu.exe /sfxlang:1027 /q /norestart` with `WINEDLLOVERRIDES=fusion=b` (from `~/.cache/winetricks/dotnet48`).
    7. `winetricks -q mscoree=native win10`
  - Plain `winetricks -q dotnet48` fails here unless step 4 is done between its Mono removal and its .NET 4.0 step.
  - **Live prefix converted 2026-12-15** with this procedure: `.NET Framework 4.8.03761`, Wine Mono removed, `mscoree` native, prefix version unchanged (`CachyOS-11.0-100`), Toolkit configuration and game profile folders intact.
  - A Proton update (new prefix version) may restore the symlinks or reinstall Wine Mono. After any Proton change, check `Version` under `HKLM\Software\Microsoft\NET Framework Setup\NDP\v4\Full` and repeat the procedure if needed.
  - **Not yet known:** whether the Toolkit, Larian's launcher and the game run correctly on Microsoft .NET in this prefix, and whether it changes the viewport problem.
- `protontricks` 1.14.1 does not work on this machine: Steam keeps its app cache in `appcache/appinfo/` and protontricks looks for `appcache/appinfo.vdf`. Use `winetricks` directly with Proton's Wine (`WINEPREFIX=<compatdata>/1086940/pfx WINE=<proton>/files/bin/wine WINESERVER=<proton>/files/bin/wineserver`).
- **Prefix backups:** `compatdata/1086940.bak-2026-12-15-pre-dotnet48-live` is the prefix immediately before the .NET 4.8 conversion (Wine Mono, Toolkit configured); restore it to go back to Wine Mono. `compatdata/1086940.bak-2026-12-16-pre-dotnet48` is older (before the Toolkit Data DLC and Toolkit configuration). The copy the failed install left behind was deleted on 2026-12-15.
- Before changing anything in the game's prefix: close the game and the Toolkit, and copy `compatdata/1086940` first.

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
| owner's desktop | Linux (CachyOS) | everything: docs/scripts and the Toolkit (under Proton) | Steam library on `/mnt/4tb-NVME/SteamGames`. `git-lfs` 3.8.1 installed 2026-12-15. `gh` not installed. Toolkit starts under Proton-CachyOS; usability not yet confirmed by the owner |
