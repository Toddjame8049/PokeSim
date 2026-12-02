# Strategic Trainer Testing Plan

## Principles

Tests must prove that existing gameplay remains unchanged when no preference is configured.
Every new preference must be deterministic, persisted, visible in the catalogue or activity
payload, and exercised in both generations when the payload is shared.

Follow repository rules. Run focused lint and tests locally, use the load gate for heavy jobs,
do not repeat the full suite locally, and leave long simulations to CI or prescribed tools.

## Existing baseline coverage

| Concern | Existing tests and tools |
| --- | --- |
| Goal records and arbitration | tests/test_planning_decide.py, test_goal_catalogue.py, test_next_activity.py, test_director.py |
| Readiness | tests/test_readiness_oracle.py, test_boss_ready.py, test_boss_loss.py, test_boss_losses.py, test_adaptive.py, test_gen2_readiness.py |
| Catch and worth | tests/test_pcvalue.py, test_catch_rule.py, test_duplicates.py, test_capture_diversity.py, test_progress_events.py |
| Party and PC | tests/test_box_capacity.py, test_pokemon_locks.py, test_pc_list_breaks.py, test_collection.py, test_gen2_teams.py |
| Move and evolution | tests/test_battle_power.py, test_damage_division.py, test_autonomy.py, test_adaptive.py, test_gen2_move_score.py |
| Persistence and UI | tests/test_state_schema.py, test_schema_upgrade.py, test_runtime.py, browser saved-page and settings tests |
| Parity and behavior | tests/test_generation_parity.py, test_behavior_parity.py, test_shadow_equivalence.py |
| Replay and operations | pokesim/replay/*, tools/benchmark_decisions.py, tools/stage_ladder.py, tools/live_soak.py, tools/preflight.py |

The source baseline is v0.7.7 commit `376e2413`. The attempted Windows
execution, missing `uv` and `pytest` tools, missing `pokecore` environment and
missing private ROM inputs are recorded in [BASELINE_RESULTS.md](./BASELINE_RESULTS.md).
Do not treat an unavailable command as a pass.

The prepared baseline command is the focused list in BASELINE_RESULTS.md. It
must run before application changes and must remain focused under the repository
load-gating rules. The full suite is CI-only for this phase.

## Phase 1: no-preference regression

Freeze representative v0.7.7 decisions before adding behavior:

1. Story beats a lower-tier catch or training candidate.
2. Upkeep supplies and healing remain feasible.
3. A missing dex entry is caught.
4. A spare duplicate is not caught or is released safely.
5. A better copy displaces only an eligible copy.
6. A full box of locked Pokemon parks the producer and raises the existing help path.
7. Gym readiness and post-loss training retain current targets.
8. Existing move and evolution choices remain decision-equivalent.

Use current unit tests, test_behavior_parity.py and trace or shadow comparison.

Add an explicit mode matrix to every later scenario:

| Scenario | Original | Strategic Trainer |
| --- | --- | --- |
| No preference record | Existing decision and trace | Not applicable |
| Disabled preference | Same decision and trace as Original | Not applicable |
| Red gym shortfall | Existing behavior | Bounded preparation before the gym |
| Red ready team | Existing behavior | No preparation grind |
| Useful species available | Existing capture rule | Role or readiness demand may improve the candidate |
| Duplicate only | Existing duplicate rule | No hunt unless family, role or quality demand exists |
| Full locked box | Existing safe park behavior | Same safe park behavior and explanation |
| One-time TM conflict | Existing resource rule | Same reservation rule |
| Non-Red game | Existing behavior | Strategic mode remains unavailable or inert |

## Phase 2: preference unit tests

### Preference and persistence

- Validate fields, defaults, enum values and impossible combinations.
- Reject unknown fields and malformed stop conditions.
- Round-trip policy state through state_dict and load_state_dict.
- Load old saves with no preference as baseline behavior.
- Confirm one adventure's preference cannot leak into another.

### Goal and arbitration

- A preference creates one stable goal key.
- Reopening preserves its key and run fields.
- The preference changes only intended tier, value, cost or feasibility.
- Pinned, forced, parked, passive and enabler behavior remains intact.
- Tie ordering remains deterministic.
- Catalogue output explains params, cost, worth and blocking reason.

### Catch and PC

- Missing species, shiny, better DV copy, family demand and plan role retain current results.
- A quality preference changes capture only when the new copy improves the rule.
- Full-box reserve and full-locked behavior remain safe.
- A requested release cannot override locked, party, trained, role or rare protection.
- Both generations have equivalent worth semantics for equivalent inputs.

### Team, readiness, moves and evolution

- A gym plan accepts a valid lineup and rejects an insufficient matchup.
- HP and PP readiness still gates the encounter.
- A replacement satisfies role, availability and storage constraints.
- Required moves use existing move score and replacement semantics.
- One-time TM reservation prevents two goals spending the same TM.
- Stone evolution waits when a future level move remains valuable.

Deterministic strategic cases should include:

1. A Red save before a gym with an underpowered party creates a preparation
   offer whose blocker and readiness shortfall are stable across runs.
2. The same save after reaching the readiness target selects the story goal and
   does not continue training.
3. A party with one strong carry and several weak members creates a bounded
   second-fighter requirement without releasing the carry.
4. A useful obtainable species beats an equivalent duplicate only when the
   existing PC worth inputs show a role, family, quality or reserve need.
5. A full box with locked members parks the hunt and never releases a protected
   member.
6. Two candidate moves compete for one one-time TM and only the reserved plan
   can spend it.
7. A future level move causes the existing evolution wait rule to remain in
   force.
8. The same input under Original mode matches the v0.7.7 decision trace.

## Phase 3: API and browser tests

Use the existing FastAPI test client and browser suite.

- GET returns defaults and current preference state.
- PATCH validates and persists changes atomically.
- Catalogue and live status show active goal, tier, blockers, cost and stop state.
- Reloading preserves preference and active goal.
- The page remains usable with no preference and with a full-box warning.
- Browser tests verify controls, accessible labels and error feedback.

## Phase 4: parity and replay matrix

Run the same scripted intent for Red, Blue, Yellow, Gold, Silver and Crystal where supported.
Compare goal key and tier, candidate reason and cost, catch or flee action, PC result, party
replacement, readiness verdict, training target, move decision, evolution decision, persisted
state and live payload shape.

Use tests/test_generation_parity.py, tests/test_behavior_parity.py, tests/test_shadow_equivalence.py,
pokesim/replay/diverge.py and pokesim/replay/progress.py.

For this phase, execute strategic scenarios only for Red. Run the no-preference
parity matrix for all six supported games. If a future preference field enters
shared live state, add it for all generations or document an explicit
ALLOWED entry with a one-line reason as required by AGENTS.md.

## Phase 5: gated behavior validation

After focused tests pass, run prescribed behavior validation on the pushed head. Use the existing
ladder and preflight tools. Compare decision shares, wasted frames, stand-downs, reloads, full-box
alerts and losses. Reject a preference that improves one rung by creating a stall or materially
increasing wasted frames elsewhere.

Do not deploy or modify the Ubuntu Docker instance for this phase.

Before a behavior PR, the focused tests and Red deterministic scenarios must
pass. The pushed-head ladder gate and preflight remain required by the
repository rules for the later behavior change. This phase creates no commit,
push or deployment.
