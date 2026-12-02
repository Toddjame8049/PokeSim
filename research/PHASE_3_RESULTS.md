# Phase 3 Results

## Scope

This phase adds the Strategic Trainer foundation to PokeSim v0.7.7 at commit `376e2413`. It does
not add new gameplay decisions. Original remains the default and existing policy behavior is
unchanged. Strategic Trainer is an explicit Red-only opt-in extension point for later preference
integration.

## Design decisions

- The existing `policy: strategic` setting is preserved. It is the current policy engine and is
  present in the Original baseline, so reusing it as a user-facing mode would change old saves.
- Per-adventure settings now carry `strategy: {"version": 1, "mode": "original"}`. Missing
  strategy settings normalize to that value for old saves.
- Valid modes are `original` and `strategic_trainer`. Version 1 is the only accepted schema.
- Strategic Trainer can be selected only for Pokemon Red. Other games continue to support Original
  mode and shared settings.
- Mode changes are persisted in the existing adventure registry and are rejected while an
  adventure is running. This keeps the mode change deterministic at the next start.
- The read and change interface is `/api/v1/adventures/{aid}/strategy`. Adventure listings also
  expose a read-only mode explanation. No dashboard redesign was added.
- `SimulationSettings` carries and validates the strategy object. The existing policy and Goal
  System V2 remain the execution path, and no strategy preference is consulted by decisions yet.

## Changed files

Application changes:

- `pokesim/strategy/mode.py` adds versioned validation and explanation only.
- `pokesim/strategy/__init__.py` exports the mode boundary.
- `pokesim/app/manager.py` persists, validates, lists, reads, and changes the mode.
- `pokesim/app/policy.py` registers authorization actions for the two new routes.
- `pokesim/runtime/settings.py` accepts the strategy object and validates it against the cartridge.
- `tests/test_strategy_mode.py` covers validation, defaults, copy safety, Red-only support, and
  other-game Original behavior.

Existing Phase 2C reporting changes were preserved:

- `pokesim/replay/state_report.py`
- `pokesim/replay/validate_progress.py`
- `tests/test_replay_state_report.py`

## Test results

The focused mode and reporting run passed 14 tests, including registry persistence and
adventure-isolation checks.

The compatibility run passed 81 tests in the account, adventure record, and replay reporting
areas. It emitted one existing Starlette deprecation warning. The first attempt without an
explicit workspace basetemp was blocked by the repository's Windows temporary-directory
permission issue, then the same tests passed with `--basetemp .pytest-phase3`.

The runtime compatibility run passed 33 tests covering runtime settings, profile simulation,
worker restart behavior, replay reporting, and strategy mode tests. It emitted the same existing
Starlette deprecation warning.

## Replay result

A supported bounded replay was rerun with the private Red `league-entry.state` checkpoint, the
same ROM, and an 18,000-frame budget. Output was written outside Git. It consumed 18,027 frames,
started with 72 registered species, ended with 72, recorded zero policy recoveries, and ended in
Bruno's Room. This is an individual bounded transition result, not a complete League run.

The replay CLI does not currently accept per-adventure strategy settings, and this phase has no
decision changes to compare. Therefore no unsupported claim is made that Strategic Trainer has
different gameplay results. A true Original versus Strategic Trainer comparison begins when a
preference is connected to an existing decision seam.

## Research corrections carried forward

- Sandshrew is not offered as a normal Red acquisition. The guide evaluation is retained as a
  guide signal, but the Red knowledge entry is marked unavailable rather than a Red opportunity.
- Existing readiness thresholds remain authoritative. The schema's numeric examples are drafts,
  not new thresholds.
- Stop conditions are explicit and budgets must be finite and meaningful.
- Confidence values are informational. Mechanical validation and replay validation remain separate.
- Autonomous planning requirements remain in the research specification for the next behavior slice.

## Remaining blockers

- The mode is declarative only. It does not yet change capture, party, training, gym, moveset,
  evolution, resource, or objective arbitration decisions.
- The replay CLI needs a supported way to load per-adventure strategy settings before bounded mode
  comparisons can be run through the normal replay path.
- Existing research recommendations remain unvalidated unless their documents explicitly say
  mechanical validation was performed. No new recommendation was promoted to replay-validated in
  this phase.
- Upstream comparison could not be fetched from the configured GitHub remote because outbound
  GitHub access was unavailable in the execution environment. No upstream implementation was
  assumed or merged.
