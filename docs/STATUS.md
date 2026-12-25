# Status

Snapshot: **2026-08-16**. Phases 0–9 complete, plus the post-phase work below.
Previous snapshot (2026-07-30) is in git history; its findings that are still
load-bearing are kept.

Verification for this snapshot is recorded in §6.

---

## 1. What works, end to end

### Reading the world
Parses Palworld 1.0 Oodle (`PlM`) saves that the usual Python tooling cannot
read at all. From the reference world: 1,907 Pals (2 in Dimensional Pal
Storage), 5 players, 11 bases, 5 guilds, 11,639 containers, 8.3 M items, 3,370
placed objects. From the live world it runs beside: 3,018 Pals, 16 bases.

Friendly names for everything — and since #69 they are **the game's own
strings** (client-pak L10N), not a third-party archive's: 1,805 item and 303
Paldeck descriptions, 140 region and 33 dungeon names, with `<itemName id=…/>`
rich-text references resolved and placeholders refused rather than leaked.
**16 languages** ship for the game's nouns (#107); dashboard chrome stays
English, which is the split the data supports (#109 records why).

### Not corrupting the world
The rule the whole project is built around: **never write unless the server is
provably stopped.** Four independent signals (REST API, TCP port, save-file
mtime, process scan) must agree, and anything ambiguous resolves to "running".
An HTTP 401 counts as running — something is listening.

Every mutation goes through `guarded_save_write`: re-check, full verified
backup, re-check, write, **re-read from disk**, verify, automatic rollback on
any mismatch. Sorting additionally proves conservation — every item total
identical before and after, checked twice.

### Editing (Phase 7 + later)
| Feature | Guarantee |
|---|---|
| Container sorting | Item totals conserved, verified after re-read; category order uses the game's own `typeA`/`sortId` |
| Slot editing | Target container matches plan, **every other container unchanged**; empty slots writable (#99) |
| Pal editor | Per-field bounds from game data; absent properties refused, not invented |
| Skills | Passives (≤4) and equipped moves (≤3), ids checked against the bundles |
| Work ranks | Editable to the game's own cap of 10, donor-copied shape (#53, #73) |
| Ownership history | Written as the save's own UUID type, shape-validated (#54) |
| Bulk Pal edits | All-or-nothing across the batch |
| Pal cloning | Both records created and paired; no other container may change length |
| Item creation | Durability record + slot written as one; eggs write `hatches` and verify the species on re-read (#38, #100) |
| Player editor | Spans two files; either mismatch rolls back the whole world |
| Guild move | Four structures updated atomically; solo-guild bases re-homed, never deleted |
| Import / export | Versioned, checksummed; `planHash` refuses a world that moved; prune-other-guilds option (#105, #120) |
| Coordinate teleport | Player `.sav` only; server must be stopped, verified on re-read |

### Understanding Pals (the post-phase layer)
- **Calculated stats** (`palstats`) with per-stat passive terms — 1,352 of the
  live world's 2,963 characters carry a stat-affecting passive (#72, #94).
- **Elemental resistances** (`palresist`): 311 of 1,905 Pals resist something;
  read from effect *types*, never prose, and never folded into an effective-HP
  figure no file states (#104).
- **Partner skills indexed by condenser rank** (#103) — why a condensed
  Direhowl is faster (0/10/12/15/20%) and a 4-star Silvegis shields harder.
- **Condenser → work suitability** (`condenser.py`, #74/#96): confirmed by five
  in-game readings, corroborated by the binary's own
  `GetWorkSuitabilityRankWithCharacterRank`; 262 of 343 species fully
  determined, the rest say `determined: false` rather than guessing.
- **Movement modes** (#110): `EPalMonsterMovementType` off the species
  blueprints — 30 Fly, 12 FlyAndLanding, 10 Swim — so "fastest rideable flyer"
  is answerable (Jetragon, 3,300) and the extractor refuses if its controls
  (Surfent/Surfent Terra, Jormuntide/Ignis) stop disagreeing.
- **Work/combat optimiser** scoped to the caller; matchups are badges, never
  sort keys, pinned on both sides of the wire.
- **Build planner** over the whole species table, with `raw` beside any
  multiplied figure and refusals carried in the payload
  (`condenserOnMovement: "viaPartnerSkill"`, `stackingKnown: false`).
- **Welfare** (#59), **drops** (#97), **habitats with level ranges** (478
  species, #48), **skins** (#41), **breeding planner** with gender-aware
  routes, obtainability classes, mutation passives (#75, #114) and the cakes'
  own table effects.

### The map
World objects: **59,396 across 13 categories** (ore, treasure, fishing, oil
rigs, Pal spawners, dungeons, NPCs, field bosses, skill fruits, junk, lotus,
collectibles, supply drops), viewport-culled, per-kind toggles, admin policy
per category. Plus 396 effigies with the GUIDs saves key on (game's own relic
icons, #70), 90 placed field bosses with levels (#55), 438 named NPCs, guild
markers (#83), live players, bases with radii, and discovery filtering
server-side. Two landmasses, two framings; Palpagos calibrated 157/157, World
Tree provisional and labelled.

### Progression & completion
Progression tab (#47): towers, field bosses (spawner-keyed, 89 not 90 — one
spawner has two levels), areas with a real denominator, effigies via the
non-legacy field (#101), milestone rewards named (#89, #115), NPC request
chains (#116) — the Pal-display half tracked, the item half honestly
`tracked: false`. Completion tracker (#67): every Pal, where to find it, how
to breed it.

### Access control
Seven roles, two independent gates (role capability ∩ security level), a route
allowlist that is not a prefix match, scrypt password hashing, server-side
revocable sessions, per-IP and per-username throttling, and an audit record on
every mutating action. `test_route_gates.py` enumerates the live app and
asserts both gates on every route.

### Server operations
Kick, ban, unban, announce, force-save, graceful shutdown and container
start/stop, all through `moderate.py` so **every one is audited** — including
failures. Metrics every 60 s, 30 days raw, host + game memory split (#76,
#77), gaps are data. Scheduled announcements consume missed windows. Settings
tab: all 119 keys editable, Pocketpair's own per-key help (#80), enum
dropdowns, INI write verification per key (#78) and the regeneration watch
(`iniwatch`) that measures whether this deployment's image rewrites the file.

### Reading the game's own files
Server pak: 473 DataTables catalogued (`docs/DATATABLES.md`), all 8 DataAssets
read (#113), Blueprint CDOs decode (347 tuning constants), world-cell actors
decode (NPCs, effigies, boss spawners), the binary is indexed (100,368
reflection identifiers, #111). Client pak: L10N for 16 languages, textures,
32 client-only tables — all cosmetic (#68). Three indexes exist so negatives
are checkable: `docs/datatables.json`, `docs/savefields.json`,
`docs/binsymbols.json`.

### Staying current with the game
`gameversion.py` reads the install's Steam `appmanifest` `buildid`; the banner
tells the operator "nothing for you to do" and hides maintainer commands
behind a toggle. `scripts/check-game-build.py --extract` diffs re-derived
positions against the bundles; `scripts/regenerate-bundles.py` is the runbook
as a script. **`docs/UPGRADING.md` is the ordered recipe**, and step 0 is
updating `refs/palworld` before diffing anything against it.

### Request cost
`viewcache` memoises per parse generation and per file stamp — and since
2026-08-16 **`per_file` keys on a caller-supplied name as well as the path**,
because two pairs of callers sharing a path was a production 500 (§6.1).

---

## 2. Numbers worth keeping

Every one of these is measured against real data, not quoted.

| Fact | Value | How it was established |
|---|---:|---|
| Streaming cell size | 25,600 | 174/174 fast-travel points land on an occupied cell |
| Effigies | 396 | Package export map; GUIDs verified against saves |
| Static world objects | **59,396** in 13 categories | Pak extraction; re-derived 2026-08-16 with zero diffs |
| Placed field bosses | 90 (89 spawners) | Positions 90/90 on the cell grid; both size controls worse |
| Movement-mode overrides | 31 files → 52 non-ground species | Two swimmer/land-variant pairs are the control |
| Pals working at a base | 165 of 1,905 | `WorkerDirector` join; 44/44 bases across four worlds |
| Tower bosses | 8 | Fast-travel names × client-pak localisation, two unrelated sources |
| Fast-travel points | 174 | Joins to saves 117/117 and four more players clean |
| Level cap | 80 | `CharacterMaxLevel` in the settings CDO — read, no longer community-sourced |
| Work-rank cap | 10 | `WorkSuitabilityMaxRank`, corroborated twice |
| Condenser cost | 4/8/12/24 | `CharacterRankUpRequiredNumMap` |
| Max equipped moves / passives | 3 / 4 | Never exceeded across 1,905 Pals |
| Pals above their EXP band | **0** of 1,905 | Why that rule is one-sided |
| 1.0 server settings | 119 | `DefaultPalWorldSettings.ini` |
| uid references a key-list remap misses | **1,836** | Counted against the reference world |
| Build output after tracing excludes | 73 MB | was 5.8 GB |
| GET routes returning non-500 in a full sweep | **100 of 100** | 2026-08-16, refworld and the live world, worst-case cache order |

### Endpoint latency, 3,018-Pal live world (TestClient, warm)

| Endpoint | Warm | Payload |
|---|---:|---:|
| `/api/pals` | 66 ms | 7.9 MB |
| `/api/optimise/work?work=…` (as the UI calls it) | 60–70 ms | 6 KB |
| `/api/optimise/work` (all 13 types — no UI caller) | ~645 ms | 109 KB |
| `/api/breeding/palbox` | 45 ms | 1.0 MB |
| `/api/mapobjects` | 25 ms | 2.4 MB |
| `/api/bases`, `/api/players`, `/api/items` | 3–5 ms | ≤165 KB |

Headroom: costs scale roughly linearly with Pal count; a 10,000-Pal world
projects to ~200 ms `/api/pals` and a ~26 MB payload — server-side fine, and
the payload is the thing to watch (verify the deployed Next server is sending
`Content-Encoding: gzip`; `compress` is on by default and not disabled).
Parse: ~10 s niced on the 55 MB reference world, ~13 s on the 73 MB live one,
in a separate worker at idle priority with the RAM handed back on exit.

### Corrections this project has made to its own claims
The full ledger lives in `AGENTS.md`; the pattern is recorded there as rules
(sample by variant, never by index; a sweep of one surface is not a search of
the game; enumerate by class, not by name). Highlights that changed shipped
behaviour: effigies 313→396, level cap 100→80, EXP one-sidedness,
`unknown_species` as advisory, field-boss levels "unavailable"→bundled,
"element variants never breed"→81 named pairings, "no `BP_Pal_*` in the
server pak"→1,831 blueprints under `BP_<Species>`.

---

## 3. Known gaps

**Blocking nothing, but worth knowing:**

- **World Tree orientation is unverified.** Extent exact, orientation needs one
  real point on that landmass; `fit-worldtree.py` is the recorded negative.
- **Non-Steam (Xbox/PS5/Mac) players are unverified** — task #33.
  `docs/CROSSPLAY.md` has what is known (now including the community-verified
  operational facts) and the three checks to run the day one joins.
- **Condenser vs movement — CLOSED from the files** (task #106, 2026-08-17).
  Five enumerable surfaces, zero movement members — the decisive one is
  `EPalCharacterStatusOperationName = {Attack, Defence, HP, WorkSpeed}`, the
  game's own vocabulary for the pipeline the rank bonus feeds. Shipped as
  `condenserOnSpeedColumns: "absentByEnumeration"` (never `false` — names are
  not values). `scripts/measure-speed.py` remains as an optional confirmation:
  a 1.0 ratio on a rank-skill-free Pal closes the last gap; any other reading
  would mean the enum lies, which is worth knowing loudly.
- **Dungeon entrances are not extractable from the pak** — interiors are
  off-grid sub-levels; ~15 overworld entrances, the rest runtime-spawned.
- **Respawn timers have no positions.** The save knows *that* a node is
  respawning, the pak knows *where* nodes are, and no id connects them; the
  unblock is teaching `extract-world-objects.py` to capture instance GUIDs the
  way `extract-effigies.py` does (byte offsets differ per class — real work).
- **Player and technology imports are refused.** Container and Pal imports work.
- **`fieldBosses` and `areasFound` denominators** are honest unions where the
  game enumerates nothing.
- **Dashboard chrome is English** (#109) — localising it means sourcing
  translations, not a framework; `docs/TRANSLATING.md` + `docs/chrome-strings.json`
  are the contributor package (631 strings).
- **No 2FA or password-reset flow.**
- **S7 (CSRF tokens) and S11 (dependency scanning)** remain open in
  `docs/AUDIT.md` §5; mitigated rather than closed.
- **Multi-image Docker validation was done from image metadata, not runs.**
- **Palworld 1.1 is not bundled or verified yet.** The data is v1.0.3's and no
  1.1 save has been parsed. §6.3 has the state and both TODO lists.

---

## 4. Things deliberately not built

- **Teleport over RCON** — the binary has no coordinate form and both admin
  teleports anchor to the issuing admin's character, which a headless
  dashboard does not have.
- **A mutation *rate*** anywhere in breeding — the model's constants are
  native and unreadable; the game's own quotes travel instead.
- **A day/night flag** — `PalWorldTime_GameStartHour = 5` is unverified as a
  seed or an offset, and a wrong "it is night" reads as a fact about the world.
- **`TransportItemDirector` on the Bases tab** — decoded, verified, and
  unlabelled; an (item, position) pair with no honest caption is not a feature.
- **A `mountMode` from speed-column patterns** — scored 13.5% precision
  against the game's own answer once that answer existed. The real
  `MovementType` shipped instead.

---

## 4b. What could be built next — data already mined, nothing reads it

Ranked by value over effort; every source named is already indexed or bundled.

| Candidate | Source, already in hand | Effort |
|---|---|---|
| **Dungeon guide** — per-dungeon enemies, loot and rewards | `DT_Dungeon*` (59/32/162 rows, catalogued, unread) + the 33 bundled dungeon names | medium |
| **Respawn-timer map pins** — "this ore/chest comes back in N hours" | The save's 31,824-slot spawner state (verified); blocked on capturing instance GUIDs in `extract-world-objects.py` the way `extract-effigies.py` does — per-class byte offsets, real work | large |
| **Player-buff passives on the player page** — the 50 effect types targeting the trainer (`Fishing_*`, step attacks…) | `passive_effects.json.gz`, 273 effects currently rendered nowhere | small |
| **Per-player oddments** — `NPCTalkCountMap`, `MutationCount`, oil-rig/camp counters | `RecordData`, indexed since #117 | small |
| **Egg-move surfacing** (#64's open half) | breeding tables + `moves.json.gz` | medium |
| **Sortable Players roster and Items catalogue** | UI only — the two remaining unsortable tables (`my-pals` is the pattern to copy) | small |
| **Chrome translations** (#109) | `docs/chrome-strings.json` (631 strings) + `docs/TRANSLATING.md`; waits on a human translation, not a framework | contributor-gated |

---

## 5. Open items

### Needs the operator
| # | Item |
|---|---|
| — | **World Tree**: build or open anything on that landmass to confirm orientation |
| 33 | **Non-Steam players**: surfaces itself when a console player joins |
| 106 | *(closed — answered from the files; a `measure-speed.py` run is optional confirmation only)* |

### Optional hardening, none gating a LAN deployment
| # | Item | Size |
|---|---|---|
| S7 | CSRF tokens (mitigated by `SameSite=Lax` + POST-only mutations) | small |
| S11 | `npm audit` + `pip-audit` in CI | small |
| — | Run-validate the jammsen image (metadata-validated today) | medium |
| 109 | Chrome translations, when a contributor provides one | medium |

---

## 6. Verification for this snapshot

Run on 2026-08-16 against the current tree:

| Check | Result |
|---|---|
| `pytest -m "not integration"` (backend unit) | **all passed, 0 failed** (~3 min) |
| `pytest` (full, incl. integration against a real world) | **2,043 passed, 0 failed** |
| `npm test` (vitest) | **153 passed** |
| `npx tsc --noEmit` | clean |
| Full GET sweep, every route, real worlds | **100 requests, 0 failures, 0 skipped** |
| `check-game-build.py --extract` vs installed 24466863 | **13/13 categories, 59,396 objects, zero diffs** |
| `extract-game-settings.py --verify` | 2 known constants match; walk ends 41,416/41,420 |

### 6.1 Findings from this pass

**Two `viewcache.per_file` callers per path, and the cache keyed on the path
alone.** `crafting` and `itemsource` both cache an index built from
`economy.json.gz`; `buildplanner`'s species table shared `gamedata.json.gz`
with the item catalogue. Whichever endpoint ran first seeded the entry and the
other was handed a dict of the wrong shape — a 500 on every crafting tree once
the Items panel had loaded (the reported "sorting by attribute gives error
500"), and in the opposite order a *silently corrupt* item catalogue with a
200. Both passed every test that exercised one module at a time. `per_file`
now takes a required key, mirroring `per_files`, whose docstring had already
recorded this exact failure class. This also retro-explains the earlier
"crafting tree renders empty" reports: before the index restructure the
poisoned lookup returned `None` and the tree was empty rather than broken.

**`/api/backups` 500ed when the backup volume is unmounted or read-only** —
`PermissionError` escaping `os.makedirs`. It now returns `available: false`
with the reason and directory, and the tab says "check the volume is mounted"
— the ban-list rule: "we could not look" and "there are none" are different
answers.

**Provenance:** build 24466863 verified as a no-pak-change build (binary-only
update); server-pak-only artifacts stamped accordingly, mixed-source ones
keep their extraction stamp. `reference_totals.json` and
`server_defaults.json` gained the provenance entries they never had.

**Docs:** `docs/UPGRADING.md` written (the ordered update runbook — step 0 is
updating the reference install first); `docs/CROSSPLAY.md` extended with the
community-verified operational facts (Steam uid = low 32 bits of SteamID64;
console admin actions key on the in-game UID; `CrossplayPlatforms` +
`-publiclobby` + community-list requirements).

### 6.2 The v1.0.3 refresh (2026-08-17) — the runbook's first real run

The operator supplied the v1.0.3 server pak (build **24575149**, public
2026-08-12) and the UPGRADING.md procedure ran end to end:

- **File listing:** 18 added / 10 removed of 158,452 — case renames, a
  mod-crash dialog, Holy Water sounds. No new tables, species or map cells.
- **DataTable byte-diff:** 771 files changed in place, 754 of them
  localisation text; **17 mechanics tables** (raid boss, item, loot, recipe,
  build-object, base-camp task).
- **Positions:** 59,396 of 59,396 world objects unchanged — no map
  recalibration.
- **`regenerate-bundles.py`:** 22 bundles byte-identical, 6 changed. The real
  changes: OilPump build cost halved and output 120→150/s, Yakushima raid
  rewards rebalanced, World Tree loot tables +1 entry each,
  `SkillCard_Psychokinesis` became legal (which failed the 575-item legality
  pin exactly as designed — now 574, with the story in the test).
- **Language packs no longer lag** (follow-up, same day): `l10n.py` now
  prefers the server pak's own `L10N/<lang>/` tables — tagged, decoded by
  `uassettable`, verified by a full 236k-row sweep and an English cross-check
  against the independently-cooked client pak (14,425 identical, 339 differing
  = exactly v1.0.3's edits). The packs, gamedata names and guild strings all
  regenerate from the server pak now, so they refresh with every server
  update; the 40 GB client pak is only needed for icons/textures.
- Unit suite green against the new bundles; the full 2,043-test suite was
  green immediately before the refresh.

### 6.3 Palworld 1.1 (2026-12-24): prepared, NOT refreshed

**The bundles are still v1.0.3's (build 24575149).** Four releases have shipped
since: v1.0.4 (2026-09-07), v1.0.5 (2026-09-15), v1.1 "Side by Side"
(2026-12-15) and v1.1.1 (2026-12-21). The public dedicated-server build is
**27406539**. `refs/` was not available for this pass, so the UPGRADING.md
procedure did not run: no bundle was regenerated, no test pin moved, and **no
`gameBuild` stamp was touched**. A stamp without a re-derivation would hide the
banner while the data is still old, which is the one thing the stamps exist to
prevent.

What a 1.1 server gets from this tree today:

- The banner ("Palworld updated — some new content may not be named yet") shows,
  as designed. Nothing bundled goes wrong retroactively.
- New characters fall back to `humanize()`. Run against the shipped
  `gamedata.json.gz`: `GYM_LilyQueen_Otomo` reads "GYM Lily Queen Otomo",
  `SorajimaBoss` reads "Sorajima Boss", `BOSS_KingWhale_2` reads "King Whale 2".
  Those ids come from PalworldSaveTools v2.4.6's data, not from the pak, so they
  are examples of the fallback and not a list to hand-enter.
- **Reading a 1.1 save is unverified.** Pocketpair published nothing about the
  save format and no 1.1 save has been parsed here. The pinned parser
  (`Dockerfile`, `PALSAV_REF=87fb4081`, 2026-08-19) predates 1.1.

What 1.1 changed that the dashboard cares about, from the official notes: every
tower boss except Zoe is recruitable, with a stronger second version after the
World Tree; the tower bosses' Pals hatch from eggs; a Radiant Mutated Egg from
the Ancient Hatchery; Extreme difficulty for Panthalus and the World Tree boss;
22 Pal skins; new buildings (Weapon Mount, diagonal fences, Coralum Quarry, a
Transmission-type Expedition Station); production queues, chest filters and
base-Pal groups; many object, spawn and NPC positions corrected. No new map
area, element or work type, no level-cap change, no stated formula change. The
REST endpoint list and the 97 documented config keys are the same in the 1.0.4
and 1.1.0 server guides. v1.0.4 added a fishing-minigame world setting;
`server_defaults.json` has no fishing key, so that one is missing here too.

**TODO, needs `refs/` but no server** (UPGRADING.md §3, in order):

- [ ] Update `refs/palworld` to 27406539 with steamcmd; refresh
      `refs/Pal-Windows.pak`; replace `refs/PalWorldSaveTools-main.zip` with
      v2.4.6 (icons, map images, catalogue membership, breeding layer).
- [ ] `check-game-build.py`, `--extract`, then `--write` for
      `worldobjects.json.gz`.
- [ ] `regenerate-bundles.py`; read every refusal.
- [ ] `server_defaults.json` by hand from the new `DefaultPalWorldSettings.ini`
      (no script; still stamped 24370498).
- [ ] `pal_breeding.json.gz` / `pal_db.json.gz` against palcalc v1.23.2.
- [ ] Stamp `gameBuild` for what was regenerated and replace the 27406539 note
      in `provenance.json` with what actually changed.
- [ ] Re-pin the bundle counts the new rows move, each with its reason:
      `test_gamedata.py` (technology, Paldeck forms and numbers, the 753 Pal
      rows), `test_item_legality.py` (574), and the 753 pins in
      `test_completion.py`, `test_full_stomach.py`, `test_movement_modes.py`,
      `test_workassign.py`.
- [ ] Look at both map images against the fast-travel points if
      `install-map-assets.py` changes them.

**TODO, needs a 1.1 save or a running 1.1 server:**

- [ ] Parse a 1.1 save with the current `PALSAV_REF`; bump it (upstream v2.4.6
      is `fa5bbd83`) only with that save to test against.
- [ ] Recruited tower bosses: how they appear in `CharacterSaveParameterMap`,
      that the `GYM_*_Otomo` rows stay out of the Paldeck, and whether a quest
      row adds a stray form to a real species.
- [ ] `TowerBossDefeatFlag` after an Extreme clear or a recruit mission
      (`progresscheck.COUNTED_BATTLE_KINDS`; `reference_totals.json` keeps
      `towerBosses: 9`).
- [ ] A hatched Radiant Mutated Egg Pal against `palstats.py`: a new stat term,
      or only better rolls or a passive.
- [ ] New save fields (production queue, chest filters, base-Pal groups, skins)
      through `scripts/mine-savefields.py`, before save editing or export is
      trusted on a 1.1 world.

**`/DestroyPlayerBuilding <PlayerUID or UserId>` is not wired in.** It is the one
new admin command in the 1.1.0 server guide, and it is a chat/RCON command, not
a REST endpoint. The dashboard talks to the server over REST only and has no
RCON client, so there is nothing to attach it to; adding one for a command that
deletes every structure a player owns needs a live 1.1 server to test against.
