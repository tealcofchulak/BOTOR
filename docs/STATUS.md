# Status

Always current. Rewritten by `/handoff` at the end of every chat.

**Updated:** 2026-12-15 · **Branch:** `main` · **Last milestone:** M0 Bootstrap (done, tags `m0.1-done`, `m0`)

## Active sub-milestone

**None started. Next is M1.0 (toolchain pin and smoke test)**, blocked on the open questions below.

## Done (M0, 2026-12-15)

- Scaffold, `CLAUDE.md`, all docs.
- Registry (8 seed entries for M1) and `scripts/check_registry.py`; checker passes.
- K1 reference extracted from the owner's Steam install: 209 2DA tables, 1456 name strings (`docs/kotor-reference/`).
- `docs/MAPPING.md`: 13 decisions (4 decided, 9 proposed).
- Commit hook (`.claude/settings.json` → `scripts/hooks/precommit_check.py`), verified against the Claude Code hook docs and tested: blocked a commit through the live harness while the registry had a dangling dependency; allowed the commit once fixed.
- `/check` and `/handoff` command files.
- `MILESTONES.md`: M1 fully specified with an in-game checklist; M2–M8 drafted.

## Next

1. Owner answers the open questions.
2. Start M1.0 on branch `m1.0-toolchain-pin`.

## Blocked

- **No Git remote.** Nothing has been pushed; the repo exists only on this machine. `gh` is not installed here.
- **`git-lfs` is not installed** on this machine. No binaries are in the repo yet; install it before any are added.
- **M1 cannot start** until the unlock version is pinned and it is known which machine runs the Toolkit.

## Open questions for the owner

1. **BG3 version.** The Steam install here is build 27290467 (Patch 8, hotfix 11 paks present). Pin this build? What version string does the game's main menu show?
2. **Toolkit and unlock.** Toolkit is Steam build 19988805. Which version of BG3 Toolkit Unlocked do you use, from where, and is it already installed? On which machine and OS does the Toolkit run (this Linux machine under Proton, or Windows)?
3. **Placeholder-asset direction.** Proposed default: reuse vanilla BG3 visuals in place (longsword for the lightsaber, hand crossbow for the blaster, stock spell VFX) with BOTOR names and text. Alternative: simple original models/recolours from the start. Which?
4. **MAP-003 Force cost model:** approve the Force point pool (custom action resource, K1 costs 1:1, fixed pool + short-rest restore for M1)?
5. **MAP-008 damage types:** lightsaber → Radiant, blaster → Fire for M1?
6. **Git remote:** which private host (it needs LFS support)?
7. **M2–M8 arc** in `MILESTONES.md`: approve or reorder.
8. **Test setup for M1:** custom test level (proves the unlock's level writing early) or spawning into a vanilla area (faster)? Decided in M1.0 unless you have a preference.

## In-game checks awaiting the owner

None yet. The M1 checklist is in `MILESTONES.md`.

## Notes for the next chat

- K1 Force powers live in `spells.2da` (not `power.2da`); species in `racialtypes.2da`. See `docs/kotor-reference/EXTRACTION.md`.
- GFF data (item/creature templates, dialogue, areas) and scripts are not extracted yet.
- K1 engine behaviours not present in the tables are marked "unverified" in `MAPPING.md`; do not build on them before confirming.
