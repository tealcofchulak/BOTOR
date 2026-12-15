# Risks

Toolchain, version and IP risks with mitigations. Add an entry to the log whenever a toolkit or game update is tested.

| ID | Risk | Impact | Mitigation | State |
|---|---|---|---|---|
| R-01 | BG3 Toolkit Unlocked is unofficial and patch-fragile; a game or Toolkit update can break it or the saved level data | Work stops; data may not load | Pin versions (`SETUP.md`); block Steam auto-update; test any update in a scratch project first; log the outcome below | open: unlock version not yet pinned |
| R-02 | Steam auto-updates BG3 or the Toolkit past the pins | Same as R-01 | "Only update when I launch", launch outside Steam, keep a backup of both install folders | open |
| R-03 | The Toolkit is a Windows .NET Framework/WPF application and the owner's only machine runs Linux; it runs under Proton with Wine Mono | Editor panels, the viewport or saving may not work; the unlock adds another unknown | Owner checks usability under Proton (M1.0). Fallbacks: .NET Framework 4.8 in the prefix, a different Proton build, a Windows VM or machine | open: starts without crashing, usability unconfirmed |
| R-14 | The Toolkit unlock is BOTOR's own patch of nine methods in the pinned `EditorFramework.dll`, following the mod author's documented edits (the published 0.2.0 DLLs do not match the pinned Toolkit) | The edits were designed against an older Toolkit: some caller names may no longer apply; untested paths may misbehave; dialogue saving is not patched | Patch refuses any DLL but the pinned one; stock backup + `restore`; static diff verified; owner checks T6–T8 on a scratch project before real work; dialogue DLLs handled at M7 | open: awaiting owner checks |
| R-15 | The Toolkit shares BG3's Proton prefix (needed for game files and the profile folder) | A Toolkit or prefix problem can affect the game's settings, mods and saves stored in that prefix | Same Proton build for both apps; back up `compatdata/1086940` before prefix changes; do not run both at once until tested | open |
| R-04 | `docs/kotor-reference/` holds extracted K1 game data (tables and name strings) | Copyright exposure if the repo becomes public | Repo stays private; descriptions are not extracted by default; never publish or redistribute this folder | accepted while private |
| R-05 | K1 / Star Wars names, characters and assets are third-party IP | Mod cannot be distributed; takedown risk if shared | Personal project, not distributed; original placeholders instead of K1 assets; record any third-party material in the registry | accepted |
| R-06 | Copying from other authors' Force/lightsaber mods | Breaks Larian's rules and the authors' rights | Unpack for structural reference only; build from scratch; `third_party` field must be empty or justified | standing rule |
| R-07 | K1 engine behaviour (round timing, FP regeneration, alignment scale, crit semantics) is not in the 2DA tables | Mapping built on memory instead of data | Marked "unverified" in `MAPPING.md`; confirm in K1 or extract scripts/GFF before building on it | open |
| R-08 | `extract_kotor.py` uses its own KEY/BIF/2DA/TLK parsers | Silent mis-parse | Ran cleanly on the real install (209 tables, plausible contents spot-checked); `--self-test`; output hashes in `manifest.json`. Not cross-checked against KotOR Tool / PyKotor output yet | low; cross-check once |
| R-09 | GFF data (templates, dialogue, areas) and scripts are not extracted | M2+ blocked on tooling | Extend the script or adopt PyKotor at the start of the milestone that needs it | planned |
| R-10 | BG3 limits: fixed damage type list, integer resource costs, vanilla level cap below K1's range | Custom mechanics or compromises needed (MAP-007, MAP-008, MAP-011) | Decide in the owning milestone's design sub-milestone; prototype in `poc/` first | open |
| R-11 | GitHub's free LFS quota is limited | Quota may run out as art lands | Watch quota from M6 on; `git-lfs` must be installed on every machine (checker warns if missing) | open |
| R-12 | Project hooks load when a Claude Code session starts and may need approval per machine | Commit hook silently inactive on a new machine | `SETUP.md` step 3 self-test; `/handoff` runs the checker explicitly as well | mitigated |
| R-13 | The commit hook only guards commits made through Claude Code's Bash tool | Manual terminal commits bypass it | `main` rule + `/handoff`; optionally add a Git `pre-commit` hook calling the checker | accepted |

## Update / test log

| Date | What was tested | Versions | Outcome |
|---|---|---|---|
| 2026-12-15 | K1 extraction on the Steam install | K1 build 4143502 | 209 tables, 1456 name strings, no parse problems |
| 2026-12-16 | Stock Toolkit started on Linux, `Glasses.exe` run directly with Proton-CachyOS (`proton-cachyos-slr`), no launch options | Toolkit 4.1.1.6931813, Steam build 19988805 | Process stayed up 100 s, no crash or unhandled exception in the Wine log. Window not inspected by a human. `protontricks-launch` failed (cannot read `appinfo.vdf`) |
| 2026-12-16 | Stock Toolkit started inside BG3's prefix (`STEAM_COMPAT_DATA_PATH` = `compatdata/1086940`), same Proton build | Toolkit 4.1.1.6931813, game 4.1.1.7854485 | Stayed up 75 s, no crash; created `Larian Studios/Glasses` in the game's prefix; prefix version unchanged. Window not inspected by a human |
| 2026-12-16 | Unlock 0.2.0 DLLs compared with the stock DLLs (static comparison, nothing executed) | Unlock 0.2.0 vs Toolkit 4.1.1.6931813 | Mismatch: stock DLLs contain ~150 (EditorFramework) and several hundred (dialog DLLs) names absent from the unlock's. Not installed |
| 2026-12-16 | BOTOR unlock patch built and installed; Toolkit started with it inside BG3's prefix | Toolkit 4.1.1.6931813, patched `EditorFramework.dll` `17560938…` | Static diff: only the nine intended method bodies and metadata differ. Ran 110 s, no exception in the Wine log. "(Dev)" title and level editing not yet confirmed by a human |
| 2026-12-16 | .NET state of the BG3 prefix; Toolkit run with Mono exception tracing | Proton-CachyOS `proton-cachyos-slr`, Wine Mono 11.3; protontricks 1.14.1 | Wine Mono present (reports 4.8.1), no Microsoft .NET. Toolkit loads plugins/WPF and reaches its configuration panel; only handled exceptions. Window state could not be read from outside. protontricks fails (looks for `appinfo.vdf`). Microsoft .NET not installed: not shown to be needed |
