# Phase 5 Results

## Outcome

Implemented the first controlled Red-only Strategic Trainer gameplay change. Incidental duplicate
captures now require both the existing PC worth verdict and a positive marginal team signal. Original
mode keeps the existing capture path and reporting shape.

This is a narrow catch filter. It does not replace party members, create training goals, change battle
mechanics, or add a planner.

## Changed files

- `pokesim/strategy/catching.py` adds the explainable duplicate decision adapter. It consumes the
  existing evaluator and accepts the existing PC worth result rather than creating a storage oracle.
- `pokesim/policies/battle.py` applies the adapter at the shared incidental capture funnel. Unknown
  species are not treated as favorable in Strategic Trainer mode.
- `pokesim/policies/strategic.py` activates the mode from validated settings, protects the Red starter,
  applies the same gate in Safari, records explicit repeat-target exceptions, and disables the enhanced
  path when the collection version is not Red.
- `pokesim/policies/__init__.py` passes the validated per-adventure mode into `StrategicPolicy`.
- `tests/test_strategic_catching.py` adds five focused regressions.

Existing Phase 2C, Phase 3, Phase 4, and Phase 4B files were preserved.

## Decision rules

The shared battle path still handles missing species, required HM carriers, shiny encounters,
legendary encounters, storage reserve checks, and active collection targets before or outside the
duplicate filter. An owned duplicate reaches the new adapter only after the existing `keeps` callback
has supplied the PC worth result.

The adapter reports species, copy count, PC worth, strategic benefit, exception, and reason. It computes
the marginal result by evaluating the current party and the party plus the encounter as a candidate.
The evaluator uses usable moves and existing generated Red data. A duplicate is accepted only when the
PC worth result is true and the marginal result is positive.

The existing `repeat_target` path remains an explicit exception. It is already controlled by the
collection project and PC worth logic. Safari now uses the same incidental gate when it is not an
explicit repeat target.

The Red starter is protected by resolving its generated species identifier from the starter name. The
protection prevents the duplicate evaluator from treating that member as a replaceable baseline role.
Unknown encounter data and unavailable storage data are rejected as unknown, not scored as favorable.

## Validation

| Check | Result |
| --- | --- |
| New Strategic Trainer regressions | 5 passed |
| Focused combined regression set | 55 passed, 5 skipped |
| Ruff on changed Python files | Passed with Ruff 0.16.9 |
| Python compilation | Passed |
| `git diff --check` | Passed |
| Private input modification | None |
| Application source outside this feature | None |

The skipped tests are existing platform or generated-data skips. No new test failure remains after the
pytest basetemp was moved into the workspace. The first attempt exposed only the restricted shared
temporary directory used by the test harness.

## Replay status

The discovered private directories were checked without writing to them. `baseline` contains the
historical SQLite and JSON evidence. `baseline-champion` contains the prior 18,000-frame replay JSON.
`baseline-4-badges` was not present. No Red ROM was present in the discovered directory listings.

The existing replay CLI does not accept per-adventure strategy settings, so an identical Original versus
Strategic Trainer replay could not be run through the supported replay path in this phase. The Phase 4B
18,012-frame Original equivalence result remains the applicable baseline evidence. No duplicate-capture
improvement is claimed from replay data because no Phase 5 duplicate encounter was executed.

## Upstream review

The public [PokeSim repository](https://github.com/afk-sapien/PokeSim) was reviewed for current project
context. GitHub compare and commit-history endpoints were inaccessible from the available web access,
so no upstream diff is claimed. Local implementation decisions therefore use the checked-out v0.7.7
interfaces and the existing research audit.

## Remaining blockers

- A supported replay entry point that accepts per-adventure strategy settings is still needed for paired
  Original and Strategic Trainer gameplay comparison.
- A private Red ROM and replay checkpoint are needed to measure actual duplicate encounters, balls saved,
  progression, recoveries, and blackouts under this feature.
- The quality-upgrade threshold remains an explainable evaluator signal, not replay-calibrated evidence.
- Catching exceptions for story and required HM demands remain intentionally owned by existing policy
  paths and need end-to-end replay evidence before their strategic interaction is promoted.
