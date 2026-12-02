# Game State Validation

## Scope

This report covers the read-only reporting extension used by the replay
validator. It does not change policy decisions, emulator behavior, game data
or private inputs.

## Existing decoder audit

The authoritative state path is the existing `pokecore` and PokeSim snapshot
stack:

| Concern | Existing source | Reused function or field | Result |
| --- | --- | --- | --- |
| Typed state | [state.py](../packages/pokecore/src/pokecore/state.py) | `read_state` and `GameState` | Decodes player, party, boxes, bag, events and map state |
| Red WRAM snapshot | [ram.py](../pokesim/ram.py) | `read_snapshot`, `Snapshot` | Provides the replay-compatible Red state and `to_dict` report |
| Party details | [pokemon.py](../pokesim/pokemon.py) | `party_details`, `move_details` | Adds species names, types, moves, PP, stats, status and experience |
| Bag names | [ram.py](../pokesim/ram.py) | `ITEM_NAMES`, `Snapshot.to_dict` | Converts item IDs to generated names and quantities |
| Badges | [ram.py](../pokesim/ram.py) | `BADGES`, `Snapshot.badge_list` | Converts the Red badge bit field to individual names |
| Story and League flags | [strategy_data.py](../pokesim/strategy_data.py) | `EVENTS`, `event_set` | Reads validated generated event indices |
| Progress events | [events.py](../pokesim/events.py) | `diff` | Detects badges, trainers, League Champion transitions and blackouts |
| Save-stage summary | [save_summary.py](../packages/pokecore/src/pokecore/save_summary.py) | `summarize_save` | Decodes cartridge saves and stages without an emulator |
| Replay reporting | [validate_progress.py](../pokesim/replay/validate_progress.py) | `run` | Runs a copied checkpoint without rewinds |

No duplicate address decoder was added.

## Reporting extension

[state_report.py](../pokesim/replay/state_report.py) builds a JSON-safe report
from the existing `Snapshot.to_dict()` output. It adds:

- `badge_count` and the existing individual badge names
- `gym_leader_victories` from the generated `EVENT_BEAT_*` flags
- individual Elite Four victory flags from the generated room trainer flags
- Champion victory from `EVENT_BEAT_CHAMPION_RIVAL`
- Hall of Fame count and completion status

[validate_progress.py](../pokesim/replay/validate_progress.py) now includes
initial and final decoded state, event log, blackout events and battle outcome
events. Existing compact fields remain unchanged for compatibility.

The report already exposes named inventory, quantities, money and full party
move and PP details through `Snapshot.to_dict()` and `party_details`.

## Real checkpoint validation

The private before-stall smoke replay used 18,012 executed frames.

| Field | Initial | Final |
| --- | --- | --- |
| Map | Vermilion City | Vermilion Gym |
| Badges | Boulder, Cascade | Boulder, Cascade |
| Badge count | 2 | 2 |
| Gym leader victories | Brock, Misty | Brock, Misty |
| Money | 2,353 | 1,883 |
| Owned count | 18 | 18 |
| Blackouts | 0 | 0 during replay |
| Policy recoveries | 0 | 1 during replay |
| Hall of Fame count | 0 | 0 |
| Champion | false | false |

The party remained Beedrill 28, Charmeleon 26, Pidgey 13, Paras 11, Oddish
15 and Ekans 14. The report recorded named item quantities, a 470 money
decrease, two trainer victories, no badge transition and no League outcome.

## Focused tests

The associated reporting tests are in
[test_replay_state_report.py](../tests/test_replay_state_report.py). The
focused run also exercised [test_validate_progress.py](../tests/test_validate_progress.py),
[test_progress_events.py](../tests/test_progress_events.py),
[test_replay_progress.py](../tests/test_replay_progress.py),
[test_stage_ladder.py](../tests/test_stage_ladder.py),
[test_state.py](../packages/pokecore/tests/test_state.py) and
[test_snapshot_fields.py](../packages/pokecore/tests/test_snapshot_fields.py).

Results were 188 passed and 10 skipped for the stage and decoder set, and 53
passed and 3 skipped for the replay and progress set. A final targeted rerun
after correcting the Elite Four flag mapping passed 4 tests.

## Limitations

The replay report can establish a state snapshot and event transitions, but a
checkpoint before the League cannot establish later victories. Badge and
League flags are false in the supplied state because the supplied state has
not reached those events. No late-game result is inferred from the adventure
metadata.
