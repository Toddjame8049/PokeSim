# Phase 5B Results

## Replay mode support

The existing checkpoint audit command now accepts:

```text
--strategy-mode original
--strategy-mode strategic_trainer
```

The default is `original`. The mode travels through the existing replay chain:

```text
audit run -> rung.run_one -> HeadlessRun -> Gen1Adapter.new_policy -> StrategicPolicy
```

No second replay framework or emulator path was added. Gen II callers and existing ladder callers keep
their default behavior. The Strategic Trainer catch path remains Red-only because the policy selects the
enhanced path only when the attached collection version is `red`.

## Private input verification

The recursive private-input inspection found the validated ROM in the extracted `assets/roms` bundles:

```text
C:\Users\todd\PokeSim-Private\baseline\assets\roms\...\rom.gb
```

The same ROM was also present in the baseline and champion backup trees. Each copy was 1 MiB and had:

```text
SHA-1 ea9bcae617fdf159b045185467ae58b2e4a48b9a
```

This matches the SHA-1 recorded in the prior baseline reports. The earliest selected checkpoint was the
private `auto-v1-1795973995921608812.state` checkpoint. Its metadata identifies frame `576505`, the same
ROM SHA-1, and state SHA-256:

```text
7efe55736ef430a872919793410d625273425c92901edcc597aa37f821e55bf8
```

ROMs, states, and metadata were read only. Replay JSON outputs were written to an external temporary
directory and are not tracked.

## Paired replay matrix

Both modes used the same ROM, checkpoint, seed `7`, `--reseed-goals`, and 18,000 requested frames.

| Checkpoint | Mode | Frames | Elapsed seconds | Errors | Recoveries | Encounters | Duplicate encounters | Captures | Ball consumption |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Earliest autosave | Original | 18,005 | 19.158 | 0 | 0 | 10 | 10 | 0 | 1 |
| Earliest autosave | Strategic Trainer | 18,004 | 19.186 | 0 | 0 | 11 | 11 | 0 | 0 |
| Before-stall | Original | 18,019 | not recorded | 0 | 1 | 0 | 0 | 0 | 0 |
| Before-stall | Strategic Trainer | 18,019 | not recorded | 0 | 1 | 0 | 0 | 0 | 0 |

The earliest checkpoint reached the same final party levels and ownership count in both modes. The
strategic run avoided one ball expenditure. The encounter sequence diverged after the first avoided
capture opportunity, so the later encounter count is not a one-for-one sequence comparison.

The before-stall checkpoint had no wild encounters within the bounded window. Its Original and Strategic
Trainer results were identical in frames, goals, party levels, recovery count, and ownership. Elapsed
time was not recorded for that earlier pair. This is an Original equivalence result for that checkpoint,
not evidence of a strategic catch improvement.

## Decision evidence

The earliest Strategic Trainer replay recorded 10 duplicate decisions. All were rejected. Eight were
rejected because the existing PC worth oracle returned false. Two had a true PC worth result but zero
measurable marginal benefit and were rejected by the duplicate gate.

No new species, story-required capture, HM carrier, shiny encounter, legendary encounter, repeat target,
or Safari encounter occurred in these bounded runs. No such exception was altered or claimed as tested.

## Runtime verification

Focused replay-mode and catch-path tests passed. They verify CLI defaulting, explicit mode selection,
policy-factory activation, adapter propagation, old callers without a mode, and the existing duplicate
and exception behavior.

The replay result includes read-only fields for encounter records, capture records, capture decisions,
ball consumption, starting ownership, ending ownership, and selected strategy mode. Existing goal,
progress, recovery, and party-level reporting remains present.

## Remaining limitations

- The available early checkpoint demonstrated duplicate opportunities but no successful capture, so the
  result measures avoided ball use and decision explanations, not party improvement.
- No suitable private checkpoint produced a Strategic Trainer accepted duplicate in the bounded window.
- No full adventure comparison was run.
- No private inputs were modified, and no ROM or checkpoint was added to Git.
