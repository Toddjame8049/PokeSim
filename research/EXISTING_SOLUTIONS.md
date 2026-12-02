# Existing Solutions and Reuse Audit

## Local PokeSim solutions

| Existing solution | Reusable capability | Boundary to preserve |
| --- | --- | --- |
| pokesim/planning/arbiter.py | Tiered deterministic priority and value-per-frame ranking | Do not add a second priority engine |
| pokesim/planning/decide.py | Forced, held, parked and enabler-aware decisions | Preferences must become offers or candidate inputs |
| pokesim/planning/goals.py | Typed goal parameters and immutable running-goal identity | New preference fields need save compatibility |
| pokesim/planning/catalogue.py | Goal kinds, params, feasibility, cost and worth | UI should consume catalogue data |
| pokesim/planning/monitor.py | Expected-frame budgets, stand-down and backoff | Long hunts need explicit progress signals |
| pokesim/planning/readiness.py | Shared boss/team readiness and matchup | Gen-specific adapters remain necessary |
| pokesim/planning/cost.py | Cartridge and randomizer-aware encounter cost | Never replace with static encounter assumptions |
| pokesim/pcvalue.py | Worth, family demand, focus, locks and duplicate release | All catch and release paths must use this oracle |
| pokesim/battle_power.py and pokesim/policies/battle.py | Damage, effectiveness and move scoring | New move goals should reuse existing scoring |
| pokesim/replay/* and tools/* | Replays, ladder, soak and benchmark comparison | Heavy jobs follow local load-gate rules |

## PokeBench

Verified public reference: https://github.com/afk-sapien/pokebench. Its README describes
reproducible Pokemon gameplay benchmarks. It separates task catalogues, information boundaries,
budgets, scoring and replay checks from PokeSim Core.

Reuse deterministic task fixtures, information-boundary thinking, per-task budgets, replay
manifests and independent scoring. These are useful for validating trainer preferences without
turning the runtime into an LLM benchmark.

Do not reuse it as runtime architecture. PokeBench does not supply PokeSim's persistent policy,
goal arbitration, PC worth or dashboard settings. Use it as an external evaluation harness only.

License: the public repository identifies itself as MIT. Preserve attribution and inspect current
notices before copying code.

## Dexelect

Verified public reference: https://github.com/Dechrissen/dexelect. Its README describes a
progression-aware team generator with progression, random and National Dex modes. It models
acquisition spheres, party size, HM coverage, balance statistics, version restrictions, inclusions
and exclusions.

Reuse progression spheres, acquisition availability, explicit inclusion and exclusion controls,
HM coverage presentation and team-generation UX ideas. Its strongest fit is an offline advisory
tool that proposes candidates before a PokeSim adventure starts.

Do not copy it directly into the runtime. Dexelect is a separate prescription model. PokeSim
already has live cartridge state, cost, readiness, storage and battle execution.

License: the README identifies the project as MIT. Verify the exact license file and preserve
attribution if code or data is copied.

## Pokemon Team Optimizer

Verified public reference: https://github.com/NicolasChagnet/pokemon-team-optimizer. Its README
describes a Streamlit and solver-oriented optimizer for team size, starter, fossil and legendary
restrictions, inclusions and exclusions, version groups, base-stat total and type resistance
coverage.

Reuse formal constraint vocabulary and explainable type-coverage reports for advisory candidate
generation.

Limitations: the inspected README says availability was a future direction and offensive move
coverage was not yet optimized. It does not model current party slots, PC worth, learned moves,
HP/PP, route cost, cartridge timing or save persistence.

License: confirm the repository's current license before copying solver code or dataset
derivatives. Treat the README as capability evidence, not license evidence.

## pokered

Verified public reference: https://github.com/pret/pokered. It is a Red and Blue disassembly in
RGBDS assembly. PokeSim already pins a pokered revision and generates strategy, map and gate data
from it.

Reuse authoritative symbols, map scripts, trainer data, move data, encounter data, gate facts
and behavior references. Use generated or locally prepared data under the existing pin.

Do not copy casually. Assembly source, ROM content and generated game data have separate legal and
redistribution concerns. Follow local docs/licensing.md, THIRD_PARTY_NOTICES.md and pinned
source-revision rules.

License: a missing raw LICENSE URL is not evidence of a permissive license. Treat pokered content
as source material requiring attribution and legal review.

## GameFAQs guide

Verified local reference: research/GameFAQs_ Pokemon Red Version (GB) Guide and Walkthrough by.mht.
The guide is a Red Version walkthrough and strategy reference. It is useful for validating route,
gym, item, encounter and progression assumptions, but it is not executable game truth.

Reuse human strategy claims as test cases or review notes. Cross-check every claim against
generated data and cartridge behavior. Do not copy guide prose into application code.

## Forks, issues and proposed improvements

Verified local evidence: docs/history/planner-systems.md and docs/design/goal-system.md preserve
the project's prior planner proposals, shipped steps, rejected experiments, measured regressions
and open questions. Relevant proposals include the typed goal tree, worth oracle unification,
progress events, supervision ladder, encounter counters, per-tier budgets, hunt templates and
a report surface.

Verified public evidence: the PokeBench repository currently exposes issues, pull requests and
release history around benchmark tasks, replay verification and suite evolution. The PokeSim
checkout also contains issue-driven history in release and planner documents. These sources are
more reliable for architecture decisions than assuming every fork is compatible.

No external fork should be merged as a strategic runtime wholesale. Review each issue or fork for
the specific behavior it changes, its test evidence, its data source and its license. Reuse ideas
through the local seams identified above. Treat remote issue state as time sensitive and re-check
it immediately before implementation.

## Recommended composition

Use PokeSim as the authority for live state and execution. Use pokered-derived generated data for
mechanical facts. Use Dexelect and the optimizer as advisory candidate generators. Use PokeBench
and local replay tools for reproducible evaluation. Keep the final decision in PokeSim's existing
candidate, readiness, worth and arbitration seams.
