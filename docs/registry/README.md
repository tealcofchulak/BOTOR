# Registry — the relationship web

One YAML file per kind. Every defined thing in BOTOR has exactly one entry. Validated by `python scripts/check_registry.py` (also run by the commit hook).

| kind | file | | kind | file |
|---|---|---|---|---|
| `system` | systems.yaml | | `weapon` | weapons.yaml |
| `class` | classes.yaml | | `item` | items.yaml |
| `subclass` | subclasses.yaml | | `map` | maps.yaml |
| `feat` | feats.yaml | | `quest` | quests.yaml |
| `power` | powers.yaml | | `npc` | npcs.yaml |
| `race` | races.yaml | | `dialog` | dialogs.yaml |

`system` (cross-cutting mechanics such as the Force point pool) and `item` (non-weapon items) were added to the kinds the project brief listed, because mechanics and armour/consumables need entries other things can depend on.

## Entry schema

```yaml
entries:
  - id: power.force_push            # <kind>.<snake_case>, unique across the registry
    kind: power
    kotor_source: {file: spells.2da, row: 23}
    bg3_impl: BOTOR_Target_ForcePush
    depends_on: [system.force_points]
    mapping: [MAP-002, MAP-003]     # decisions in docs/MAPPING.md this entry follows (>= 1)
    status: proposed                # proposed | implemented | verified-in-game
    notes: free text
    milestone: M1.1                 # optional
    third_party:                    # optional; required if any non-original material is used
      - {source: "<url or title>", license: "<license>", what: "<which files>"}
```

### `kotor_source`

| Form | Meaning |
|---|---|
| `{file: <table>.2da, row: <index or label>}` | a row of `docs/kotor-reference/2da/<table>.tsv` |
| `{file: <table>.2da, column: <name>}` | a whole column (for systems); `row` and `column` may be combined |
| a list of the above | several sources |
| `{file: <path>}` | any other file under `docs/kotor-reference/` |
| `"pending-extraction: <what is needed>"` | data not extracted yet. Only legal while `status: proposed` |
| `"none: <reason>"` | BOTOR-original thing with no K1 counterpart (test dummies, glue) |

### `bg3_impl`

- `native: <mechanic>` — an existing BG3 mechanic used as-is.
- `placeholder: <thing>` — stand-in to be replaced.
- a bare resref (stats entry name or UUID, no spaces) — something BOTOR defines. While `proposed` it is the planned name; once `implemented` it must appear in a text source under `mod/` or `poc/`.

## Rules the checker enforces

- required fields present, no unknown fields, ids unique and well-formed, kind matches file;
- `kotor_source` resolves to extracted data (file, row, column exist);
- `depends_on` ids exist, no self-dependency, no cycles;
- an entry is never further along than what it depends on (`implemented` cannot depend on `proposed`);
- every `mapping` id exists in `docs/MAPPING.md` and is not superseded; an entry cannot leave `proposed` while a decision it cites is still `proposed` (owner approval needed first);
- every `reg:<id>` mentioned in `docs/MAPPING.md` exists here;
- `implemented` / `verified-in-game` resrefs exist in the sources.

## Status meanings

- `proposed` — designed, not built.
- `implemented` — built in `mod/` or `poc/`, not yet confirmed by a human in game.
- `verified-in-game` — a human ran the acceptance steps in `docs/MILESTONES.md` and reported success. Only the owner's report moves an entry here.

## Before and after every change

```bash
python scripts/check_registry.py --dependents <id>
```

lists everything that transitively depends on `<id>`. Read those entries before changing `<id>`; update them in the same commit.
