# Pokémon Evaluations

This is a compact strategic index for Red. It summarizes the local guide's ratings and explains
how they can become role evidence for existing PC worth and candidate arbitration. It is not a
Pokédex or encounter table. Mechanical facts remain in generated PokeSim game data.

## Guide-derived signals

| Candidate | Guide signal | Strategic role | Acquisition note |
| --- | --- | --- | --- |
| Squirtle | S | early Water anchor, Brock answer, later Surf user | Starter choice only |
| Charmander | A | Fire attacker with strong later matchups | Weak early gym path needs support |
| Bulbasaur | B | early Grass control and safe progression | Strong early utility despite lower rank |
| Nidoran female or male | S | flexible Ground and Poison coverage | Prefer one good line over duplicates |
| Rattata | A | immediate physical attacker and temporary coverage | Replace when a stronger role is secured |
| Mankey | A early, lower later in Red | early Fighting and Dig candidate | Value depends on timing |
| Sandshrew | A in the guide | physical Ground role and Slash timing | Not available as a normal Red acquisition. Treat this as a Blue-only guide signal and do not offer it in Red |
| Clefairy | A | flexible Normal and special coverage | Stone timing and TM competition matter |
| Jigglypuff | A | accessible bulk and flexible coverage | Avoid spreading scarce TMs |
| Abra | A | long-term Psychic specialist | Fragile before evolution and weak early moves |
| Geodude | B | physical bulk and Rock or Ground coverage | Consider overlap with Nidoran |
| Omanyte | B | late Water and Rock special role | Fossil choice is one-time and late |
| Kabuto | C | late Rock and Water role | Usually lower special-coverage priority |
| Magikarp | C | delayed Gyarados project | Start early only with a bounded plan |

Pidgey, Weedle, Zubat, Paras, Ekans, and Venonat are less favored by the guide because of weak
moves, late evolution, poor typing, or poor timing. They remain valid when they solve an immediate
role or provide required utility. Pikachu is situational because it helps against Water and Flying
targets but is ineffective against Ground targets.

## Policy use

Guide rank is a soft prior, never a species allowlist. Add role coverage, current level, available
moves, evolution path, duplication penalty, and opportunity value. Award extra value to unique gifts,
fossils, game-corner exclusives, and one-chance encounters. Reduce value when a party or PC member
already fills the role without a meaningful fallback improvement.

## Provenance and status

Guide anchors are `#pokemon-evaluations`, `#s-rank`, `#a-rank`, `#b-rank`, `#c-rank`, `#d-rank`,
`#f-rank`, and `#unranked` in the local MHTML guide. Ratings are guide recommendations. Species,
moves, types, evolution, and availability require mechanical checks against the generated bundle.
No row has replay validation.
