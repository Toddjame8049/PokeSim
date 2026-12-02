# Endgame Baseline

## Supported existing methods

The repository already defines a reusable endgame validation shape:

- [stage_ladder.py](../tools/stage_ladder.py) defines Red rungs for
  `badges_8`, `league_first` and `post_game`.
- `snapshot` creates rung saves from a fresh supported run.
- `adopt` can preserve an existing checkpoint as a named rung when a ladder
  manifest exists.
- `check` reconstructs a cartridge save from a rung and validates its stage
  with `pokecore.save_summary`.
- `gate` runs bounded 108,000-frame checks from each rung on seeds 7, 8 and 9
  under the repository load gate.
- [rung.py](../pokesim/replay/rung.py) supplies replay stage and waste
  summaries.
- [story/gen1.json](../pokesim/story/gen1.json) identifies League entrance,
  Lorelei, Bruno, Agatha, Lance and Champion Blue objectives.
- [events.py](../pokesim/events.py) identifies trainer outcomes, Champion
  transitions and the Hall of Fame map.
- [save_summary.py](../packages/pokecore/src/pokecore/save_summary.py) uses
  the existing Red save checksum and stage logic.

PokeBench is not present in this checkout. No PokeBench code or dependency was
added. Its useful baseline concept is represented locally by the existing
stage ladder, rung replay and gate comparison tools.

## Private input coverage

The supplied private directory contains one Red ROM, one strategic adventure,
20 autosave pairs and one duplicate before-stall pair. The latest supplied
state is frame 909,201 at Vermilion Dock with two badges. No supplied state
reaches Victory Road, Indigo Plateau or any League room.

The private directory contains no `.sav` file and no stage-ladder
`ladder.json`. An attempt to use the existing `adopt` and `check` commands on
a derived private ladder therefore did not create a checkable rung because
the ladder manifest was absent. The private backup inputs were not changed.

## Endgame validation matrix

| Stage | Suitable supplied input | Result |
| --- | --- | --- |
| Eight gym badges | No | Not available. Latest state has two badges |
| Victory Road | No | No checkpoint or save supplied |
| Indigo Plateau | No | No checkpoint or save supplied |
| Lorelei | No | No League-room checkpoint supplied |
| Bruno | No | No League-room checkpoint supplied |
| Agatha | No | No League-room checkpoint supplied |
| Lance | No | No League-room checkpoint supplied |
| Champion Blue | No | No Champion-room checkpoint supplied |
| Hall of Fame | No | Hall of Fame count is zero in the supplied state |
| Post-game | No | No Hall of Fame or post-game checkpoint supplied |

The bounded before-stall replay is an approach-to-gym scenario, not an
endgame scenario. It reached Vermilion Gym and defeated Sailor and Rocker,
but did not defeat Lt. Surge.

## Required future inputs

To validate the full Red endgame without fabricating state, provide either a
private stage ladder or read-only checkpoints with metadata and states for:

1. a valid eight-badge state before Victory Road
2. Victory Road or Indigo Plateau entrance
3. the first Lorelei room before battle
4. the first Bruno room before battle
5. the first Agatha room before battle
6. the first Lance room before battle
7. Champion Blue's room before battle
8. the Hall of Fame map or post-battle state
9. a post-game world state after returning from the Hall of Fame

For a complete consecutive League run, one pre-League state is also required,
along with a replay run long enough to cover all five battles. Individual room
checkpoints can validate individual battle fixtures only. They cannot prove a
consecutive League run or full-game completion.

## No unsupported claims

No gym victory beyond the two badges in the supplied state, Elite Four
victory, Champion victory, Hall of Fame completion or post-game transition is
claimed by this baseline.
