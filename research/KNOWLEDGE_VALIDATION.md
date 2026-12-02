# Strategic Knowledge Validation

## Scope

This review covers the local GameFAQs guide, generated Red game data, existing tests, and the draft
records in [STRATEGIC_KNOWLEDGE.json](./knowledge/STRATEGIC_KNOWLEDGE.json). It does not claim replay
evidence because no supported replay was available in the baseline environment.

## Counts

| Measure | Count | Status |
| --- | ---: | --- |
| Strategic recommendation records | 8 | draft set |
| Guide-derived recommendation families | 34 | paraphrased and indexed |
| Mechanically verified record claims | 4 | generated data or focused tests |
| Mechanically partial record claims | 4 | needs targeted checks |
| Replay-verified recommendations | 0 | no replay input available |
| Unresolved strategic claims | 18 | require deterministic scenarios or replay |
| Missing knowledge areas | 7 | listed below |

The recommendation count is deliberately smaller than the guide's chapter count. The knowledge
layer stores reusable policy rules rather than reproducing a walkthrough.

## Verified mechanical claims

The generated Red bundle verifies the existence of the relevant maps, species, moves, items,
notable trainers, and event structure used by the records. Existing focused tests cover planning,
catching, duplicate handling, PC worth, party selection, readiness, move scoring, persistence, and
runtime seams. The training switch pattern and League consecutive-battle structure are represented
by existing mechanics and tests.

Mechanical verification does not prove that a recommendation wins a real run.

## Unresolved claims

1. Relative value of guide species ranks under different starter choices.
2. Whether two capable fighters is sufficient for each gym roster.
3. Best duplicate threshold for each role and level gap.
4. Optimal TM recipient across a changing party.
5. Best evolution delay for each stone evolution.
6. Training area efficiency under current health and travel cost.
7. Safe consumable quantities for the League.
8. Long-term value of fossils, Safari targets, gifts, and legendaries.
9. Champion coverage under each starter branch.

## Missing knowledge

The draft still needs explicit route opportunity identifiers, trainer roster feature extraction,
per-species move timing, quantitative cost calibration, party replacement examples, legendary and
Safari capture budgets, and replay scenario fixtures. These should be added without duplicating
generated encounter, species, move, map, or type tables.

## Validation protocol

1. Validate each mechanical claim from the current generated bundle and focused tests.
2. Add a deterministic unit or policy scenario for the candidate and stop condition.
3. Run a supported replay only when a private ROM and checkpoint are available.
4. Record replay seed, starting state, objective, result, and budget usage.
5. Do not upgrade `replay` from `not_run` to `verified` based on static inspection.

## Provenance

Guide source: the local MHTML capture, with anchors such as `#gameplay-hints-and-tips`,
`#pokemon-evaluations`, each gym anchor, `#tms-and-hms`, `#evolution`, and `#indigo-plateau`.
Mechanical source: `data/game-data/current.json` and its generated bundle. Implementation seams and
test references are documented in [ARCHITECTURE.md](./ARCHITECTURE.md) and
[TESTING_PLAN.md](./TESTING_PLAN.md).
