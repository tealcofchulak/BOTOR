# BOTOR

Total-conversion mod: the **KOTOR 1** campaign (not TSL) rebuilt in **Baldur's Gate 3**. One mod, modular inside, PC only, private repo, local mod (no mod.io pipeline). Toolchain: Larian BG3 Toolkit + "BG3 Toolkit Unlocked" (unofficial, patch-fragile). Pinned versions live in `docs/SETUP.md`.

## Invariants

1. **K1 facts come from `docs/kotor-reference/`, never from memory.** Every feat name, progression, power, cost, or number must cite a file there (and a row/column). Missing? Extract it first (`scripts/extract_kotor.py`). Can't extract? Flag and defer.
2. **Mapping priority:** BG3-native mechanic that maps cleanly → custom mechanic only if nothing native fits → record the decision in `docs/MAPPING.md` (`MAP-###`) with rationale.
3. **The registry is the relationship web.** Before touching anything, read the registry entries of everything you will touch plus transitive dependents (`python scripts/check_registry.py --dependents <id>`). After the change, update every affected entry in the SAME commit. A change with a stale registry is not complete. A hook blocks `git commit` while the checker fails.
4. **Placeholder-first.** Models, textures, sound, voice may be placeholders; text stands in for voice.
5. **IP:** never copy or port another author's mod assets (unpacking for structural reference only). Prefer original placeholders over K1/Star Wars assets. Any third-party material is recorded in the registry (`third_party`) with source and license.
6. **You cannot playtest.** Every in-game criterion is written as concrete steps + expected results for the human to run and report. You have also never seen the Toolkit's or the game's interface: state the expected outcome, mark any click path as a guess unless the owner or a cited source confirmed it, and record the owner's corrections.
7. `main` always passes `python scripts/check_registry.py` with a clean tree.

## Every work chat

**Start:** read this file → `docs/STATUS.md` → the relevant registry entries → confirm the active sub-milestone. If this chat's goal doesn't match the active sub-milestone, say so and stop.

**Work:** one sub-milestone at a time, on branch `m<#.sub>-<slug>`. Touch only in-scope files. Keep registry entries current as you go. Conventional commits.

**Stop and ask (never guess) when:**
- the toolchain behaves differently than documented;
- a mapping decision touches 3+ systems or is the first of its kind;
- there is an asset licensing / IP question;
- the sub-milestone is exceeding its scope (split it — a sub-milestone must fit one focused chat).

**End:** run `/handoff` — update `docs/STATUS.md` (done / next / blocked / open questions), run the checker (must pass), conventional commit, push, print the handoff summary. Leave the repo resumable by another chat or machine with zero questions. Tag `m<#.sub>-done` per sub-milestone, `m<#>` per milestone.

## Where things are

| Need | File |
|---|---|
| Current state, what's next | `docs/STATUS.md` |
| Plan and acceptance criteria | `docs/MILESTONES.md` |
| K1→BG3 decisions | `docs/MAPPING.md` |
| Registry schema | `docs/registry/README.md` |
| K1 data and how it was extracted | `docs/kotor-reference/INDEX.md`, `EXTRACTION.md` |
| Fresh-machine setup, version pins | `docs/SETUP.md` |
| Toolchain / version / IP risks | `docs/RISKS.md` |
| Mod sources / proofs of concept | `mod/`, `poc/` |

Commands: `/check` (run the registry checker, explain failures), `/handoff` (shutdown ritual).
