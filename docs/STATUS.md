# Status

Always current. Rewritten by `/handoff` at the end of every chat.

**Updated:** 2026-12-15 · **Branch:** `m1.0-toolchain-pin` · **Last milestone:** M0 Bootstrap (done, tags `m0.1-done`, `m0`)

## Active sub-milestone

**M1.0 — Toolchain pin and smoke test** (in progress).

## Done

**M1.0 so far (2026-12-15):**
- Remote created and `main` + M0 tags pushed: `git@github.com:tealcofchulak/BOTOR.git`. `git-lfs` installed.
- Pins recorded in `SETUP.md`: game 4.1.1.7854485 (Steam build 27290467), Toolkit 4.1.1.6931813 (Steam build 19988805), stock `EditorFramework.dll` hash.
- The Toolkit runs on this Linux machine (owner's answer: this is the Toolkit machine). A direct test launch under Proton-CachyOS stayed up 100 s with no crash; details in `SETUP.md` 5a and the `RISKS.md` log.
- The Toolkit also starts inside BG3's Proton prefix (the owner's requirement: shared game files and profile folder). Launch option documented in `SETUP.md` 5a.
- Unlock 0.2.0 fetched via the owner's Nexus API key and compared against the stock DLLs: version mismatch, not installed. The key was not stored.
- Owner chose route 1: BOTOR's own patch (`tools/toolkit-unlock/`) re-applies the author's documented edits to the pinned `EditorFramework.dll`. Built, statically verified, installed with the stock DLL backed up; the Toolkit starts with it (110 s, no exceptions).

**Earlier:** owner decisions of 2026-12-15 (MAP-003, MAP-008, placeholder direction, M2–M8 arc); M0 on 2026-12-15.

## Next

1. Convert the live prefix to Microsoft .NET Framework 4.8 using the verified procedure in `SETUP.md` 5a (owner's instruction; waiting on who runs it).
2. Then the owner starts the Toolkit, opens the scratch project and a level, and reports what the viewport shows; read the Toolkit logs and `~/steam-2934770-*.log` before proposing anything further.

## Blocked

- **Viewport shows nothing and opening a level ends in a crash** (Wine Mono, WPF acceleration off). Cause not established; see the `RISKS.md` log for what the logs show.
- WPF hardware acceleration must stay **off** in this setup: with it on, the engine cannot create its Direct3D 11 device at all (3 of 3 launches).
- A prefix copy with Microsoft .NET 4.8 installed exists at `compatdata/1086940.exp-dotnet48`. It was made from the pre-change backup, so it lacks the Toolkit's saved configuration; it is a test copy, not a replacement for the live prefix.

## Rule added after this session

Test launches of the Toolkit open windows on the owner's desktop. Announce them before starting one, never kill a Toolkit process that might be the owner's, and never change the shared prefix while the owner may be using it.

## Open questions for the owner

1. Who converts the live prefix to .NET 4.8: the owner, or the assistant with the verified procedure?
2. Test setup for M1: custom test level or spawning into a vanilla area?

## In-game checks awaiting the owner

**Note on these steps:** nobody working on this repo has seen the Toolkit's interface. The steps were inferred from the unlock mod's readme and from reading the Toolkit's code, so the click paths and their order may be wrong; the expected *outcomes* are what matter. Known correction (owner, 2026-12-15): nothing can be done in the Toolkit until a project has been created, so creating `BOTOR_Scratch` comes first. The owner corrects any step that does not match the real interface, and the correction is recorded here.

Toolkit under Proton with the shared-prefix launch option set and the unlock patch installed:

| # | Step | Expected |
|---|---|---|
| T1 ✅ | In Steam, press Play on "Baldur's Gate 3 Toolkit" | A Toolkit window appears within a minute or two. A first-run configuration dialog (paths) may come first; note what it asks and what you entered |
| T2 | Go through the start screen and create a new empty project called `BOTOR_Scratch` | The project is created and the main editor opens |
| T3 | Open a few panels (root templates, stats editor) | Panels render and respond; no blank or black panels |
| T4 | Save and close the Toolkit, reopen it | The scratch project is listed and opens |
| T5 | Look for the scratch project on disk and start the game afterwards | The project's files are under the BG3 install's `Data` folder and/or the game prefix's `Larian Studios` folder (not in `compatdata/2934770`); the game still starts and shows your existing profile and saves |
| T6 ✅ | Look at the Toolkit's title bar | It contains "(Dev)" (confirmed by the owner 2026-12-15) |
| T7 | Open the level browser, tick "Show Inherited Levels", open a small vanilla level | Levels are listed and one opens in the viewport |
| T8 | In `BOTOR_Scratch`, create a new level (or change something in an opened one), save, close and reopen the Toolkit | The save succeeds without a permission error and the change is still there |

Report pass/fail per step and any error text.

## Notes for the next chat

- The BG3 prefix runs the Toolkit on Wine Mono; Microsoft .NET 4.8 was deliberately not installed (see `SETUP.md` 5a). Install it only on concrete WPF breakage reported by the owner. protontricks is broken here; use winetricks directly.

- Game installs are on `/mnt/4tb-NVME/SteamGames/steamapps/common/`.
- Steam rewrites its config files on exit, so launch options must be set in the Steam UI or with Steam closed.
- K1 Force powers live in `spells.2da`; species in `racialtypes.2da`. GFF data and scripts are not extracted yet.
- K1 engine behaviours not in the tables are marked "unverified" in `MAPPING.md`.
