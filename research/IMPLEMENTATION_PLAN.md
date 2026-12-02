# Smallest Practical Implementation Plan

## Phase 3 foundation status

Completed in the v0.7.7 foundation slice. The existing adventure settings now carry a versioned
`strategy` object with `original` as the backward-compatible default and `strategic_trainer` as a
Red-only opt-in. The existing `policy` field remains unchanged because it selects the current
policy engine, not the new preference mode. The API exposes read and change operations for the
mode, and the policy and Goal System V2 remain the only execution framework.

No new team, battle, capture, training, moveset, evolution, or arbitration decisions are enabled
by this slice. Future work must reuse the existing readiness, candidate, PC worth, move scoring,
and goal arbitration seams described below.

## Decision

Extend the existing Goal System V2 and policy candidate pipeline. Do not create a new planner,
emulator, AI framework or parallel team optimizer.

## Phase 1 specification boundary

The v0.7.7 baseline is the source and behavior reference. The default mode is
Original and must preserve current decisions when no preference record exists.
Strategic Trainer is an opt-in per-adventure mode and is initially Red-only.
It adds normal Goal System V2 offers and candidate inputs to the existing
strategic policy. It does not add a policy factory entry, a second arbiter or a
new planner.

The required behavior is defined in [STRATEGIC_REQUIREMENTS.md](./STRATEGIC_REQUIREMENTS.md).
Human guide recommendations use the bounded format in
[KNOWLEDGE_SCHEMA.md](./KNOWLEDGE_SCHEMA.md). The execution baseline and
environment limitations are recorded in [BASELINE_RESULTS.md](./BASELINE_RESULTS.md).

The first strategic goal must identify the next objective, evaluate party and
storage, express a readiness shortfall or missing role, and stop when the
existing readiness target is met. Blocking preparation is an existing enabler
of story progress. Non-blocking preparation is an UPGRADE offer with a finite
monitor budget. This preserves the current tier order while preventing story
goals from starving on optional hunting or grinding.

## Stage 0: specification boundary

Define a versioned per-adventure StrategyPreferences record with only the first useful fields:

- target gym or next boss
- preferred team roles or explicit Pokemon identities
- minimum readiness score
- optional required move roles
- optional catch target with species, quality rule and stop condition
- duplicate retention mode expressed as demand or protected roles

Keep the schema small. Avoid exposing solver weights or raw priority numbers in the first UI.

## Stage 1: persistence and catalogue

Likely files:

- pokesim/runtime/settings.py only if the preference is global. Prefer per-adventure storage.
- pokesim/store.py and pokesim/state/schema.py for versioned persistence.
- pokesim/policies/strategic.py and pokesim/gen2/policy/* for policy state integration.
- pokesim/planning/catalogue.py for kinds, params, feasibility and explanation.
- pokesim/app/manager.py and pokesim/web/app.py for API exposure.

Add old-save defaults and tests before changing decisions. Keep the preference absent by default,
so v0.7.7 behavior is unchanged.

The initial preference record should be versioned and scoped to an adventure.
It should include only enabled mode, target objective, role and readiness
constraints, optional move roles, catch quality and stop rules, and protected
resources. Do not expose raw arbiter weights. Keep preference details out of
shared live payloads until the generation parity contract is designed.

## Stage 2: gym preparation goal

Start with gym readiness.

1. Reuse pokesim/policies/progression.py:gym_goal.
2. Reuse pokesim/planning/readiness.py:judge, target, score and short.
3. Extend team construction in pokesim/policies/team.py and the Gen II adapter only with
   preference inputs needed to express roles or required moves.
4. Use pokesim/battle_power.py and pokesim/policies/battle.py for move checks.
5. Let the existing arbiter rank preparation against collection and upkeep.
6. Let StorageController execute party replacement and let PC worth protect storage.

The goal should explain “waiting for matchup score” or “needs Surf user” through existing failure
and catalogue fields.

The Red-only first slice must also enforce the anti-grind gates in
STRATEGIC_REQUIREMENTS.md. It must not create a preparation goal when readiness
is sufficient, no actionable shortfall exists, the expected cost exceeds the
monitor budget, or the candidate has no progress signal.

## Stage 3: quality catch goal

Add a constrained hunt preference without building the full roadmap share-code system.

- Use pokesim/pcvalue.py:Inputs.focus and family_need.
- Use pokesim/policies/collection.py:repeat_target, offers, pick and goal.
- Use pokesim/planning/cost.py:catch_frames and cartridge-derived tables.
- Use pokesim/policies/battle.py:useful_capture and choose_battle.
- Use pokesim/planning/monitor.py for stop, budget and stand-down.

Implement species plus one quality rule and one stop rule first. Defer share codes, arbitrary
location methods and the full goal tree until replay evidence supports them.

## Stage 4: move, TM and evolution constraints

Add plan constraints after gym preparation is stable.

- Build desired move roles from strategy_data.py and existing metadata.
- Score gains with battle_power.moveset_score.
- Choose slots with best_replacement and policies/battle.py:replacement_slot.
- Use tm_shop.py, investment.py and ledger reservations for one-time resources.
- Use move_development.evolution_wait for known stone-evolution hazards.
- Reuse progression.teaching_goal instead of adding a menu controller.

## Stage 5: dashboard and explanations

Add a small settings and plan surface after API behavior is stable. Use existing catalogue and
live status payloads. Display current goal, tier, blockers, expected cost, readiness reason, PC
worth reason and next planned move. Do not reproduce business logic in JavaScript.

## Stage 6: validation and release gate

Run the focused plan in research/TESTING_PLAN.md. Then run replay, ladder, soak and preflight
gates required for a behavior PR. Update generated data only when a verified source change requires it.

The prepared-environment v0.7.7 commands and unavailable Windows checks are
recorded in BASELINE_RESULTS.md. No implementation work should begin until the
focused baseline is executed on a checkout with the locked uv environment and
the required private replay inputs.

## Files to avoid in the first slice

- emulator and ROM execution code in packages/pokecore, unless a missing observation blocks a calculation
- generated data files unless regeneration is required from the pinned source
- Docker and deployment files
- unrelated story, trading, notification and layout modules

## Success criteria

1. No preference reproduces the v0.7.7 decision baseline.
2. A gym preference creates a normal typed goal and competes through the existing arbiter.
3. Party, PC, move and readiness choices remain explainable and persistence-safe.
4. Both generations pass parity coverage for shared payload fields.
5. Focused tests and replay evidence show no new stall, unsafe release or full-box regression.

## Deferred roadmap items

Defer the complete V2 goal tree, share codes, per-tier budgets, report button and final
progress-model switch until existing roadmap work is completed or re-scoped. They are useful later,
but not prerequisites for a small strategic trainer extension.
