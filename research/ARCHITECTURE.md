# PokeSim Strategic Trainer: Architecture Audit

## Scope and evidence

This is a Phase 0 audit of the PokeSim v0.7.7 checkout at commit `376e2413`.
The audit is documentation-only. No application source, Docker container, Ubuntu host,
dependency environment, or Git history was changed.

Evidence labels used below:

- **Verified** means observed in this checkout, its tests, or the referenced public repository.
- **Roadmap** means described by local design or history documents but not fully implemented.
- **Assumption** means a design interpretation that needs confirmation during implementation.

## System shape

PokeSim is a Python 3.11+ full-stack application. Its runtime combines a web/API layer,
an application manager and worker layer, a strategic policy, a cartridge emulator and
SQLite-backed persistent state. The `packages/pokecore` uv workspace member is the shared
cartridge and emulator-facing library. Gen I and Gen II have separate policy adapters but
share planning primitives.

Primary runtime boundaries:

| Boundary | Verified source | Responsibility |
| --- | --- | --- |
| Web/API | `pokesim/web/app.py`, `pokesim/app/manager.py` | FastAPI pages, status, controls, catalogue, adventure settings, persistence endpoints |
| Runtime | `pokesim/runtime/policy.py`, `pokesim/runtime/worker.py`, `pokesim/runtime/game_loop.py` | Policy protocol, worker lifecycle, emulator loop and state restoration |
| Gen I policy | `pokesim/policies/strategic.py` and `pokesim/policies/*` | Story, collection, battle, storage, training, progression, move and navigation decisions |
| Gen II policy | `pokesim/gen2/policy/__init__.py` and `pokesim/gen2/*` | Gen II policy composition and game-specific adapters |
| Shared planning | `pokesim/planning/*` | Candidates, tiers, goal records, conditions, costs, monitoring, readiness and arbitration |
| Cartridge core | `packages/pokecore/src/pokecore/*` | ROM layouts, memory state, shortcuts, emulator and game data access |
| Persistence | `pokesim/store.py`, `pokesim/state/*`, `pokesim/runtime/settings.py` | SQLite event/state storage, save schema, settings and migrations |
| UI | `pokesim/web/static/*` | Live view, PC, Pokédex, activity, statistics and settings panels |

The application is already modular at the policy and planning seam. The smallest practical
future change is to extend candidate construction and existing goal records, not to add a
parallel planner.

## Planning and policy registration

**Verified.** `pokesim/policies/__init__.py:make_policy` registers the named policies
`strategic`, `smart_random` and `guided_random`. `pokesim/runtime/policy.py` defines the
policy protocol, including `state_dict`, `load_state_dict`, `goal_record` and `goals`.
`pokesim/policies/strategic.py` owns the Gen I strategic composition. Its `goal_candidate`,
`goals`, `goal_record`, `state_dict` and `load_state_dict` methods are the main integration
points. Gen II composes its policy in `pokesim/gen2/policy/__init__.py` and exposes matching
state and goal surfaces.

The policy is not a single monolithic priority list. Goal producers emit offers and candidates
through `pokesim/policies/pipeline.py`, `pokesim/gen2/pipeline.py`, and the collection, story,
errand, training, storage, battle and progression modules. `pokesim/planning/decide.py` handles
forced goals, held goals, enablers and parked offers. `pokesim/planning/arbiter.py` ranks active
candidates.

**Works.** Registration, state save/load, candidate generation, pinning, enabler selection,
passive waits and deterministic arbitration are covered by `tests/test_planning_decide.py`,
`tests/test_goal_catalogue.py`, `tests/test_next_activity.py`, `tests/test_director.py`,
`tests/test_shadow_equivalence.py` and the Gen II policy tests.

**Risk.** Gen I and Gen II still contain adapter-specific goal producers. A new preference
must be expressed at the shared candidate or goal contract and then wired in both adapters when
the payload is part of live state, statistics or activity. The generation parity test makes this
an explicit compatibility risk.

## Goal System V2 status

**Verified.** Typed goal storage exists in `pokesim/planning/goals.py`. `GoalSpec` separates
immutable parameters from mutable run fields, and `GoalRun` prevents parameter mutation after a
goal starts. `pokesim/planning/catalogue.py` exposes goal kinds, params, feasibility, failure,
cost and worth. `pokesim/planning/monitor.py` tracks expected frames, budgets, stand-down and
backoff. `pokesim/planning/conditions.py` models requirements and enablers. `pokesim/planning/cost.py`
prices searches from cartridge-derived encounter tables. `pokesim/planning/shadow.py` supports
decision comparison without changing the selected policy.

**Roadmap.** `docs/design/goal-system.md` states that the goal tree, typed hunt template,
`what` hash, stop conditions, share codes, per-tier budgets and report button remain unfinished
or only partially integrated. It also says the progress model is still shadowed and the model
switch has not met its replay bar.

**Conclusion.** Goal System V2 can carry strategic trainer preferences. The missing capability
is an owner-facing preference schema and goal producer integration, not a second planning
framework.

## Objective arbitration and tiers

**Verified.** `pokesim/planning/arbiter.py:Tier` defines STORY, UPKEEP, PROGRESS, RACE, UPGRADE
and FILLER. `Candidate.score` is `value / (expected_frames + interrupt_frames)`. `rank` filters
passive candidates, orders by pin lane, tier, score and stable key. `choose` is intentionally
game-agnostic. The candidate adapter supplies value and expected cost.

`pokesim/planning/decide.py:decide` adds the policy-specific layer for forced actions, held
goals, parked goals and enabler chains. `pokesim/policies/collection.py:offers`, `pick` and
`goal` are the most important Gen I collection hooks. Gen II equivalents live in
`pokesim/gen2/collection.py` and `pokesim/gen2/policy/*`.

**Works.** Tier precedence and value-per-frame arbitration have focused tests in
`tests/test_planning_decide.py`, `tests/test_level100_priority.py`, `tests/test_shadow_equivalence.py`,
`tests/test_goal_catalogue.py` and `tests/test_next_activity.py`.

**Gap.** Owner preferences currently have to enter as a pin, existing project state, or a
producer-specific setting. A persistent preference such as “prepare for Misty before collecting
quality copies” needs a typed goal or a candidate modifier. It should not bypass `arbiter.rank`.

## Catching, PC worth and duplicates

**Verified.** `pokesim/pcvalue.py` is the central worth oracle. `Inputs` carries demand, focus,
wishes, favor, party/team protections and evolution information. `family_need` calculates copies
needed for missing evolution stages. `_rate` scores copies, protects plan roles, trained and rare
copies, and applies family, supply and hunt focus. `worth` decides whether an incoming copy is
kept. `releases`, `may_go_for`, `reserve_allows`, `boxes_full` and `VisitTeam` complete the
storage decision.

Battle capture routes use this decision through `pokesim/policies/battle.py:useful_capture`,
`choose_battle`, and the collection policy. Storage execution is in
`pokesim/policies/storage.py:StorageController` and `pokesim/policies/team.py`.

**Works.** Missing dex entries, shinies, better copies, family demand, plan roles, linked
adventure supply, party locks, storage reserves and full-locked boxes are represented. The
tests `test_pcvalue.py`, `test_catch_rule.py`, `test_duplicates.py`, `test_capture_diversity.py`,
`test_box_capacity.py`, `test_pokemon_locks.py`, `test_preparation_storage_cleanup.py`,
`test_pc_list_breaks.py`, `test_behavior_parity.py` and `test_progress_events.py` cover these paths.

**Risk.** The oracle is conservative and intentionally protects investment. A strategic trainer
preference must be added as an explicit `Inputs` field or demand/role, with a reason visible in
the returned `Worth` and tests for full-box behavior. Directly changing release order would split
the single source of truth.

## Party selection and replacement

**Verified.** `pokesim/policies/team.py` contains party protection, role and reserve calculations.
`pokesim/policies/storage.py:StorageController.target`, `box_target` and `step` execute deposits,
withdrawals, box switches and releases. Field-move partners are selected from `FIELD_MOVE_GOALS`.
League rotation is delegated to `pokesim/policies/league_rotation.py`. Gen II equivalents are in
`pokesim/gen2/policy/storage.py`, `teams.py` and `collection.py`.

**Works.** The system can replace a party member for collection, training, League rotation,
field moves and storage pressure. Yellow's starter Pikachu protection is explicit in
`team.py:stays_in_party`. Tests include `test_box_capacity.py`, `test_collection.py`,
`test_gen2_teams.py`, `test_gen2_storage_ledger.py`, `test_gen2_trade_storage.py`,
`test_league_rotation.py`, `test_party_action_labels.py` and `test_pc_detail_api.py`.

**Gap.** Selection is role and task aware, but there is no general owner-defined team objective
such as preferred core, type coverage or gym-specific lineup. That belongs in a readiness/team
preference input, not in menu execution.

## Training and gym readiness

**Verified.** `pokesim/planning/readiness.py` is the shared readiness oracle. `Boss`, `Team`,
`Train`, `judge`, `loss_bar`, `target`, `short` and `score` define level, matchup, HP, PP and
post-loss targets. Gen I team construction is in `pokesim/policies/team.py`. Gen I progression
goals are in `pokesim/policies/progression.py:gym_goal`, `boss_training` and `readiness`.
Gen II readiness is adapted in `pokesim/gen2/readiness.py` and used by
`pokesim/gen2/collection.py` and policy modules.

**Works.** Gym and League readiness accounts for matchup score, best level, HP, strong-move PP,
partner and loss recovery. Readiness gains can be recognized as progress through
`pokesim/planning/progress.py` and progress event code. Tests include `test_readiness_oracle.py`,
`test_boss_ready.py`, `test_boss_loss.py`, `test_boss_losses.py`, `test_adaptive.py`,
`test_cinnabar_gym_gates.py`, `test_gen2_readiness.py` and `test_gen2_train_with_party.py`.

**Gap.** The current model is opponent/readiness driven, not a complete strategic team builder.
It does not expose a user-level gym plan containing required roles, coverage, move targets and
acceptable substitutions. That is the highest-value extension for this project.

## Moves, TMs and evolution

**Verified.** Battle evaluation is in `pokesim/policies/battle.py:move_score`, `ranked_moves`,
`replacement_slot` and `choose_battle`. `pokesim/battle_power.py` supplies battler and moveset
scoring. `pokesim/policies/move_development.py:evolution_wait` prevents stone evolution from
discarding a valuable future level move. `hm_upgrade` finds useful reusable HM upgrades. TM shop
selection is in `pokesim/tm_shop.py`, with long-term investment in `pokesim/investment.py`.
`pokesim/policies/progression.py:teaching_goal` creates field-move goals.

**Works.** Move effectiveness, damage, ranked moves, HM teaching and stone-evolution wait logic
are implemented and covered by `tests/test_battle_power.py`, `test_damage_division.py`,
`test_autonomy.py`, `test_adaptive.py`, `test_disabled_moves.py`, `test_menu_controllers.py`,
`test_gen2_move_score.py` and TM related tests.

**Gap.** There is no general user-facing, gym-specific TM allocation plan. The current code
optimizes immediate battle and field requirements. A preference layer should produce a desired
moveset or move role, then reuse `moveset_score`, `replacement_slot` and existing teach goals.

Evolution is similarly conservative. `move_development.evolution_wait` handles the known stone
evolution timing hazard. It does not represent a broad owner policy for evolution timing, family
roles or gym preparation. `pokesim/policies/progression.py:evolve_level` and collection evolution
goals are the modification seam.

## Generated game knowledge

**Verified.** `pokesim/data_tools/strategy.py` generates version-specific strategy data from
the pinned pret source. `pokesim/strategy_data.py` loads `strategy.json` data into `SPECIES`,
`MOVES`, `ITEMS`, `MAPS`, `WORLD` and event helpers. `pokesim/game_data.py` records the source
revision and loads generated data. `tools/gen1_gates.py`, `tools/gen1_map_facts.py` and related
tests detect drift from pokered and pokeyellow sources.

**Risk.** The generated data is game- and randomizer-sensitive. New strategic calculations should
read cartridge-derived tables through `planning/cost.py` and existing strategy data rather than
introducing committed hand-authored encounter tables. This is also the compatibility boundary
for randomizer runs.

## Dashboard settings and persistence

**Verified.** `pokesim/runtime/settings.py:SimulationSettings` validates environment and adventure
configuration. Play settings are currently `nicknames` and `battle_animations`. Adventure play
settings are patched through `pokesim/app/manager.py` at `/api/v1/adventures/{aid}/play`.
Policy state is serialized through `state_dict` and `load_state_dict`. SQLite persistence is
provided by `pokesim/store.py` and state/schema modules. The web layer exposes live state and goal
catalogue through `pokesim/web/app.py`, while `pokesim/web/static/*` renders the dashboard.

**Works.** Settings validation, retired settings, save/load compatibility, API validation,
activity, statistics, catalogue and pins have focused tests including `test_runtime.py`,
`test_state_schema.py`, `test_schema_upgrade.py`, `test_navigation_saved_format.py`,
`test_goal_catalogue.py`, `test_next_activity.py`, browser saved-page tests and settings tests.

**Gap.** Strategic trainer preferences are not a first-class persistent settings object. Adding
them to `SimulationSettings` would make them global runtime configuration. The safer fit is a
versioned per-adventure strategy preference record, included in policy state or a dedicated store
row, exposed by the existing adventure API and dashboard. This is an assumption to validate with
the desired multi-adventure behavior.

## Benchmarks, replays and operational surfaces

**Verified.** `pokesim/replay/*` contains capture, audit, progress replay, divergence, stall search,
rung replay and soak helpers. `tools/benchmark_decisions.py`, `tools/stage_ladder.py`,
`tools/live_soak.py`, `tools/preflight.py` and `tools/record_durations.py` support deterministic
comparison and operational validation. `packages/pokecore` has its own suite and benchmark data.
The local testing rules require focused tests for changed files and use load-gated heavy jobs.

**Works.** Trace replay, redecision comparison, progress audit, staged ladder comparison, live
smoke and generation parity are already part of the repository. PokeBench is complementary. It
owns task definitions, observation boundaries, budgets, scoring and replay checks, and can reuse
PokeSim Core. It should not replace PokeSim policy tests.

## Docker and deployment

**Verified.** `Dockerfile`, `compose.yaml`, `compose.quickstart.yaml`, `compose.build.yaml`,
`compose.legacy.yaml`, `deploy/compose.*`, store-specific compose files and `tools/check_container.py`
define container and deployment surfaces. `docs/self-hosting.md`, `docs/operations.md` and
`docs/publishing.md` document image use, persistent data volumes, ROM/data preparation and host
operations. The image expects the user to supply ROMs and generated data. No deployment was run
for this audit.

**Risks.** New strategy state must be schema-compatible, persisted in the data volume, safe across
reloads and included in container checks. Do not put private ROMs, saves or generated data into
the repository or image.

## Overall architecture decision

The smallest practical implementation is:

1. Add a versioned strategic preference record per adventure.
2. Add one typed preference-aware goal producer for gym/team preparation and optional quality hunts.
3. Feed preferences into existing readiness, PC worth, move scoring and candidate arbitration APIs.
4. Keep `planning/arbiter.py`, `decide.py`, `monitor.py`, `pcvalue.py` and existing policy state as
   the execution framework.
5. Add parity, persistence, catalogue, full-box, readiness, moveset and replay tests before any
   UI expansion.

This preserves existing functionality and avoids a second planner.
