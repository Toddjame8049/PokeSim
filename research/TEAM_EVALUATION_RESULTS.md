# Team Evaluation Results

## Scope

Phase 4 adds a deterministic advisory evaluator for Strategic Trainer mode. It does not create
goals, alter arbitration, catch a Pokemon, replace a party member, train a member, or execute a
recommendation.

The implementation is [team_evaluation.py](../pokesim/strategy/team_evaluation.py). It is exposed
through [strategy/__init__.py](../pokesim/strategy/__init__.py), but no existing policy imports it.
Original mode returns an empty advisory result and does not load strategic knowledge.

## Metrics and formulas

- `battle_effectiveness` uses an explicit snapshot value when present, otherwise the existing
  [battle_power](../pokesim/battle_power.py) calculation. Invalid or incomplete records produce
  zero rather than a new mechanical estimate.
- `matchup_readiness` uses an existing supplied readiness score. The authoritative threshold remains
  `READY = 75` from [readiness.py](../pokesim/planning/readiness.py).
- `hp_ratio` is `hp / max_hp`, bounded to 0 through 1. The existing `READY_HP = 0.5` threshold is
  reused.
- Usable PP is the sum of supplied current PP. Missing PP remains unknown and does not qualify as
  healthy or capable. `usable_moves` reports the names of moves whose current PP is positive.
- A capable fighter requires known HP at or above `READY_HP`, known positive usable PP, positive
  battle effectiveness, and known matchup readiness at or above `READY`. Level difference is an
  explanation and cost signal only. It is not a hard equality or capability gate.
- Role coverage is the union of explicitly supplied roles. Offensive coverage is the union of
  explicitly supplied move coverage. No new type or move table is created.
- Training cost is the level deficit plus one tenth of the readiness deficit.
- Marginal team improvement is the count of new roles an alternative adds.
- Replacement benefit is alternative battle effectiveness minus the weakest non-protected party
  member's effectiveness.
- Protected members are explicitly protected members, starters, HM-protected members, or members
  marked by the caller. The evaluator never removes or changes them.

Guide recommendations are accepted only as optional `knowledge_priors`. A prior contributes only
when the caller marks its `validation_status` as `verified`. Confidence is not treated as a calibrated
probability.

## Test results

- Evaluator and mode tests: 20 passed.
- Existing strategy and readiness regression set: 34 passed, 48 skipped by the repository's slow
  and platform markers.
- Ruff 0.16.9: passed for `pokesim`, `tests`, and `conftest.py`.
- Compileall and `git diff --check`: passed.
- One initial persistence run hit the sandbox shared temporary-directory permission error. The same
  test passed with a workspace-local basetemp. This was an environment issue, not a test failure.

## Private checkpoint evaluation

The existing read-only state reports were inspected. The before-stall report represents Vermilion
Gym with two badges and party levels 28, 26, 13, 11, 15 and 14. With no explicit role annotations,
the evaluator correctly reports zero capable fighters and no inferred coverage. This is a limitation
of advisory input annotations, not a new decoder.

The Phase 3 League-entry artifact represents Bruno's Room after Lorelei, with eight badges and party
levels 82, 52, 59, 47, 45 and 30. Against an opponent level of 60, one member is capable under the
defined advisory metric. The spread is evidence for multi-fighter preparation, not a claim that a
different party would win.

The existing state decoder and replay reporting remain the source of maps, badges, party, PP, moves,
and League events.

## Replay equivalence

The existing `before-stall.state` replay was rerun for 18,000 frames. It consumed 18,012 frames,
started and ended with 18 owned Pokemon, recorded one recovery, and ended in Vermilion Gym. The
previous Phase 2C report matched on edition, frames, owned counts, recovery count, final map,
checkpoint SHA-256, and policy fingerprint. This is a bounded Original-mode equivalence check, not
a Strategic Trainer gameplay result.

## Remaining limitations

- The Phase 4B adapter now supplies types, usable moves, readiness, evolution opportunities, and
  existing PC worth rows from the current state and policy modules. Missing fields remain unknown.
- PC worth is not changed or duplicated. The adapter calls the existing team release oracle before
  marking storage members protected or available for advice.
- No automatic recommendation execution is implemented.
- Upstream comparison remains the Phase 3 documented blocker because outbound repository access was
  unavailable. No upstream code was copied.
