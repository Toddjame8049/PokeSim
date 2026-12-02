# Strategic Trainer Requirements

## Scope

The Strategic Trainer is an opt-in extension to the existing PokeSim policy and Goal System V2. It
must not replace the policy, create a second planner, or change Original mode behavior. Initial
enhanced behavior is limited to Pokémon Red.

## Strategic behavior

The trainer must identify the next major objective, evaluate the current party and PC, identify
weaknesses and missing roles, evaluate obtainable Pokémon, prefer useful acquisitions over
duplicates, protect important members, develop multiple capable fighters, prepare for upcoming
gyms and rivals, consider long-term movesets and evolution, and preserve valuable one-time
resources.

Readiness must cover multiple capable fighters rather than one dominant carry. It should expose the
number of party or storage candidates that can perform each required role, the weakest coverage gap,
and whether a fallback can survive if the preferred fighter faints.

The evaluation must recognize long-term opportunities even when next-gym readiness is sufficient.
A unique species, gift, fossil, future role, or one-time resource may be selected when the
opportunity is bounded and does not materially delay the current objective.

The trainer must avoid excessive grinding, repeated low-value captures, and duplicate species that
do not improve role coverage, fallback depth, evolution plans, or resource safety. It should prefer
adaptable coverage over a fixed team.

## Modes

- Original mode keeps current behavior exactly. It must not load strategic knowledge or alter
  candidate scores.
- Strategic Trainer mode applies the preference layer through existing candidate offers, readiness,
  PC worth, move scoring, and arbitration.

## Goal System V2 integration

Strategic recommendations are bounded annotations or offers. Existing goal records own execution,
monitoring, backoff, persistence, and arbitration. Preparation may temporarily outrank a story
objective only when the readiness deficit is material and the offer has remaining budget. Once
readiness is met, story progression or a high-value bounded opportunity regains precedence.

## Acceptance principles

- No new planning framework.
- Every decision is explainable from state, generated data, and a bounded knowledge record.
- Preparation has explicit stop conditions and finite budgets.
- Story progression remains possible when preparation is unnecessary.
- Important team members and unique resources are protected by existing lock and worth concepts.
- Shared interfaces and non-Red behavior remain unchanged.
