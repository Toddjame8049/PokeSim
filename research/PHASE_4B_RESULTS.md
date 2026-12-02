# Phase 4B Results

## Outcome

Phase 4B adds a read-only real-state adapter to the existing advisory evaluator. It does not
create goals, alter policy arbitration, catch, train, replace, or change battle decisions. The
adapter is explicitly enabled only for Pokemon Red and is called through
[evaluate_snapshot](../pokesim/strategy/team_evaluation.py). Original mode still returns an empty
advisory result.

## Changed files

- [team_evaluation.py](../pokesim/strategy/team_evaluation.py) now normalizes existing party and
  storage records, delegates readiness and PC worth to existing policy modules, derives types and
  evolution opportunities from generated data, reports usable move names, and preserves unknown
  HP, PP, and readiness as unknown.
- [test_team_evaluation.py](../tests/test_team_evaluation.py) covers the corrected unknown-data,
  capability, usable-move, defensive-matchup, evolution, duplicate, protection, Red-only,
  determinism, and Original-mode behavior.
- [TEAM_EVALUATION_RESULTS.md](./TEAM_EVALUATION_RESULTS.md) records the corrected formulas and
  adapter boundary.

No application gameplay policy, emulator, ROM, checkpoint, Docker file, or private input was
modified.

## Corrected evaluation semantics

The adapter calls the existing `readiness`, `next_opponent`, `release_rated`, and
`stays_in_party` functions. It calls [stored_strength](../pokesim/pokemon.py) for decoded party
records with DV and stat experience data. It does not add a second decoder or a second PC-worth
oracle.

An individual is a capable fighter only when all required evidence is present: HP is known and at
least the existing `READY_HP` threshold, current PP is known and positive, battle effectiveness is
positive, and existing matchup readiness is known and at least `READY`. Level difference affects
the explanation and estimated training cost only. It no longer acts as a hidden level-equality
requirement.

Offensive coverage is derived from moves whose current PP is positive and from the existing move
data. Missing PP does not make every move usable. Defensive weaknesses use the existing type
effectiveness function and generated move data. The team-level weakness report means a damaging
attack type that is a weakness for every typed member. It is not a claim that each member resists
every other type.

Storage alternatives retain the existing PC-worth status and reason. Protected storage members
are not offered as replacement or training recommendations. Candidate benefits are evaluated
against the resulting whole team and are indexed by storage position, so duplicate storage species
cannot overwrite each other or produce repeated advice.

Training cost remains an estimate expressed in levels and readiness deficit. It is not a measured
frame cost. Frame costs require a replay or training trace and are not inferred by this adapter.

## Private checkpoint evidence

The read-only evaluation used the private Red checkpoint set under
`C:\Users\todd\PokeSim-Private\baseline`. Input files were not written. The following stage
coverage is decoded evidence from the available states:

| Checkpoint | Stage evidence | Badges | Party levels | Capable fighters | HP or PP caveat |
| --- | --- | ---: | --- | ---: | --- |
| `auto-v1-1795976097657722094.state` | Cerulean City | 1 | 23, 6, 24, 13, 11, 13 | 1 | Duplicate species 36, five evolution opportunities |
| `before-stall.state` | Vermilion City and gym approach | 2 | 28, 26, 13, 11, 15, 14 | 1 | HM protection retained, no member at the opponent threshold by level alone |
| `league-entry.state` | Lorelei's Room and League entry | 8 | 82, 52, 59, 47, 45, 30 | 1 | One member below the existing HP threshold, five PC-worth alternatives |
| champion `before-stall.state` | Cerulean Cave post-Champion activity | 8 | 84, 53, 59, 47, 45, 30 | 0 | Primary member HP ratio 0.4797, below `READY_HP` |

The Cerulean state is the available early duplicate-heavy scenario. The autosave sequence confirms
the transition through Route 24, Cerulean City, Route 25, Underground Path, Route 6, S.S. Anne,
Route 11, and Vermilion City. A separate four-badge private directory was not present in the
available workspace inputs, so no four-badge claim is made.

The adapter reported usable PP totals for the above party rows as follows, in party order:

- Cerulean: 101, 35, 112, 80, 35, 20
- Vermilion: 105, 105, 80, 35, 55, 85
- League entry: 50, 90, 104, 95, 75, 60
- Post-Champion: 46, 75, 105, 95, 75, 60

It also reports the actual usable move names in each `PokemonEvaluation.usable_moves` tuple from
the existing generated move table. The checkpoint-level report does not copy move tables into
research because the generated game data remains authoritative and the raw private JSON contains
the detailed move records.

The existing decoded post-Champion party record provides this verified move evidence for the
corresponding six members:

| Pokemon | Level | Moves |
| --- | ---: | --- |
| Snorlax | 84 | Hyper Beam, Surf, Strength, Body Slam |
| Charizard | 53 | Flamethrower, Cut, Earthquake, Slash |
| Beedrill | 59 | Poison Sting, Twineedle, Fury Attack, Focus Energy |
| Weezing | 47 | Tackle, Smog, Sludge, Smokescreen |
| Fearow | 45 | Fly, Fury Attack, Mirror Move, Drill Peck |
| Hitmonchan | 30 | Comet Punch, Agility, Strength, one empty slot |

The early Cerulean and Vermilion checkpoint metadata exposes party species and levels but not a
complete human-readable move ledger in the checkpoint JSON. Their actual move and PP values remain
available through the state decoder and are surfaced by the adapter as `usable_moves` and
`usable_pp`. No unobserved early move names are asserted here.

Observed offensive type coverage was `BUG, NORMAL, POISON, FIRE, GRASS` at Cerulean,
`BUG, FIRE, GRASS, NORMAL, POISON` at Vermilion, `BUG, FIRE, FLYING, NORMAL, POISON, WATER` at
League entry, and `BUG, FIRE, FLYING, GROUND, NORMAL, POISON, WATER` post-Champion. The adapter
found no universal team weakness at the League-entry or post-Champion checkpoints. It correctly
reports individual and team information as separate concepts.

## Verification

- Phase 4B evaluator tests: 15 passed.
- Existing strategy, readiness, battle-power, replay-reporting, and mode regression set: 61 passed,
  48 skipped by existing slow or platform markers.
- Ruff 0.16.9: passed for `pokesim`, `tests`, and `conftest.py`.
- The pinned uv executable was found at `C:\Users\todd\.local\bin\uv.exe`, version 0.13.10.
- The first test command inherited repository xdist options while plugin autoload was disabled.
  That invocation was a command configuration error, not a test failure. The corrected bounded run
  used `-o addopts=''` and completed successfully.

The existing bounded Original replay equivalence remains the Phase 4 evidence: 18,012 frames,
18 owned Pokemon at both ends, one recovery, Vermilion Gym as the ending map, and matching
checkpoint SHA-256 and policy fingerprint. The adapter is not connected to replay policy, so no
Original decision path is changed.

## Remaining blockers

- The private set does not provide a distinct four-badge checkpoint.
- The adapter is advisory only. Recommendations are not yet translated into existing Goal System
  V2 offers.
- A measured frame-based training cost requires a bounded training replay and remains unvalidated.
- Storage reports are limited to the PC entries exposed by the existing checkpoint decoder.
- No Strategic Trainer gameplay improvement is claimed by this phase.
- Upstream comparison remains an external-access blocker documented by earlier research.
