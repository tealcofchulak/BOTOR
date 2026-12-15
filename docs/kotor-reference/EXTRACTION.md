# Extracting KOTOR 1 reference data

`docs/kotor-reference/` is the source of truth for every K1 fact in BOTOR. It is generated from the owner's own K1 install by `scripts/extract_kotor.py`. Never edit the generated files by hand, and never fill gaps from memory.

## What is extracted

| Output | Content |
|---|---|
| `2da/<table>.tsv` | every 2DA table listed in `chitin.key` (stored in `data/2da.bif`), one TSV per table |
| `tlk/strings.tsv` | only the `dialog.tlk` strings referenced by 2DA name columns (names of classes, feats, powers, items…) |
| `INDEX.md` | table list with row/column counts and source hashes |
| `manifest.json` | install fingerprint (`swkotor.exe` hash), `chitin.key` / `dialog.tlk` hashes, per-table hashes |

TSV format: first line is the header; column 1 `row_index` (0-based position in the table), column 2 `row_label` (the 2DA's own row label), then the table's columns. Empty cells are `****`, as in 2DA text files. Cite a fact as `<table>.2da` + row index (or label) + column.

Description strings are not extracted by default (long copyrighted text that mapping work rarely needs). Add `--with-descriptions` only if a task needs them.

## Steps

1. Install KOTOR 1 (Steam app 32370 or GOG). A vanilla install is best: the script reads the BIF archives only and ignores `Override/`, and lists any override 2DAs it skipped.
2. Python 3.10+; no extra packages needed.
3. Run from the repo root:

   ```bash
   python scripts/extract_kotor.py --kotor-dir "<folder containing chitin.key>"
   ```

   or set `KOTOR1_DIR`. With neither, common Steam/GOG locations are tried.
4. Check `git diff --stat docs/kotor-reference/`. On an unchanged install the output is byte-identical; any diff means the install differs (patch, language, mods) — stop and record it in `docs/RISKS.md` before committing.
5. Run `python scripts/check_registry.py`; registry citations are re-validated against the new data.

The script refuses a KOTOR 2 install (it looks for `swkotor2.exe`). `python scripts/extract_kotor.py --self-test` checks the parsers on synthetic data.

## Current extraction

Run on 2026-12-15 from the Steam install on the owner's Linux machine (`/mnt/4tb-NVME/SteamGames/steamapps/common/swkotor`, Steam build 4143502). 209 tables, 1456 name strings, English `dialog.tlk`. Fingerprints are in `manifest.json`.

## Table names

The project brief guessed some table names; the real ones are:

| Brief | Actual K1 table |
|---|---|
| power.2da | `spells.2da` (Force powers are rows with `usertype` 1) |
| species.2da | `racialtypes.2da` |
| XP tables | `exptable.2da` |
| item tables | `baseitems.2da`, `itemprops.2da`, `itempropdef.2da`, `iprp_*.2da` |
| class progressions | `classes.2da`, `featgain.2da`, `classpowergain.2da`, `cls_atk_*.2da`, `cls_st_*.2da`, `cls_spgn_jedi.2da` |

## Not extracted yet

| Data | Where it lives | Needed by |
|---|---|---|
| Item, creature, placeable templates (`.uti`, `.utc`, `.utp`: GFF) | `data/templates.bif`, module RIMs | M2 (items), M6+ (NPCs) |
| Dialogue trees (`.dlg`: GFF) and the full `dialog.tlk` | module RIMs, `dialog.tlk` | M7 |
| Area layouts (`.are`, `.git`, `.lyt`) | module RIMs | M6 |
| Scripts (`.ncs` compiled; behaviour such as alignment shifts) | `data/scripts.bif`, modules | M5 (alignment), M7 |

The script does not parse GFF yet. Extending it (or adopting PyKotor for GFF) is the first task of the milestone that first needs it; until then such facts are cited as `pending-extraction` in the registry.

## Legal note

The extracted tables are game data owned by the K1 rights holders. They are in this repo only because it is private and personal. Do not make the repo public or redistribute `docs/kotor-reference/` (see `docs/RISKS.md`).
