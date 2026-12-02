# Strategic Gaps

## Status summary

The project already solves many mechanical decisions. The main gap is not how to play a battle,
but how an owner expresses a durable strategic objective and how that objective competes with story,
upkeep, progress, race, upgrade and filler work.

| Area | Existing | Missing or incomplete | Smallest extension |
| --- | --- | --- | --- |
| Policy registration | Named policy factory and protocol | No preference-aware registration needed | Keep make_policy unchanged |
| Goal V2 | Typed goals, catalogue, monitor, conditions and arbiter | Goal tree, share codes, stop fields and progress switch are roadmap items | Add fields to existing goals |
| Priority | Tier plus value per expected frame | Preferences are mostly pin or producer-local | Add preference to candidate inputs |
| Catch | Useful capture and cartridge cost | No general owner catch objective UI | Add typed hunt preference |
| PC worth | Central oracle and family and role locks | No general preference surface | Extend Inputs and reasons |
| Party | Role-aware withdraw and replace | No preferred six or gym lineup | Add readiness team request |
| Training | Boss readiness and cost logic | No owner curriculum | Add training target constraints |
| Gym prep | Matchup, HP, PP and loss bars | No coverage and moveset plan | Add optional plan constraints |
| Moves and TMs | Move scoring, HM upgrade and teach goals | No durable gym-specific allocation | Add desired move roles |
| Evolution | Evolution goals and stone move wait | No broad timing preference | Add evolution timing parameter |
| Dashboard | Live, catalogue, statistics, pins and settings | No preference editor or reason view | Add a small strategy panel |
| Persistence | Policy state, SQLite store and migrations | No trainer-preference record | Add one versioned per-adventure record |
| Evaluation | Unit, parity, replay, ladder and soak tools | No preference acceptance suite | Add deterministic scenario matrix |

## Catching and quality targets

Verified existing: pokesim/pcvalue.py provides Inputs, family_need, worth, verdict and release
logic. pokesim/planning/cost.py:catch_frames, pokesim/policies/collection.py:repeat_target and
pokesim/policies/battle.py:useful_capture already support missing entries, shiny catches,
better-copy logic, family demand and cost-aware quality work.

Gap: the roadmap hunt template in docs/design/goal-system.md describes species, shiny, DV minimums,
location, method and stop conditions. The owner-facing form, hash and share-code pieces are not
fully shipped.

Recommendation: implement a small typed hunt preference first. Reuse Inputs.focus for family
retention, repeat_target for improvement, catch_frames for cost and Monitor for stop and budget.
Do not add a hunt planner separate from Collection.

## Team building and gym preparation

Verified existing: planning/readiness.py provides a shared readiness definition. Gen I team.py
and Gen II readiness adapters compute matchup and stamina. battle_power.py evaluates movesets.
progression.gym_goal produces gym work.

Gap: readiness answers whether a team is ready, not which acceptable team should be built. There
is no persistent role, coverage and substitution contract.

Recommendation: add a bounded preparation parameter to an existing gym or training goal. It should
contain preferred roles, minimum matchup score, optional type coverage and move requirements.
Evaluate it in existing readiness and candidate code. Keep party execution in StorageController.

## Moves, TMs and evolution

Verified existing: move ranking, damage, HM upgrade and stone-evolution wait are implemented.

Gap: choices are local and reactive. They are not linked to a plan such as preserving Surf or
teaching Ice Beam before Lance.

Recommendation: represent desired moves as plan constraints. Let move_development, battle_power
and tm_shop produce candidate gains. Treat one-time TMs as resources through the existing ledger
and investment code. Add evolution timing only when a future move would be lost.

## Risks and dependencies

- Gen I and Gen II parity is required whenever new state is exposed.
- PC decisions are cross-cutting. Bypassing pcvalue can reintroduce full-box deadlocks.
- New goal keys affect saved state, monitor rows, pinning and replay identity.
- New persistent fields need schema migration and old-save defaults.
- Cost depends on ROM and randomizer data.
- Long hunts need typed encounter and progress signals to avoid false stall alerts.
- One-time TMs, HM slots and party slots must be reserved through the existing ledger.

## Verified versus assumption boundary

Verified behavior is described by local code and tests. The proposed preparation object, dashboard
location and whether preferences belong in policy state or a dedicated table are design assumptions.
