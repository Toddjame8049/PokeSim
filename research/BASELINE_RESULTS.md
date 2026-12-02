# v0.7.7 Baseline Results

## Baseline identity

| Item | Result |
| --- | --- |
| Checkout | `C:\Users\todd\Desktop\PokeSim-Strategic-Trainer` |
| Commit | `376e2413 Release PokeSim 0.7.7 (#799)` |
| Branch | `strategic-trainer` |
| Working tree | Only the pre-existing untracked `research/` documentation directory |
| Host | Windows PowerShell |
| System Python | 3.14.3 |
| uv-managed Python | 3.14.9 |
| Target baseline | PokeSim v0.7.7, before strategic trainer behavior |

The source identity is established. The locked development environment is now
configured. The repository remains source-clean apart from the untracked
research directory. Generated game data is ignored by Git and was created for
local tests.

## Commands attempted

| Command | Result |
| --- | --- |
| `uv --version` | Could not run. `uv` is not installed or not on PATH |
| `python -m pytest --version` | Could not run. `pytest` is not installed |
| `python -m pokesim.replay --help` | Could not run. Import failed because `pokecore` is not installed |
| `python tools/benchmark_decisions.py --help` | Passed. The benchmark CLI is present and exposes capture, trace, startup and replay |
| `python tools/stage_ladder.py --help` | Could not run. Import failed because `pokecore` is not installed |
| ROM and private scenario inventory | No usable local ROM or private checkpoint was found |

The first five rows above are the Phase 1 starting observations. They were
resolved during this phase as follows:

| Resolution command or check | Result |
| --- | --- |
| Astral official PowerShell installer | Installed uv 0.13.10 at `C:\Users\todd\.local\bin` |
| `uv sync --locked --extra dev` | Passed. Resolved 52 packages and checked 41 packages |
| Import verification | Passed. Python 3.14.9, pytest 9.1.1, local `pokecore` and `pokesim` imported |
| `uv run --locked python -m pokesim.prepare_data --download` | Passed. Generated Red game data from the pinned reference source |
| Generated bundle | `data/game-data/bundles/d3bf838df6aa886793d4ff82f13879f49a6ae6ae5b3fcc922cc9047489117fbf` |
| Generated source | Pinned `pret/pokered` revision from `pokesim/game_data.py` |

The `prepare_data --download` command downloaded only the verified reference
source archive. No ROM was downloaded or added.

## Required prepared-environment baseline

Run these commands from a prepared Linux or CI checkout. They are recorded for
repeatability and were not executed here because `uv` is unavailable.

```sh
uv run --locked --extra dev pytest -n 0 -q \
  tests/test_planning_decide.py \
  tests/test_goal_catalogue.py \
  tests/test_pcvalue.py \
  tests/test_catch_rule.py \
  tests/test_duplicates.py \
  tests/test_capture_diversity.py \
  tests/test_box_capacity.py \
  tests/test_pokemon_locks.py \
  tests/test_readiness_oracle.py \
  tests/test_boss_ready.py \
  tests/test_boss_loss.py \
  tests/test_battle_power.py \
  tests/test_autonomy.py \
  tests/test_behavior_parity.py \
  tests/test_shadow_equivalence.py \
  tests/test_state_schema.py \
  tests/test_schema_upgrade.py

uv run --locked python tools/check_web.py
uv run --locked python tools/check_docs.py
uvx ruff==0.16.9 check pokesim tests tools
```

## Focused baseline execution

The focused PokeSim baseline was run after environment setup with `pytest -n 0`
and the modules listed above. Result:

```text
283 passed, 65 skipped, 1 warning in 159.02s
```

The warning is a Starlette deprecation warning for the AnyIO
`BlockingPortal` alias. No test failures occurred.

The repository load gate is a Linux host tool. It was not invoked on Windows.
The focused run used one pytest worker and did not run the prohibited full
PokeSim suite.

The repository tools also passed:

| Tool | Result |
| --- | --- |
| `uv run --locked python tools/check_docs.py` | Passed. Checked local link destinations in 88 Markdown files |
| `uv run --locked python tools/check_web.py` | Passed. Browser logic checks completed with `All checks passed!` |
| `uvx ruff==0.16.9 check pokesim tests tools conftest.py packages/pokecore` | Passed with exit code 0 |
| `uv run --locked python -m pokesim.replay --help` | Passed. Replay commands loaded and listed |

## PokeSim Core workspace validation

The required package suite was attempted from `packages/pokecore`:

```sh
uv run pytest -q
```

The unmodified full command could not collect two compatibility modules on
Windows because they import the POSIX-only `resource` module:

```text
tests/test_compatibility_boundaries.py
tests/test_compatibility_contracts.py
ModuleNotFoundError: No module named 'resource'
```

The remaining package tests were then run while excluding only those two
modules:

```sh
uv run pytest -q \
  --ignore tests/test_compatibility_boundaries.py \
  --ignore tests/test_compatibility_contracts.py
```

Result:

```text
913 passed, 9 skipped, 10 errors in 132.27s
```

The remaining errors occurred in cartridge or ROM-data-oriented package cases.
No private ROM inputs are present, so those cases cannot be resolved on this
checkout without violating the no-ROM-download restriction. No application or
package source was changed to work around them.

The repository rules prohibit repeating the full suite locally. A behavior
change later requires the prescribed ladder gate and `preflight.py` on a pushed
head, but this documentation-only phase does not authorize a push or preflight.

## Replay baseline inputs

The replay tools are available in source, but a real replay requires private
cartridge and checkpoint inputs. The documented commands are:

```sh
uv run --locked python -m pokesim.replay check-endurance \
  --rom roms/pokered.gb \
  --checkpoint data/private-reproduction/checkpoint.state \
  --baseline /tmp/pokesim-baseline \
  --frames 432000 \
  --require-equivalent \
  --output data/operations/refactor-comparison

uv run --locked python tools/stage_ladder.py snapshot \
  roms/pokered.gb data/ladder/red
```

These were not run during Phase 1B because no private data was available at
that time. Phase 2B later ran the bounded `validate-progress` replay against
the private Red inputs described below.

The replay CLI itself now loads successfully. The Phase 1B replay baseline was
blocked by missing private inputs, not by the Python environment. That blocker
was resolved in Phase 2B when the private Red bundle became available. The
actual replay results are recorded in [GAMEPLAY_BASELINE.md](./GAMEPLAY_BASELINE.md).

## Upstream check

The public release page was checked on 2026-11-29. It identifies v0.7.7 at
commit `376e241` as the latest PokeSim release. The release notes mention the
PyBoy RS 0.2.0 transition, faster battle input, Red post-League Fly, and no
application changes from 0.7.6. PokeSim Core v0.13.0 adds useful mechanical
facts such as Gen II battle-power helpers and input-wait timing, but this phase
is Red-only and the local checkout already pins the v0.7.7 boundary.

A direct `git ls-remote` comparison was attempted and failed because this
environment could not connect to GitHub. Therefore no claim is made about
unreleased branch commits beyond the public release page. Re-check the remote
before implementation.

Reference: https://github.com/afk-sapien/PokeSim/releases

## Baseline conclusion

The v0.7.7 source and focused behavioral baseline are recorded. The main
PokeSim tests, docs check, web checks, Ruff and replay CLI all pass in the
configured Windows environment. The complete pokecore suite remains partially
blocked by Windows POSIX compatibility coverage and cartridge-oriented cases.
No application source, lockfile, Docker setup, Ubuntu deployment, ROM or guide
was modified.

## Phase 2B private replay update

The private baseline bundle was discovered at
`C:\Users\todd\PokeSim-Private\baseline`. It contains one Red adventure,
one Red ROM, a private reference bundle, 20 autosave JSON and state pairs, and
the separate `before-stall` JSON and state pair. The user description said 19
autosaves, so the discovered count is recorded rather than silently changing
the inputs.

Compatibility checks passed:

- The ROM SHA-1 is `ea9bcae617fdf159b045185467ae58b2e4a48b9a`, matching the
  checkpoint metadata.
- The checkpoint metadata reports app version 0.7.7, the `pyboy-rs` backend,
  state format `pyboy-format-15+pyboy-rs-3`, and PyBoy 2.7.0.
- All 42 checkpoint JSON and state files match the SHA-256 entries in the
  private backup manifest.
- The `before-stall.state` file is byte-identical to autosave
  `auto-v1-1795979401230811618.state`.

The successful smoke command was:

```text
uv run --locked python -m pokesim.replay validate-progress --rom <private-rom> --checkpoint <before-stall.state> --frames 18000 --output <private-output.json>
```

It executed 18,012 frames with zero rewinds, 18 initial and final owned
Pokemon, one policy recovery, and a final location of Vermilion Gym. The
replay output remained under the private baseline results directory outside
Git. The initial party was Beedrill 28, Charmeleon 26, Pidgey 13, Paras 11,
Oddish 15 and Ekans 14. The final party was unchanged. Beedrill gained no
level in this smoke, and the final goal was opening the gym electric barriers.

Representative bounded replay results and the before-stall investigation are
in [GAMEPLAY_BASELINE.md](./GAMEPLAY_BASELINE.md).

## Phase 2C reporting and endgame update

The existing `pokecore` state and PokeSim snapshot stack was audited before
adding reporting. It already decodes Red badges, money, named inventory,
party HP, levels, moves, PP, storage, event flags and Hall of Fame count. The
existing event diff already recognizes badge changes, trainer victories,
Champion transitions and blackouts. The stage ladder already defines Red
`badges_8`, `league_first` and `post_game` rungs.

The read-only replay report now exposes those existing values through
`initial_state`, `final_state`, `event_log`, `blackouts` and
`battle_outcomes`. No gameplay decision code was changed. The final focused
reporting and validator tests passed, and the stage and pokecore decoder set
passed 188 tests with 10 skips. The detailed evidence is in
[GAME_STATE_VALIDATION.md](./GAME_STATE_VALIDATION.md).

No supplied private checkpoint reaches eight badges, Victory Road, Indigo
Plateau, the Elite Four, Champion Blue, the Hall of Fame or post-game. The
private bundle also has no ladder manifest or cartridge save. The exact
endgame input requirements are recorded in [ENDGAME_BASELINE.md](./ENDGAME_BASELINE.md).

The full phase result, including actual commands, counts and blockers, is in
[PHASE_2C_RESULTS.md](./PHASE_2C_RESULTS.md).

## Phase 2D final original baseline

Read-only inspection of `baseline-champion` verified the same Red ROM SHA-1,
22 checkpoint pairs and matching JSON manifest to state-file SHA-256 values.
The supplied `baseline-4-badges` path was missing. The latest checkpoint
decoded to eight badges, Hall of Fame count five, 84 owned species, 15,312
money, 28:37:09 playtime and Cerulean Cave 2F.

The historical adventure database contains 1,042 events, 928 progress events,
112 capture receipts and five League claims. It records all eight gym badges,
five numbered Champion events and the first Championship at 22:17:50. It also
records repeated League blackouts and unready preparation decisions.

A supported bounded replay from `league-entry.state` consumed 18,027 frames for
an 18,000-frame request, used zero rewinds, had zero policy recoveries and zero
blackouts, defeated Lorelei and ended in Bruno's Room. This result is an
individual battle transition test, not a complete consecutive League replay.

The detailed evidence and comparison scenarios are in
[FINAL_BASELINE.md](./FINAL_BASELINE.md),
[ENDGAME_VALIDATION.md](./ENDGAME_VALIDATION.md),
[STRATEGIC_OPPORTUNITIES.md](./STRATEGIC_OPPORTUNITIES.md) and
[BENCHMARK_SCENARIOS.md](./BENCHMARK_SCENARIOS.md).
