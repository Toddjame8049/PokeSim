# Catching Strategy Results

## Audited paths

| Path | Phase 5 handling |
| --- | --- |
| `useful_capture` | Shared owned-duplicate gate in Strategic Trainer mode. Original mode is unchanged. |
| `collection_target` | Missing entries, shiny encounters, and explicit collection targets retain existing handling. |
| `repeat_target` | Existing project and returned-legendary path remains an explicit exception and uses the existing PC oracle. |
| `keeps` | Still supplies the existing PC worth verdict. It is not replaced. |
| `reserve` | Storage capacity and reserve decisions remain in the existing callback. |
| Safari incidental capture | Now passes through the same Strategic Trainer gate. |
| Safari repeat target | Recorded as `repeat_target` and remains allowed when the existing collection logic allows it. |
| HM carrier | Existing required-move check remains before duplicate filtering. |
| Story and missing entry | Existing collection and story behavior remains before duplicate filtering. |

## Decision record

The decision record is a dictionary attached to the Strategic Trainer policy details for the current
encounter. It includes:

```text
accepted
species
existing_copies
strategic_benefit
pc_worth
exception
reason
```

The record is advisory evidence for the action already selected by the existing battle policy. It is
reset when a new battle decision is made. Original policy details do not gain these fields.

## Protection and uncertainty

- Red starter identity is protected when generated species data resolves its name.
- Unique and shiny encounters retain explicit protection.
- Required HM carriers and active essential goals retain their existing priority.
- A missing species entry is accepted through the existing missing-entry rule.
- Unknown species data is rejected in the enhanced path.
- Missing storage information is rejected as unknown by the duplicate adapter.
- The evaluator operates only for game version `red`. Other versions fall back to the Original path.
- PC release protection and withdrawal eligibility remain separate. This feature does not change release
  operations.

## Benefit model

The marginal signal combines the existing evaluator's replacement benefit with new role coverage,
new usable offensive coverage, and positive battle-effectiveness improvement over the best same-species
copy. It is deterministic and bounded to the current party plus candidate. It is not a damage simulator,
training-cost measurement, or independent PC value oracle.

The existing PC worth result remains a hard prerequisite. Therefore a strong candidate that the PC would
not retain is rejected, while an explicit collection or story exception is not silently reclassified as
an incidental duplicate.

## Test scenarios

The new focused tests cover:

- New species acceptance despite a false duplicate PC verdict
- Existing-copy count and PC-worth rejection
- Unknown species rejection
- Original capture behavior equivalence at the helper boundary
- Snapshot immutability during advisory evaluation

The existing catch and diversity suites continue to cover full and locked storage, rare encounters,
required HM acquisitions, Safari behavior, explicit repeat targets, incoming trades, and generation
parity.

## Replay evidence

Paired replay evidence is recorded in [PHASE_5B_RESULTS.md](./PHASE_5B_RESULTS.md) and
[COMPARATIVE_REPLAY_RESULTS.md](./COMPARATIVE_REPLAY_RESULTS.md). The earliest private checkpoint
contained duplicate encounters. Strategic Trainer rejected ten duplicate opportunities and consumed zero
balls, while Original consumed one ball and acquired no Pokémon. No accepted duplicate or new acquisition
occurred, so no team-strength improvement is claimed.
