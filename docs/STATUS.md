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
- No Steam launch options were changed: none are set, and nothing so far shows any are needed.

**Earlier:** owner decisions of 2026-12-16 (MAP-003, MAP-008, placeholder direction, M2–M8 arc); M0 on 2026-12-15.

## Next

1. Owner: launch the Toolkit from Steam and report what happens (see "In-game checks").
2. Owner: download BG3 Toolkit Unlocked from Nexus (mod 12021) and note which Toolkit version the file says it supports.
3. Install the unlock per `SETUP.md` step 5 (backup, copy, verify "(Dev)"), record version and hashes.
4. Empty scratch mod smoke test; decide the M1 test setup; then tag `m1.0-done`.

## Blocked

- **Unlock not installed.** Nexus Mods refuses automated access and needs the owner's login, and the file is an unofficial replacement DLL, so the owner downloads it.
- **Unlock/Toolkit version match unknown** (R-14): a secondary source names Toolkit 4.1.1.5854927; installed is 4.1.1.6931813.

## Open questions for the owner

1. Does the Toolkit window actually work when launched from Steam (see checks below)?
2. Which unlock version/file did you download, and which Toolkit version does its page say it supports?
3. Test setup for M1: custom test level or spawning into a vanilla area? Decided at the end of M1.0 unless you have a preference.

## In-game checks awaiting the owner

Toolkit usability under Proton (stock, before the unlock):

| # | Step | Expected |
|---|---|---|
| T1 | In Steam, press Play on "Baldur's Gate 3 Toolkit" | A Toolkit window appears within about a minute |
| T2 | Go through the start screen and create a new empty project called `BOTOR_Scratch` | The project is created and the main editor opens |
| T3 | Open a few panels (root templates, stats editor) | Panels render and respond; no blank or black panels |
| T4 | Save and close the Toolkit, reopen it | The scratch project is listed and opens |

Report pass/fail per step and any error text.

## Notes for the next chat

- Game installs are on `/mnt/4tb-NVME/SteamGames/steamapps/common/`.
- Steam rewrites its config files on exit, so launch options must be set in the Steam UI or with Steam closed.
- K1 Force powers live in `spells.2da`; species in `racialtypes.2da`. GFF data and scripts are not extracted yet.
- K1 engine behaviours not in the tables are marked "unverified" in `MAPPING.md`.
