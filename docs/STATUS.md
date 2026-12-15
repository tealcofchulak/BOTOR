# Status

Always current. Rewritten by `/handoff` at the end of every chat.

**Updated:** 2026-12-16 · **Branch:** `main` · **Last milestone:** M0 Bootstrap (done, tags `m0.1-done`, `m0`)

## Active sub-milestone

**None started. Next is M1.0 (toolchain pin and smoke test).**

## Done

**2026-12-16, owner decisions recorded:**
- BG3 pinned at Steam build 27290467.
- Placeholder direction: vanilla BG3 visuals in place with BOTOR names (MAP-001).
- MAP-003 decided: Force points are a shared "magic points" pool, K1 costs 1:1, full refill on short rest; refill over time only via specific feats/classes/races/items.
- MAP-008 decided for M1: lightsaber Radiant, blaster Fire, with no creature-type or alignment riders on Radiant. Checklist step L2b added.
- M2–M8 arc approved as the working plan; `MILESTONES.md` now has a "Changing the plan" procedure.
- Remote configured as `git@github.com:tealcofchulak/BOTOR.git`.

**2026-12-15, M0:** scaffold, docs, registry and checker, K1 extraction (209 tables), commit hook (tested live), `/check` and `/handoff`.

## Next

1. Owner creates the empty private GitHub repository `BOTOR` (see Blocked), then push `main` and tags.
2. Start M1.0 on branch `m1.0-toolchain-pin`.

## Blocked

- **Not pushed.** The GitHub repository `tealcofchulak/BOTOR` does not exist yet. SSH access as `tealcofchulak` works from this machine, but creating a repository needs the website or `gh`, and neither is signed in / installed here. Once it exists: `git push -u origin main --tags`.
- **`git-lfs` is not installed** on this machine (`sudo pacman -S git-lfs`, then `git lfs install`). No binaries are in the repo yet.
- **M1.0** needs the items under open questions 1 and 2.

## Open questions for the owner

1. **What is `4.1.1.7854485`?** It was given in answer to the Toolkit/unlock question but looks like a BG3 game or Toolkit version number. Is it the game's main-menu version, the Toolkit's, or the unlock's? And which BG3 Toolkit Unlocked release (name/version, download page) is installed?
2. **Which machine and OS runs the Toolkit?** This Linux machine under Proton, or a Windows machine?
3. **Test setup for M1:** custom test level (proves the unlock's level writing early) or spawning into a vanilla area (faster)? Decided in M1.0 unless you have a preference.

## In-game checks awaiting the owner

None yet. The M1 checklist is in `MILESTONES.md`.

## Notes for the next chat

- K1 Force powers live in `spells.2da` (not `power.2da`); species in `racialtypes.2da`. See `docs/kotor-reference/EXTRACTION.md`.
- GFF data (item/creature templates, dialogue, areas) and scripts are not extracted yet.
- K1 engine behaviours not present in the tables are marked "unverified" in `MAPPING.md`; do not build on them before confirming.
- Pool size by level (MAP-003) and the full damage type table (MAP-008) are still open, owned by M3/M5 and M2.
