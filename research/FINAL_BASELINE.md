# Final Original Gameplay Baseline

## Result

The strongest available historical evidence is the read-only adventure database
and final autosave in `baseline-champion`. It proves a Red adventure with eight
gym victories, five Hall of Fame entries, 84 owned species, 130 seen species,
15,312 money and postgame activity. The final autosave reports 28:37:09 at
Cerulean Cave 2F. The latest statistics row reports 29.09 recorded hours,
which is consistent with the rounded 29:03 dashboard report. These clocks are
not treated as identical.

The supplied `baseline-4-badges` directory was not present and is not used as
evidence.

## Evidence matrix

| Claim | Evidence | Status |
| --- | --- | --- |
| Red cartridge identity | Same SHA-1 `ea9bcae617fdf159b045185467ae58b2e4a48b9a` in both bundles and checkpoint metadata | Verified |
| Eight gym victories | Eight badge events and final decoded flags | Verified |
| First Championship | `Champion! League victory #1` at 22:17:50 | Verified |
| Five Championship completions | Five numbered Champion events and five League claims | Verified |
| Hall of Fame count five | Final autosave and final progress row | Verified |
| 84 owned | Final autosave and final progress row | Verified |
| 165 areas | User report and 165 run-memory map ids. Saved `seen` is 130 | Partially verified. Counters differ |
| 15,312 money | Final autosave decode | Verified |
| Postgame | Post-HOF maps, collection projects, rematch project and rewards | Verified |
| Complete consecutive League replay | Historical event sequence only | Not replay-validated |

## Gym timeline

| Badge | Leader | Playtime |
| --- | --- | --- |
| Boulder | Brock | 0:45:38 |
| Cascade | Misty | 3:15:23 |
| Thunder | Lt. Surge | 4:21:59 |
| Rainbow | Erika | 5:14:00 |
| Soul | Koga | 8:34:06 |
| Marsh | Sabrina | 11:10:37 |
| Volcano | Blaine | 13:01:39 |
| Earth | Giovanni | 13:15:45 |

The final autosave independently decodes all eight badge flags as true.

## League timeline

The first historical run that reached the Champion records Lorelei at 21:55:05,
Bruno at 21:58:51, Agatha at 22:02:39, Lance at 22:11:28, rival MIKE at
22:17:05 and Hall of Fame victory #1 at 22:17:50. The five Champion events
occur at 22:17:50, 23:43:44, 25:23:43, 26:04:23 and 27:03:41.

The database also records repeated League blackouts, including Agatha, Lance
and the Champion's Room, plus repeated `Went in unready` decisions caused by
low HP or depleted PP.

## Final party and resources

| Pokémon | Level | Moves |
| --- | ---: | --- |
| Snorlax | 84 | Hyper Beam, Surf, Strength, Body Slam |
| Charizard | 53 | Flamethrower, Cut, Earthquake, Slash |
| Beedrill | 59 | Poison Sting, Twineedle, Fury Attack, Focus Energy |
| Weezing | 47 | Tackle, Smog, Sludge, Smokescreen |
| Fearow | 45 | Fly, Fury Attack, Mirror Move, Drill Peck |
| Hitmonchan | 30 | Comet Punch, Agility, Strength |

The final decoded storage count is 11. The final statistics row records 117
held, 112 captures, 1,858 battles, 6,283,345 active frames, 155,654 damage
dealt, 31,474 damage taken and 14 high-quality held Pokémon.

## Measurable opportunities

1. The first Champion party had Snorlax at level 73 while the other members
   ranged from level 38 to 55.
2. The fifth Champion party still had level 30 Hitmonchan beside level 83
   Snorlax.
3. League legs were repeatedly attempted with named party members below half
   HP or with strong PP depletion.
4. Collection and rematch work continued after the first Championship while
   the party remained unevenly trained.

These facts support multi-fighter readiness, bounded preparation, role-aware
acquisition and protection of valuable members. They do not prove an optimal
replacement team or minimum completion time.

## Source anchors

- [`pokesim/events.py`](../pokesim/events.py) records badges, trainer wins,
  blackouts, Champion transitions and maps.
- [`pokesim/replay/state_report.py`](../pokesim/replay/state_report.py) reuses
  the snapshot decoder for badges and League fields.
- [`pokesim/replay/validate_progress.py`](../pokesim/replay/validate_progress.py)
  runs bounded checkpoint replays without rewinds.
- [`packages/pokecore/src/pokecore/state.py`](../packages/pokecore/src/pokecore/state.py)
  decodes typed Red state.
- [`packages/pokecore/src/pokecore/save_summary.py`](../packages/pokecore/src/pokecore/save_summary.py)
  defines Hall of Fame and stage semantics.

The private adventure metadata says `policy: strategic`. This is therefore a
baseline of the existing v0.7.7 strategic policy behavior, not proof of a
future opt-in Strategic Trainer mode.
