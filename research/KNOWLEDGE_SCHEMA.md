# Strategic Knowledge Schema

## Purpose and boundary

This schema stores bounded recommendations for the opt-in Strategic Trainer mode. It is an input
to existing candidate construction, readiness, PC worth, move scoring, and arbitration. A record
never mutates game state and never creates a second planner.

The current knowledge set is Red-only. Other games may ignore these records while retaining shared
interfaces and Original mode behavior.

The local source is the saved guide [GameFAQs_ Pokemon Red Version (GB) Guide and Walkthrough by.mht](./GameFAQs_%20Pokemon%20Red%20Version%20(GB)%20Guide%20and%20Walkthrough%20by.mht). Guide material is paraphrased and remains local.

## Evidence model

Every recommendation has two independent validation fields.

```json
{
  "validation": {
    "mechanical": "verified | partial | unresolved | contradicted",
    "replay": "verified | attempted_failed | not_run | not_applicable"
  }
}
```

Mechanical validation means that species, moves, types, levels, encounters, item uniqueness,
trainer rosters, or other deterministic facts agree with generated PokeSim game data and relevant
tests. Replay validation means that the recommendation was exercised in a supported replay or
deterministic gameplay scenario. A mechanical match is not replay validation.

Confidence is a decimal in `[0.0, 1.0]` and describes confidence in the recommendation, not a
probability of winning a battle.

## Readiness scale

Readiness is an integer from `0` through `100`.

| Score | Interpretation |
| --- | --- |
| `0` | no relevant evidence or capability |
| `1-24` | capability is absent or unusable |
| `25-49` | partial coverage with a material weakness |
| `50-69` | plausible readiness, still fragile |
| `70-84` | operationally ready with a reasonable fallback |
| `85-100` | robust readiness with multiple usable options |

Readiness is not a win probability. It must be computed from inspectable features such as level
coverage, usable damage types, control options, survivability, healing budget, and capable-fighter
count. One over-levelled Pokémon must not produce a robust score for a six-member objective.

## Record contract

```json
{
  "id": "red.gym.pewter.water_or_grass",
  "game": "red",
  "kind": "gym",
  "source": {
    "kind": "guide",
    "local_file": "research/GameFAQs_ Pokemon Red Version (GB) Guide and Walkthrough by.mht",
    "anchor": "pewter-gym"
  },
  "trigger": {"objective": "pewter_gym", "phase": "before"},
  "recommendation": "Prefer a usable Water or Grass answer while retaining a fallback fighter.",
  "roles": ["gym_counter", "fallback_fighter"],
  "benefits": ["reduces type disadvantage"],
  "costs": ["training time", "party slot or capture opportunity"],
  "stop_conditions": [
    {"metric": "readiness", "operator": ">=", "value": 70},
    {"metric": "capable_fighters", "operator": ">=", "value": 2}
  ],
  "budget": {
    "max_frames": 12000,
    "max_battles": 40,
    "max_captures": 2,
    "max_candidate_actions": 8
  },
  "confidence": 0.70,
  "validation": {"mechanical": "partial", "replay": "not_run"},
  "test_scenarios": ["red.pewter.readiness.two_fighters"]
}
```

All preparation recommendations require a meaningful finite budget. At least one of
`max_frames`, `max_battles`, or `max_candidate_actions` must be positive, and unlimited values are
forbidden in the initial schema. A capture budget is required for acquisition records.

## Controlled values

`kind` is one of `acquisition`, `party`, `training`, `gym`, `moveset`, `evolution`, `resource`,
or `league`. `source.kind` is one of `guide`, `game_data`, `test`, `design`, or `inference`.
`validation.mechanical` and `validation.replay` use only the values shown above.

## Integration rules

1. Existing Goal System V2 owns execution, arbitration, backoff, and persistence.
2. Knowledge records add candidate annotations, requirements, or bounded offers.
3. Readiness and PC worth remain explainable and testable without the guide.
4. Guide recommendations cannot override hard safety rules, story prerequisites, or resource locks.
5. Original mode does not load or apply strategic knowledge records.
6. A recommendation with unresolved mechanics remains a draft and cannot be a hard gate.

Examples in this document are drafts only. They are not validated recommendations, and the
confidence value is informational until the recommendation has mechanical and replay evidence.
The machine-readable draft set is [STRATEGIC_KNOWLEDGE.json](./knowledge/STRATEGIC_KNOWLEDGE.json).
