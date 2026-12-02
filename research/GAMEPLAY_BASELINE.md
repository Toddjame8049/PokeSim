# Phase 2B Gameplay Replay Baseline

## Scope and controls

This report records read-only replay validation for the v0.7.7 source at the
Windows checkout. No application source, private input, Docker setup or Ubuntu
instance was modified. Replay outputs were written to
`C:\Users\todd\PokeSim-Private\baseline-results`, outside the repository.

The existing command was used:

```text
uv run --locked python -m pokesim.replay validate-progress --rom <private-rom> --checkpoint <checkpoint.state> --frames 18000 --output <private-output.json>
```

One initial attempt passed a directory to `--output` and failed with
`PermissionError`. The CLI requires a JSON file path. The corrected command
completed successfully.

## Private input inventory

The private root was `C:\Users\todd\PokeSim-Private\baseline`.

| Input | Observed result |
| --- | --- |
| Adventure | Red, strategic policy, Charmander starter, adventure id `3b0990e3a5034a598582463c6c4d2cc3` |
| ROM | One `rom.gb` under the private ROM store |
| Reference data | Private current reference and Red bundle with strategy and tables |
| Autosaves | 20 JSON and state pairs |
| Additional checkpoint | `before-stall.json` and `before-stall.state` |
| Backup manifest | Present as `backup.json` |

The discovered autosave count is 20, although the request described 19. No
file was removed or renamed.

## Phase 2D final baseline cross-reference

The later `baseline-champion` bundle is documented in
[FINAL_BASELINE.md](./FINAL_BASELINE.md) and
[ENDGAME_VALIDATION.md](./ENDGAME_VALIDATION.md). It contains a `league-entry`
checkpoint, a preserved `before-stall` checkpoint and a latest autosave. All
available checkpoint manifests matched their paired state file hashes. The
advertised `baseline-4-badges` directory was not present.

The final autosave decodes to eight badges, Hall of Fame count five, 84 owned,
15,312 money and 28:37:09 playtime. Historical database events record the
first Championship at 22:17:50 and five numbered Champion victories. A bounded
18,000-frame replay from `league-entry.state` defeated Lorelei and reached
Bruno's Room without a blackout, but it was not a complete League replay.

## Compatibility and integrity

The computed ROM SHA-1 is
`ea9bcae617fdf159b045185467ae58b2e4a48b9a`, which matches the checkpoint
metadata. The checkpoint metadata identifies app version 0.7.7, emulator
backend `pyboy-rs` 0.2.0, state format `pyboy-format-15+pyboy-rs-3`, and
PyBoy 2.7.0.

All 42 checkpoint JSON and state files were hashed with SHA-256 and compared
with the entries in the private backup manifest. The result was 42 checked,
42 matched and 0 mismatched. The `before-stall.state` hash is
`0e0b6fca45230d020655e6f6804da198a0a10625c413c67d494ce75300dc90f7`, and the
`before-stall.json` hash is
`f3a47433362d4bfe58b6626c0231c2ce5f660775e1651ef1748f610af409cd9a`.
The before-stall state is byte-identical to autosave
`auto-v1-1795979401230811618.state`.

## Checkpoint progression

Checkpoint metadata supplied frame, history and recovery information. The
available adventure stages are:

| Checkpoint range | Frame range | Last recorded place | Recovery count | Interpretation |
| --- | ---: | --- | ---: | --- |
| First seven autosaves | 576,505 to 684,596 | Route 24 | 9 | Early Cerulean and Route 24 progression |
| Autosaves eight through twelve | 702,609 to 774,674 | Route 24 | 9 to 10 | Continued Route 24 activity and new encounters |
| Autosave thirteen | 792,694 | S.S. Anne 2F | 10 | Ship traversal and trainer progression |
| Autosaves fourteen through nineteen | 810,730 to 900,823 | Vermilion Dock | 13 | Dock transition and gym approach |
| Autosave twenty | 909,201 | Vermilion Dock | 13 | Latest supplied autosave |
| Before-stall | 900,823 | Vermilion Dock | 13 | Same binary state as autosave nineteen |

The associated adventure metadata reports 27 to 44 seen maps across the
autosaves, 4 completed pickups, and no championship. Its recent activity ends
at Vermilion Gym after Vermilion City and Vermilion Mart activity.

## 18,000-frame smoke result

The before-stall checkpoint replay completed with the following result:

| Field | Initial | Final |
| --- | --- | --- |
| Frames | 0 | 18,012 |
| Location | Vermilion City on restored party scan | Vermilion Gym |
| Owned Pokemon | 18 | 18 |
| Party | Beedrill 28, Charmeleon 26, Pidgey 13, Paras 11, Oddish 15, Ekans 14 | Same six species and levels |
| Policy recoveries | 0 during replay | 1 |
| Final goal | Not applicable at frame zero | Open the gym’s electric barriers |
| Rewinds | 0 | 0 |
| Completed pickups | Existing four | Existing four |

Achievements during the smoke were entering Vermilion Gym, defeating a
Sailor and defeating a Rocker. The replay reported an item-count transition
from 13 populated item entries to 13 populated entries, with the quantity of
item id 4 increasing from 14 to 15. The replay also recorded collection and
pickup decisions including TM Water Gun, TM Whirlwind, TM Thunder Wave,
Antidote, Potion and Moon Stone detour outcomes.

## Representative bounded scenarios

Each scenario used 18,000 requested frames and the same Red ROM.

| Scenario | Initial party | Final party | Owned | Frames | Recoveries | Final location | Final goal | Observed events |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| Route 24 | Beedrill 18, Rattata 4, Pidgey 6, Charmeleon 23, Pidgey 13, Paras 11 | Beedrill 19, Rattata 4, Pidgey 6, Charmeleon 23, Pidgey 13, Paras 11 | 14 to 14 | 18,016 | 0 | Route 24 | Prepare for Misty | Beedrill reached level 19 |
| S.S. Anne autosave | Beedrill 26, Pidgey 6, Charmeleon 25, Pidgey 13, Paras 11, Oddish 15 | Same party and levels | 15 to 16 | 18,001 | 3 | Route 11 | Prepare for Lt. Surge | Entered Route 11, caught Drowzee, defeated a Youngster |
| Vermilion Dock | Beedrill 28, Charmeleon 26, Pidgey 13, Paras 11, Oddish 15, Ekans 14 | Beedrill 29, Charmeleon 26, Pidgey 13, Paras 11, Oddish 15, Ekans 14 | 18 to 18 | 18,015 | 1 | Vermilion Gym | Challenge Lt. Surge | Defeated a Rocker, Beedrill leveled, defeated a Sailor |

The S.S. Anne checkpoint ending on Route 11 is a meaningful progression result,
not a stage-label error. The replay played onward from the ship checkpoint for
the bounded frame budget.

## Before-stall investigation

The before-stall checkpoint is not a distinct binary state from autosave
`auto-v1-1795979401230811618.state`. It begins at frame 900,823 on Vermilion
Dock, with 18 owned Pokemon, 13 recoveries in policy state, 35,379 decisions,
40 recorded interactions, four completed pickups and no championship.

The policy history contains navigation failures in Cerulean City, Route 24,
S.S. Anne 2F and Vermilion Dock. It also contains a failed FURY ATTACK menu
request and repeated failed transition approaches. During the bounded replay,
the policy made one recovery and progressed into Vermilion Gym, defeating two
trainers. This is evidence of recoverable local navigation friction, not a
reproduced hard stall in the bounded run. A longer stall diagnosis would need
the repository's dedicated stall tools and a separately approved bounded job.

## Goals, resources and recovery evidence

The checkpoint policy state records the strategic policy, Charmander starter,
Helix Fossil choice, 4 completed pickups, 13 recoveries and 35,379 decisions
at the before-stall frame. The replay output records the active end goals for
the tested windows. It does not expose badge ownership or a complete game
inventory in human-readable species and item names, so badges are not claimed
from this run. The private checkpoint JSON likewise carries policy and run
memory rather than a complete decoded party, badge and item ledger.

The generated replay output does provide party species and levels, owned-count
changes, item-id and quantity deltas, pickup history, achievements and final
goal. Badge-level recording remains a validation gap for this CLI output and
should be added to a later read-only reporting tool or extracted through an
existing state inspection path before strategic acceptance tests depend on it.

## Remaining blockers

- The Windows run verifies the replay CLI and private input compatibility, but
  the Linux-only load gate was not run because this checkout is on Windows.
- No full ladder or long endurance run was performed. The bounded scenarios
  were chosen to respect the repository's one-heavy-job and local-run rules.
- Badge ownership and a complete decoded inventory are not present in the
  `validate-progress` report. They remain unverified here.
- No claim of Champion or Elite Four replay validation is made. The available
  checkpoints end before that content and the bounded scenarios do not reach
  it.
- The private result files remain outside Git as required.

## Phase 2C reporting extension

The replay validator now includes `initial_state` and `final_state` reports
built from the existing [ram.py](../pokesim/ram.py) snapshot decoder. These
reports expose individual badges, badge count, money, named inventory and
quantities, party HP, levels, move names and PP, gym leader victory flags,
individual Elite Four victory flags, Champion status, Hall of Fame count,
blackouts and the event log. The implementation is in
[state_report.py](../pokesim/replay/state_report.py), with focused coverage in
[test_replay_state_report.py](../tests/test_replay_state_report.py).

The corrected real replay reported Boulder and Cascade, Brock and Misty,
money 2,353 to 1,883, zero blackouts and one policy recovery. No Elite Four,
Champion or Hall of Fame transition was observed.
