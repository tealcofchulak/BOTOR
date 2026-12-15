# Status

Always current. Rewritten by `/handoff` at the end of every chat.

**Updated:** 2026-12-16 · **Branch:** `m1.0-toolchain-pin` · **Last milestone:** M0 Bootstrap (done, tags `m0.1-done`, `m0`)

## Active sub-milestone

**M1.0 — Toolchain pin and smoke test** (in progress).

## Done

**M1.0 so far (2026-12-16):**
- Remote created and `main` + M0 tags pushed: `git@github.com:tealcofchulak/BOTOR.git`. `git-lfs` installed.
- Pins recorded in `SETUP.md`: game 4.1.1.7854485 (Steam build 27290467), Toolkit 4.1.1.6931813 (Steam build 19988805), stock `EditorFramework.dll` hash.
- The Toolkit runs on this Linux machine (owner's answer: this is the Toolkit machine). A direct test launch under Proton-CachyOS stayed up 100 s with no crash; details in `SETUP.md` 5a and the `RISKS.md` log.
- The Toolkit also starts inside BG3's Proton prefix (the owner's requirement: shared game files and profile folder). Launch option documented in `SETUP.md` 5a.
- Unlock 0.2.0 fetched via the owner's Nexus API key and compared against the stock DLLs: version mismatch, not installed. The key was not stored.

**Earlier:** owner decisions of 2026-12-16 (MAP-003, MAP-008, placeholder direction, M2–M8 arc); M0 on 2026-12-15.

## Next

1. Owner: paste the shared-prefix launch option into Steam (`SETUP.md` 5a) and run checks T1–T5 below.
2. Owner: choose how to handle the unlock/Toolkit version mismatch (`SETUP.md` step 5, options 1–3).
3. Carry out the chosen unlock route; record hashes; confirm "(Dev)".
4. Empty scratch mod smoke test; decide the M1 test setup; then tag `m1.0-done`.

## Blocked

- **Unlock not installed.** Release 0.2.0 was built from an older Toolkit (4.1.1.5854927) than the pinned one (4.1.1.6931813) and its DLLs do not match. Needs the owner's choice of route (R-14).
- **Launch option not applied.** Steam was running and overwrites its config on exit; the owner sets it in the Steam UI.

## Open questions for the owner

1. Unlock route: re-apply the author's edits to the current DLLs (recommended), try 0.2.0 as-is on a scratch project, or downgrade the Toolkit?
2. Does the Toolkit work from Steam with the shared prefix (checks below)?
3. Test setup for M1: custom test level or spawning into a vanilla area? Decided at the end of M1.0 unless you have a preference.

## In-game checks awaiting the owner

Toolkit usability under Proton with the shared-prefix launch option set (stock, before the unlock):

| # | Step | Expected |
|---|---|---|
| T1 | In Steam, press Play on "Baldur's Gate 3 Toolkit" | A Toolkit window appears within about a minute |
| T2 | Go through the start screen and create a new empty project called `BOTOR_Scratch` | The project is created and the main editor opens |
| T3 | Open a few panels (root templates, stats editor) | Panels render and respond; no blank or black panels |
| T4 | Save and close the Toolkit, reopen it | The scratch project is listed and opens |
| T5 | Look for the scratch project on disk and start the game afterwards | The project's files are under the BG3 install's `Data` folder and/or the game prefix's `Larian Studios` folder (not in `compatdata/2934770`); the game still starts and shows your existing profile and saves |

Report pass/fail per step and any error text.

## Notes for the next chat

- Game installs are on `/mnt/4tb-NVME/SteamGames/steamapps/common/`.
- Steam rewrites its config files on exit, so launch options must be set in the Steam UI or with Steam closed.
- K1 Force powers live in `spells.2da`; species in `racialtypes.2da`. GFF data and scripts are not extracted yet.
- K1 engine behaviours not in the tables are marked "unverified" in `MAPPING.md`.
