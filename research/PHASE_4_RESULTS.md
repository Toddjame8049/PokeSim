# Phase 4 Results

## Outcome

Implemented the smallest advisory foundation for intelligent team evaluation. The evaluator is pure,
deterministic, explainable, Red-only for Strategic Trainer mode, and disconnected from gameplay
decisions. Original mode remains unchanged.

## Changed files

- [pokesim/strategy/team_evaluation.py](../pokesim/strategy/team_evaluation.py) adds the advisory
  metrics, dataclasses, Red gate, protection rules, and recommendation explanations.
- [pokesim/strategy/__init__.py](../pokesim/strategy/__init__.py) exports the advisory interface.
- [tests/test_team_evaluation.py](../tests/test_team_evaluation.py) covers duplicate-heavy, uneven,
  balanced, weak moveset, type and role coverage, PC alternatives, protections, version gating,
  determinism, and Original mode.
- [pokesim/app/manager.py](../pokesim/app/manager.py) imports the existing strategy explanation in
  the strategy PATCH route. This fixes a Ruff-detected Phase 3 route error without changing its
  behavior.

## Design decisions

The evaluator is not a planner. It returns immutable data and advisory recommendations. Existing
Goal System V2 records remain responsible for execution, monitoring, persistence, backoff, and
arbitration. No policy or candidate score was changed.

The evaluator reuses [battle_power.py](../pokesim/battle_power.py) and readiness thresholds from
[planning/readiness.py](../pokesim/planning/readiness.py). It accepts explicit snapshot fields so
read-only checkpoint tools can call it without adding duplicate decoders. It does not infer types,
moves, availability, evolution, or PC worth from a second database.

Recommendations are bounded to eight records, sorted deterministically by benefit, cost, and species.
Negative replacement benefit is preserved as evidence that a candidate adds coverage but is not a
strict power replacement. Protected members are excluded from replacement comparisons.

## Validation

The focused evaluator suite passed 20 tests. The existing strategy and readiness subset passed 34
tests with 48 expected skips. Ruff 0.16.9 passed. Compilation and whitespace validation passed.

The bounded replay equivalence check passed with matching stable fields and input checksum. No
private ROM, checkpoint, Docker container, Ubuntu environment, or application gameplay decision was
modified.

## Recommended next increment

Add a read-only adapter at the existing state inspection boundary that supplies normalized move
coverage, roles, evolution candidates, and the existing PC worth rows to this evaluator. Keep that
adapter advisory and behind Strategic Trainer mode. Only after its output is replay-tested should a
future phase translate a recommendation into an existing bounded Goal System V2 offer.

## Blockers

No replay-validated strategic recommendation exists yet. The private early and League-entry states
do not carry all role annotations needed for meaningful coverage analysis. Upstream comparison was
not available because outbound repository access remains blocked. These are documented limitations,
not claims of strategic gameplay completion.
