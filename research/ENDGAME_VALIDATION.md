# Endgame Validation

## Inputs and integrity

| Bundle | Evidence |
| --- | --- |
| `baseline` | 42 JSON and state pairs, latest frame 909201, two badges |
| `baseline-4-badges` | Missing at the supplied path |
| `baseline-champion` | 22 JSON and state pairs, including `league-entry` and postgame autosaves |

Both available bundles use Red ROM SHA-1
`ea9bcae617fdf159b045185467ae58b2e4a48b9a`. Every inspected checkpoint JSON
manifest matched the SHA-256 of its paired state file. Private inputs were not
modified.

## Checkpoint states

`league-entry` is frame 5,822,700 in Lorelei's Room with all eight badges,
Hall of Fame count four, 72 owned and 7,013 money. Its party is Snorlax 82,
Charizard 52, Beedrill 59, Weezing 47, Fearow 45 and Hitmonchan 30.

`before-stall` is frame 6,183,556 in Cerulean Cave 1F with Hall of Fame count
five, 83 owned, 15,312 money and 28:26:38 playtime.

The latest autosave is frame 6,221,682 in Cerulean Cave 2F with eight badges,
Hall of Fame count five, 84 owned, 15,312 money and 28:37:09 playtime.

## Replay results

A bounded replay from `league-entry.state` for 18,000 requested frames consumed
18,027 frames due to existing transition handling. It used zero rewinds, zero
policy recoveries and zero blackouts, defeated Lorelei and ended in Bruno's
Room with next goal `Challenge Bruno`. This is an individual battle transition
test, not a complete consecutive League replay.

## Validation matrix

| Stage | Evidence | Status |
| --- | --- | --- |
| Eight badges | Eight badge events and final flags | Verified |
| Victory Road | Historical trainer events on floors 1F and 2F | Verified visited and fought |
| Indigo Plateau | Historical League room events | Verified visited |
| Lorelei | Historical victories and bounded replay victory | Verified |
| Bruno | Historical victories and historical sequence | Verified |
| Agatha | Historical victories after earlier blackouts | Verified historically |
| Lance | Historical victories after earlier blackouts | Verified historically |
| Champion Blue | Historical rival defeats and five Champion events | Verified historically |
| Hall of Fame | Five Champion events and final HOF count five | Verified |
| Postgame | Post-HOF maps, collection and rematch projects | Verified historically |
| Complete replay from checkpoint | No full bounded replay run | Not replay-validated |

The current decoded Elite Four event flags are false in Hall of Fame
checkpoints because the game resets room flags. Historical event rows are the
authoritative evidence for individual victories.

## Meaning of League wins

`progress.league`, adventure summary `wins`, five League claims and five
numbered Champion events all count completed Hall of Fame transitions. They do
not count individual Elite Four victories. The one declined reward does not
reduce the win count.

## Remaining evidence gaps

- The advertised four-badge backup is absent.
- No preserved checkpoint is immediately before the first League attempt.
- No standalone checkpoint exists for each Elite Four battle.
- No full replay from frame zero to Hall of Fame was run in this phase.
- The dashboard's 165-area value and decoded `seen` value of 130 have not been
  proven to be the same metric.
