# Comparative Replay Results

## Classification

These results are bounded checkpoint replays, not a complete adventure replay and not a consecutive
League run. They use the existing audit runner and the private Red inputs.

## Inputs

| Input | Value |
| --- | --- |
| ROM | Private validated Red ROM, 1 MiB |
| ROM SHA-1 | `ea9bcae617fdf159b045185467ae58b2e4a48b9a` |
| Earliest checkpoint | `auto-v1-1795973995921608812.state` |
| Earliest checkpoint frame | `576505` |
| Earliest state SHA-256 | `7efe55736ef430a872919793410d625273425c92901edcc597aa37f821e55bf8` |
| Second checkpoint | `before-stall.state` |
| Seed | `7` |
| Frame budget | `18,000` requested |
| Goal randomization | Enabled with `--reseed-goals` |

## Earliest checkpoint comparison

The checkpoint began with 14 owned entries and six party members. All 10 Original encounters observed
in the bounded window were duplicates. Original consumed one ball and acquired no Pokémon. Strategic
Trainer observed 11 duplicates, rejected 10 duplicate decisions, consumed no balls, and acquired no
Pokémon.

Strategic decision reasons were explicit:

- Eight decisions were rejected because the existing PC worth oracle did not retain the copy.
- Two decisions were rejected because the PC worth result was true but marginal team benefit was zero.
- No decision was accepted.

Both runs ended with 14 owned entries and the same party levels:

```text
[(114, 19), (165, 4), (36, 6), (178, 23), (36, 13), (109, 11)]
```

The Strategic Trainer run consumed one fewer frame in the audit window and avoided one ball. Its measured
replay time was 19.186 seconds versus 19.158 seconds for Original. This small difference is not treated as
a performance regression because it is one bounded Windows run. Its later encounter sequence differed
because avoiding a ball attempt changes the game timing. This is expected for behavioral comparison and
means encounter counts after the first divergence are not paired by ordinal position.

## Before-stall comparison

The before-stall checkpoint produced no wild encounters, no captures, and no ball consumption in either
mode. Both runs consumed 18,019 frames, had zero errors, one recovery, identical goal shares, identical
party levels, and identical ownership counts.

## Acceptance and equivalence

The early result is conclusive for the narrow observed behavior: Strategic Trainer rejected unnecessary
duplicate opportunities that Original attempted, with no observed progression loss, blackout, recovery
increase, or acquired-Pokémon difference.

It is not evidence that Strategic Trainer improves team strength because no duplicate was accepted and no
new team member was acquired. It is also not evidence about HM, story, legendary, shiny, Safari, or
repeat-target exceptions because none occurred in the bounded windows.

The before-stall result supports Original-mode equivalence for a checkpoint with no relevant wild
encounters. Broader equivalence requires the remaining replay matrix and should use the same checkpoint,
seed, and frame budget for each mode.

## Reusable command shape

```text
python -m pokesim.replay audit run ROM STATE 18000 OUT.json \
  --seed 7 --reseed-goals --strategy-mode original

python -m pokesim.replay audit run ROM STATE 18000 OUT.json \
  --seed 7 --reseed-goals --strategy-mode strategic_trainer
```

Outputs should remain outside the repository and private inputs should remain read-only.
