---
description: Run the BOTOR registry checker, summarize failures, propose fixes
allowed-tools: Bash(python scripts/check_registry.py:*), Read, Grep, Glob
---

Run `python scripts/check_registry.py` from the repository root and report the result.

- If it passes: say so in one line, and list any warnings it printed.
- If it fails: group the errors by registry entry (or by `docs/MAPPING.md` decision). For each, say in plain words what is wrong, open the entry and whatever it cites (`docs/kotor-reference/`, `docs/MAPPING.md`, the entries in `depends_on`) to find the cause, and propose the exact edit that fixes it.

Do not apply fixes unless asked. Never make the checker pass by inventing a K1 fact: if the data is missing from `docs/kotor-reference/`, the fix is to extract it (`scripts/extract_kotor.py`) or mark the source `pending-extraction` and keep the entry `proposed`.

$ARGUMENTS
