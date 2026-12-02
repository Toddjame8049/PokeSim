# Benchmark Scenarios

These scenarios define reusable comparisons between Original mode and the
future opt-in Strategic Trainer mode.

## Common rules

- Use the same Red ROM SHA-1 and reference bundle.
- Preserve checkpoints and write replay output outside Git.
- Report requested and consumed frames, rewinds, recoveries and blackouts.
- Report party, storage, badges, money, named items, moves and PP at both ends.
- Do not call an individual battle a complete League run.

## Scenarios

| ID | Input | Purpose | Measures | Stop condition |
| --- | --- | --- | --- | --- |
| RED-2B-STALL | `baseline/before-stall.state` | Early catching and stall behavior | badges, captures, replacement, PC worth, blackouts | 18,000 frames or stable post-gym state |
| RED-8B-ENTRY | `baseline-champion/league-entry.state` | League readiness | readiness, HP, PP, moves, item use, goals | Champion, blackout, recovery loop or budget |
| RED-LEAGUE-ROOM | `baseline-champion/league-entry.state` | Individual battle transition | Lorelei and Bruno outcomes, frames, rewinds | 18,000 frames or next room |
| RED-POSTGAME | latest champion autosave | Postgame arbitration | HOF count, money, items, projects and stops | 18,000 frames or stable state |
| RED-HISTORICAL | adventure database | Historical comparison | first Championship, five wins, blackouts, party levels | Historical end row |

## Acceptance criteria

1. Original mode preserves the existing deterministic replay fields.
2. Strategic Trainer reaches each gym without manual commands between gyms.
3. Preparation never exceeds its bounded budget without a measurable benefit.
4. At least three capable fighters meet the League readiness threshold unless a
   knowledge record explicitly permits less.
5. Duplicate captures are rejected or justified by role, evolution, move or a
   one-time opportunity.
6. One-time TMs and unique items remain reserved below the configured score
   threshold.
7. Blackouts, recoveries and Champion transitions remain observable.

## Required result labels

Each future result must identify whether it is decoded checkpoint state,
historical database evidence, bounded individual replay, bounded consecutive
League replay, complete adventure replay or an inference. The current baseline
has no complete adventure replay result in this phase.
