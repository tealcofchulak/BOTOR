# K1 → BG3 mapping

Every mapping decision, with rationale, so every chat decides the same way. Rules:

- Priority: (1) BG3-native mechanic that maps cleanly, (2) custom mechanic only when nothing native maps, (3) record it here.
- K1-side facts cite `docs/kotor-reference/`. Anything marked **unverified** is engine behaviour that is not in the extracted tables; it must be confirmed (in K1 itself or a cited source added to `docs/kotor-reference/`) before anything is built on it.
- **Status:** `proposed` (awaiting owner approval; registry entries citing it must stay `proposed`), `decided`, `superseded` (name the replacement).
- Registry entries are referenced as `reg:<id>`; the checker verifies both directions.
- New decision: next free `MAP-###`, never renumber.

## Summary

| ID | K1 | BG3 | Kind | Status |
|---|---|---|---|---|
| MAP-001 | Models, textures, audio, VO | Original placeholders; text for voice | policy | decided |
| MAP-002 | Force powers (`spells.2da`) | BG3 spells | native | decided |
| MAP-003 | Force point cost, no spell slots | Custom `ForcePoint` action resource | custom | decided |
| MAP-004 | Lightsabers, vibroblades, melee (`baseitems.2da`) | BG3 melee weapons | native | decided |
| MAP-005 | Blasters (`baseitems.2da`) | BG3 ranged weapons, crossbow family | native | decided |
| MAP-006 | Round-based real-time-with-pause combat | BG3 turn-based action economy | native | proposed |
| MAP-007 | Light/Dark alignment and corruption | Custom alignment score + tiered statuses | custom | proposed |
| MAP-008 | K1 damage types | BG3 damage types (fixed set) | native | decided (M1 part) |
| MAP-009 | Six player classes (`classes.2da`) | New BG3 classes | custom data | proposed |
| MAP-010 | Species (`racialtypes.2da`) | BG3 races | native | proposed |
| MAP-011 | XP curve and level range (`exptable.2da`) | BG3 levelling | native + risk | proposed |
| MAP-012 | Skills (`skills.2da`) | BG3 skills | native | proposed |
| MAP-013 | Cover and flanking | BG3 high ground / positioning rules | native | proposed |

---

## Decisions

### MAP-001 — Placeholder-first assets
**Status:** decided

Models, textures, VFX, sound and voice may be placeholders. Dialogue ships as text; no voice acting is required. Placeholders are original work or vanilla BG3 assets referenced in place (never extracted and redistributed). K1 / Star Wars assets and other authors' mod assets are not copied. Any third-party material must be listed in the entry's `third_party` field.
**Placeholder direction (owner, 2026-12-16):** reuse vanilla BG3 visuals in place with BOTOR names and text: longsword for the lightsaber, hand crossbow for the blaster, stock spell VFX for powers. Original models come later (M8) if wanted.
**Rationale:** owner's principle 3 and the IP constraints; keeps the mod buildable long before art exists.
**Used by:** reg:weapon.lightsaber, reg:weapon.blaster_pistol, reg:npc.poc_test_character, reg:npc.poc_blaster_enemy

### MAP-002 — Force powers are BG3 spells
**Status:** decided

Each K1 Force power is a row of `spells.2da` with `usertype` 1 (44 such rows in the extracted table). Each becomes a BG3 spell (stats `SpellData`), reusing the closest native spell behaviour where one exists (owner's example: K1 chain lightning ≈ BG3 Chain Lightning).

| `spells.2da` column | BG3 |
|---|---|
| `forcepoints` | `UseCosts` in Force points (MAP-003) |
| `range` (codes P / T / S / M / W in the data) | spell range; numeric distances per code to be extracted from `ranges.2da` before use |
| `prerequisites` (row ids of other powers) | upgrade chains: higher tiers require the earlier power |
| `guardian` / `consular` / `sentinel` | level at which each Jedi class may learn it |
| `goodevil` (G / E / -) | alignment tag used by MAP-007 |
| `forcehostile` / `forcefriendly` | hostile vs friendly targeting |

**Rationale:** owner's mapping seed; BG3's spell system already covers targeting, saves, projectiles and AI use.
**Used by:** reg:power.force_push, reg:system.force_points

### MAP-003 — Force cost model: a Force point pool
**Status:** decided

Approved by the owner on 2026-12-16: "Force Points = Magic Points".

K1 data: powers cost Force points (`spells.2da.forcepoints`, 0–25 in the extracted rows) and there are no spell slots. Each Jedi class has a `forcedie` in `classes.2da` (Guardian 4, Consular 8, Sentinel 6; non-Jedi 0).

**Decision:**
- One shared pool per character: a custom BG3 action resource `BOTOR_ForcePoint` (the same engine feature as Ki Points and Sorcery Points).
- Powers pay their K1 `forcepoints` value 1:1, so costs stay traceable to the table. No spell slots and no spell levels.
- **The pool refills fully on a short rest.** That is the baseline for every character.
- **Refilling over time is not baseline.** It is something individual feats, classes, races and items may grant (for example a passive that restores some Force points at the start of each turn). Each such source is its own registry entry depending on reg:system.force_points.
- M1: a fixed pool on the test character, short-rest refill only.

Still open (settled in M3/M5 design, not blocking M1):
- **Pool size by level.** K1's maximum-FP formula is engine behaviour (**unverified**). Draft: per Jedi class level, gain `forcedie` + Wisdom modifier Force points.
- Which feats/classes/races/items grant refill over time, and how much.

**Alternatives rejected:** spell slots (contradicts K1 and the owner's seed); per-power cooldowns (loses the shared-pool trade-off).
**Why custom:** nothing native is a shared numeric pool with per-spell costs; a custom action resource is the smallest custom piece that gives it.
**Used by:** reg:system.force_points, reg:power.force_push

### MAP-004 — Melee weapons
**Status:** decided

K1 melee base items (`baseitems.2da`, `weapontype` 1) become BG3 melee weapons.

| `baseitems.2da` column | BG3 |
|---|---|
| `numdice` × `dietoroll` | weapon damage dice (lightsaber row 8: 2 and 8) |
| `critthreat`, `crithitmult` | critical range / multiplier. BG3 crits double dice natively; a wider threat range is a native passive. Exact reading of `critthreat` is **unverified** engine interpretation |
| `weaponwield` (values 1–3 on melee rows) | one-handed / two-handed / double-bladed handling; code meanings to confirm in M2 |
| `reqfeat0` (43 = `WEAPON_PROF_LIGHTSABER`, 44 = `WEAPON_PROF_MELEE_WEAPONS` in `feat.2da`) | BG3 proficiency groups |

Damage type follows MAP-008.
**Rationale:** owner's mapping seed.
**Used by:** reg:weapon.lightsaber

### MAP-005 — Blasters are crossbow-family ranged weapons
**Status:** decided

K1 ranged base items (`baseitems.2da`, `rangedweapon` 1) become BG3 ranged weapons in the crossbow family: `weaponwield` 4 (pistols) → hand-crossbow behaviour (one-handed, dual-wieldable); `weaponwield` 5 (rifles, carbines, bowcaster) → two-handed crossbow behaviour; `weaponwield` 6 (repeating blasters) → heavy crossbow behaviour. Damage dice from `numdice` × `dietoroll` (blaster pistol row 12: 1 and 6). `reqfeat0` 39 / 40 / 42 (`WEAPON_PROF_BLASTER`, `_BLASTER_RIFLE`, `_HEAVY_WEAPONS`) → proficiency groups. BG3 has no ammunition count, so none is added.
**Rationale:** owner's mapping seed; reuses BG3 ranged attack rules, AI, and animations.
**Used by:** reg:weapon.blaster_pistol

### MAP-006 — Action economy
**Status:** proposed

K1 runs real-time-with-pause combat in rounds with a queued action per round (**unverified**: engine behaviour, not in the 2DA tables). BOTOR uses BG3's turn-based economy unchanged: action, bonus action, reaction, movement.

| K1 concept | BG3 |
|---|---|
| One queued action per round | Action |
| Attack feats that modify the round's attacks (`feat.2da`, enumerate in M4) | weapon actions / passives costing action or bonus action |
| Force power cast | Action (bonus action for self-buffs is decided per power in M5) |
| Free movement during the round | Movement speed |
| Attacks of opportunity | Reaction (native) |
| Multiple attacks at high level (`cls_atk_*.2da`) | Extra Attack style passives; mapping in M2 |

**Needs approval because** it touches combat, feats and Force together.
**Used by:** reg:system.action_economy

### MAP-007 — Alignment and dark-side corruption
**Status:** proposed

K1 data: powers carry `goodevil` (G / E / -) in `spells.2da`; `forceadjust.2da` has 11 rows (0–10) of `goodcost` / `evilcost` multipliers from 0.5 to 1.75, i.e. alignment bands that make opposed powers dearer and aligned powers cheaper. The alignment score's scale and how it shifts are engine/script behaviour (**unverified**; needs GFF/script extraction).

**Proposal:** BG3 has no alignment, so this is custom:
- a persistent per-character alignment score tracked in script (`BOTOR_Alignment`), shifted by dialogue and quest choices;
- 11 band statuses mirroring `forceadjust.2da` rows, applied automatically from the score;
- each band adjusts Force point costs of G / E powers by the table's multipliers (BG3 costs are integers: rounding rule to be decided in M5);
- dark-side corruption appearance as a band-driven visual placeholder;
- bands exposed as dialogue flags.

Structural precedent in BG3: Oathbreaker (choice-driven state change with mechanical consequences).
**Not needed for M1.**
**Used by:** reg:system.alignment

### MAP-008 — Damage types
**Status:** decided

BG3's damage type list is fixed; new types cannot be added. K1's types are listed in `iprp_damagetype.2da`.

**Decided for M1 (owner, 2026-12-16):** lightsaber → **Radiant**, blaster bolt → **Fire**. Both read as "energy", have distinct native hit VFX, and do not collide with the Lightning used by Force lightning powers.

**Owner's condition:** Radiant here is only a damage label. It must not carry D&D's holy-damage behaviour: no extra damage against undead, fiends or "evil" characters, and none of the vanilla radiant-triggered riders. In practice:
- BOTOR weapons deal plain Radiant damage with no conditional bonus dice or on-hit riders tied to creature type or alignment;
- BOTOR creatures get no Radiant (or Fire) vulnerability, resistance or sensitivity merely because of their type; any such property must be a deliberate, registered decision;
- vanilla items and passives that react to Radiant damage are not granted to BOTOR characters;
- the M1 checklist includes a step that checks the combat log for unexpected bonus damage.

**Still to do (M2):** the full K1 → BG3 damage type table for the remaining types.
**Used by:** reg:weapon.lightsaber, reg:weapon.blaster_pistol

### MAP-009 — Classes
**Status:** proposed

`classes.2da` player classes: Soldier (hit die 10), Scout (8), Scoundrel (6), Jedi Guardian (10), Jedi Consular (6), Jedi Sentinel (8); plus droid and minion classes for NPCs. Draft: each becomes a new BG3 class (not a reskin of a vanilla class), with progression read from `featgain.2da`, `cls_atk_*.2da`, `cls_st_*.2da`, `classpowergain.2da`, `cls_spgn_jedi.2da`. K1's base-class-then-Jedi structure maps onto BG3 multiclassing. Design in M3.

### MAP-010 — Species
**Status:** proposed

`racialtypes.2da` has two labelled rows, Human and Droid. Draft: the player character is Human; Droid is an NPC/companion race; alien NPCs are appearances, not playable races. Design in M3.

### MAP-011 — XP and level range
**Status:** proposed

`exptable.2da` holds K1's XP thresholds (21 rows). BG3's vanilla level cap is lower than K1's range, so either the cap is raised (a known but fragile modding technique) or K1's curve is compressed. Decide in M3; logged in `docs/RISKS.md`.

### MAP-012 — Skills
**Status:** proposed

`skills.2da` has 8 skills. Draft: map each to the closest BG3 skill or tool proficiency; ones with no analogue become custom skill checks. Design in M3.

### MAP-013 — Cover and flanking
**Status:** proposed

Owner's seed: BG3 cover/flanking ≈ K1's. K1-side rules are **unverified** (engine behaviour). Draft: use BG3's native positional rules (high ground, obscurement, Threatened for ranged attackers in melee) and add nothing custom. Confirm in M2.
