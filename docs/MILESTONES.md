# Milestones

Each milestone: goal, scope, out of scope, dependencies, in-game acceptance, sub-milestones. A sub-milestone must fit one focused chat; if it can't, split it. Branch `m<#.sub>-<slug>`, tag `m<#.sub>-done`, then `m<#>` when the milestone's acceptance passes.

In-game acceptance steps are run by the owner, who reports results; only then do registry entries move to `verified-in-game`.

| Milestone | State |
|---|---|
| M0 Bootstrap | done (2026-12-15) |
| M1 PoC "one Force moment" | specified; design decisions approved 2026-12-16; M1.0 blocked on the unlock pin (see `STATUS.md`) |
| M2–M8 | arc approved 2026-12-16 as the working plan; milestones may be inserted or removed (see "Changing the plan") |

---

## M0 — Bootstrap ✅

**Goal:** a repo any chat or machine can resume from.
**Delivered:** scaffold, `CLAUDE.md`, registry + checker, `MAPPING.md` with seeds, K1 extraction script and extracted tables, `SETUP.md`, commit hook, `/check` and `/handoff`.
**Acceptance (met):** checker passes on a fresh clone; hook blocks a commit while the checker fails and lets it through once green; both command files present. Evidence is in the M0 handoff summary in `STATUS.md`.
**Carried into M1.0:** toolkit-unlock version pin, Toolkit install steps verified on a real Toolkit machine, Git remote.

---

## M1 — PoC "one Force moment"

**Goal:** prove the three core mappings work end to end in game: a Force power as a BG3 spell, a lightsaber as a BG3 melee weapon, a blaster enemy as a BG3 ranged attacker.

**Scope:** one PoC mod under `poc/m1-force-moment/`, built from scratch with Toolkit conventions. Registry entries: `system.force_points`, `power.force_push`, `weapon.lightsaber`, `weapon.blaster_pistol`, `npc.poc_test_character`, `npc.poc_blaster_enemy`.

**Out of scope:** classes, levelling, alignment, Force point regeneration, custom models/animations/sounds, K1 areas, dialogue, any second power or weapon, balance.

**Rules:** existing Force/lightsaber mods may be unpacked as structural references only. Nothing of theirs is copied or ported.

**Dependencies:** M0; the unlock version pin and Toolkit machine (open in `STATUS.md`). MAP-003 (cost model) and MAP-008 (damage types) were approved on 2026-12-16.

### Sub-milestones

**M1.0 — Toolchain pin and smoke test**
- Record exact game, Toolkit and unlock versions in `SETUP.md`; verify the install steps on the Toolkit machine.
- Create an empty scratch mod in the Toolkit, load it in game, confirm vanilla is unaffected.
- Decide and record how the tester receives items/spells and meets the enemy (custom test level vs. spawning in a vanilla area) and how the PoC is packaged and loaded.
- Set up the Git remote and Git LFS.
- *Acceptance:* owner launches the game with the empty scratch mod enabled, loads a save, plays two minutes, reports no errors. `RISKS.md` logs the result.

**M1.1 — Force Push as a spell** (`power.force_push`, `system.force_points`)
- `BOTOR_ForcePoint` action resource; `BOTOR_Target_ForcePush` spell costing the K1 value (`spells.2da` row 23, `forcepoints`), with native shove/knockback behaviour and text placeholder name/description.
- *Acceptance:* steps F1–F4 below.

**M1.2 — Placeholder lightsaber** (`weapon.lightsaber`)
- `BOTOR_WPN_Lightsaber`: one-handed melee weapon, damage dice and crit values from `baseitems.2da` row 8, Radiant damage with no riders (MAP-008), vanilla longsword visuals as placeholder.
- *Acceptance:* steps L1–L3.

**M1.3 — Blaster and blaster enemy** (`weapon.blaster_pistol`, `npc.poc_blaster_enemy`)
- `BOTOR_WPN_BlasterPistol`: ranged weapon in the hand-crossbow family, dice from `baseitems.2da` row 12, Fire damage; a hostile humanoid equipped with it.
- *Acceptance:* steps B1–B3.

**M1.4 — Integrated checklist** (`npc.poc_test_character`)
- One test setup containing all three; owner runs the full checklist; registry entries → `verified-in-game`; tag `m1`.

### In-game acceptance checklist

Setup (exact load/console steps are filled in by M1.0): enable only the M1 PoC mod on the pinned game version; start the test setup; you control the test character, who has the lightsaber equipped and Force Push on the hotbar; one hostile blaster enemy stands about 10 m away.

| # | Step | Expected |
|---|---|---|
| F1 | Open the test character's resources / hotbar | A Force point resource is shown with the documented starting amount; Force Push is on the hotbar with its cost shown in Force points, not a spell slot |
| F2 | Cast Force Push on the enemy | Cast succeeds; the enemy is pushed away from you (or resists on a successful save, shown in the combat log) |
| F3 | Check Force points after the cast | Reduced by exactly the K1 cost (10) |
| F4 | Cast until Force points are below the cost, then take a short rest | The spell becomes unusable when points are insufficient; after the short rest the pool is full again |
| L1 | Inspect the lightsaber tooltip | Named as the BOTOR lightsaber; one-handed melee; damage 2d8 Radiant, with no conditional bonus lines |
| L2 | Attack the enemy with it in melee | Attack roll and damage appear in the combat log; damage falls within 2d8 + modifiers |
| L2b | Hit the enemy several times and expand each damage entry in the combat log | Only weapon dice + ability modifier appear. No extra damage, vulnerability, or status triggered by the damage being Radiant |
| L3 | Unequip and re-equip it; drop it and pick it up | No errors; item behaves like any weapon |
| B1 | End your turn at range and let the enemy act | The enemy makes a ranged attack with the blaster (projectile from enemy to you) |
| B2 | Read the combat log for that attack | A ranged weapon attack roll; on hit, damage within 1d6 + modifiers, Fire |
| B3 | Kill the enemy and loot it | The blaster pistol is in its inventory with a correct tooltip; you can equip and fire it |
| V1 | Disable the PoC mod, load a vanilla save from before it was enabled | Loads and plays normally |
| V2 | With the PoC enabled, start a normal new game and reach the first combat | Vanilla classes, spells and weapons are unchanged |

Report format: for each step, pass / fail, plus a screenshot or the combat-log line on failure.

---

## M2+ — approved working arc

Approved by the owner on 2026-12-16 as the working plan, with the option to insert or remove milestones as needed.

### Changing the plan

Inserting, removing or reordering a milestone is one change that updates every reference in the same commit: this file (summary table, the milestone, the `Depends on` lines of others), `milestone:` fields in `docs/registry/`, milestone mentions in `docs/MAPPING.md`, `docs/STATUS.md`, `docs/RISKS.md`, `docs/kotor-reference/EXTRACTION.md` ("Needed by"), and `poc/README.md`. Find them with `grep -rn "M<#>" docs poc mod CLAUDE.md`. Do not renumber milestones that already have tags; insert as `M<#>a` or append instead.

The split into sub-milestones below is still a proposal. Each milestone begins with a short design sub-milestone that turns the relevant `MAP-###` drafts into approved decisions and extracts any K1 data it needs.

### M2 — Core combat parity
**Goal:** K1's weapon and combat table data running on BG3 rules.
**Scope:** all `baseitems.2da` weapon rows as BG3 weapons; damage type table (MAP-008); proficiencies; attack progression from `cls_atk_*.2da`; saves from `cls_st_*.2da`; action economy (MAP-006); cover/flanking (MAP-013); armour and shields; GFF extraction for item templates.
**Out of scope:** classes as selectable options, feats, Force.
**Depends on:** M1.
**Acceptance:** in a test arena, the owner equips one weapon of each family and confirms tooltip dice match the cited rows, dual-wielding and two-handed rules behave, an armoured target's AC matches the mapping table.
**Sub-milestones:** M2.0 design + extraction · M2.1 melee families · M2.2 ranged families · M2.3 armour/shields · M2.4 attack/save progressions · M2.5 arena checklist.

### M3 — Classes and species
**Goal:** create a K1 character in BG3's character creation.
**Scope:** six player classes (MAP-009), species (MAP-010), skills (MAP-012), level range and XP (MAP-011), starting equipment.
**Depends on:** M2.
**Acceptance:** owner creates one character of each base class, levels to the first Jedi-eligible level via console XP, and confirms hit points, proficiencies and skills at each level against tables generated from the reference data.
**Sub-milestones:** M3.0 design (incl. level-cap decision) · M3.1 Soldier/Scout/Scoundrel · M3.2 Jedi classes shell · M3.3 species + character creation · M3.4 skills · M3.5 checklist.

### M4 — Feats
**Goal:** `feat.2da` (125 rows) mapped and selectable.
**Scope:** every feat as a native BG3 feat/passive where one maps, custom otherwise; feat gain schedule from `featgain.2da`.
**Depends on:** M3.
**Acceptance:** owner takes each feat chain on a test character and confirms the stated effect in the combat log.
**Sub-milestones:** design + triage table (native / custom / dropped) · combat feat chains · proficiency feats · passive/skill feats · checklist. Split further by chain if needed.

### M5 — Force system
**Goal:** all Force powers, the full cost model, alignment.
**Scope:** all `spells.2da` Force rows; Force point pool, regeneration and progression (MAP-003); alignment score, cost adjustment from `forceadjust.2da`, corruption (MAP-007); power gain schedule from `classpowergain.2da` / `cls_spgn_jedi.2da`.
**Depends on:** M3 (Jedi classes), M4 for Force-related feats.
**Acceptance:** owner casts every power once in an arena and confirms effect and cost; shifts alignment via a debug item and confirms cost changes per band.
**Sub-milestones:** design · pool/regeneration · universal powers · light powers · dark powers · alignment + cost adjustment · corruption placeholder · checklist.

### M6 — Maps and areas
**Goal:** K1's locations as playable BG3 levels (blockouts).
**Scope:** area list extracted from K1 modules; one vertical-slice area first, then the rest planet by planet; transitions, navigation, placeholder set dressing.
**Depends on:** M1.0 (level editing via the unlock proven); independent of M2–M5, can run in parallel.
**Acceptance:** owner walks each area end to end, uses every transition, reports no holes in navigation.
**Sub-milestones:** one per area group; first is a single small area as a toolchain proof.

### M7 — Story and dialogue
**Goal:** the K1 main quest playable start to finish in text.
**Scope:** dialogue and quest extraction (GFF); quests, journal, companions, alignment choices; text only.
**Depends on:** M5 (alignment), M6 (areas).
**Acceptance:** per planet, the owner plays the main quest path with a checklist of quest states.
**Sub-milestones:** extraction tooling · opening sequence slice · one sub-milestone per planet/act · companions.

### M8 — Content pass
**Goal:** replace the placeholders that matter, balance, polish.
**Scope:** original art/audio where wanted, encounter balance, loot, side content.
**Depends on:** M7.
**Acceptance:** full playthrough report.
