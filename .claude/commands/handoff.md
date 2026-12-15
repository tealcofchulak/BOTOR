---
description: End-of-chat shutdown ritual - STATUS.md, checker, commit, push, handoff summary
---

Run the BOTOR shutdown ritual end to end. Stop and report if any step fails; never skip a step silently.

1. **Registry sweep.** Run `git status --short` and `git diff --stat`. For every changed file under `mod/`, `poc/`, or `docs/MAPPING.md`, confirm the affected registry entries and their transitive dependents (`python scripts/check_registry.py --dependents <id>`) were updated. Fix any that are stale.
2. **Update `docs/STATUS.md`.** Rewrite it to the current truth: active sub-milestone, done this chat, next (the single next action first), blocked, open questions for the owner, and any in-game checks the owner still has to run (with a pointer to the steps in `docs/MILESTONES.md`). Use absolute dates.
3. **Run the checker.** `python scripts/check_registry.py` must pass. If it fails, fix the cause and rerun. Do not commit around it.
4. **Commit.** Stage only in-scope files. Conventional commit (`feat:`, `fix:`, `docs:`, `chore:` with the sub-milestone as scope, for example `feat(m1.1): ...`). The commit hook reruns the checker.
5. **Tag** if the sub-milestone's acceptance is met: `m<#.sub>-done` (and `m<#>` when the whole milestone is). In-game acceptance counts only once the owner has reported the result.
6. **Push** the branch and tags. If no remote is configured or the push fails, say so plainly in the summary and in the Blocked section of `docs/STATUS.md`; do not treat the handoff as synced.
7. **Print the handoff summary** for the next chat: branch and commit hash, sub-milestone state, what was done, the next action, blockers, open questions, in-game checks awaiting the owner, and whether the push succeeded.

$ARGUMENTS
