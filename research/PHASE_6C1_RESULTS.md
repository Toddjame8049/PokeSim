# Phase 6C.1 Results

## Correctness fixes

- Original mode no longer receives the Strategic Trainer withdrawal validator.
  Its existing deposit and withdraw sequence remains active.
- Strategic Trainer deposits the evaluator-selected party index instead of
  choosing a replacement through `reserve_to_deposit`.
- Cross-box candidates use the existing change-box path before withdrawal.
- Incoming species, canonical individual identity, and storage slot are checked before acting.
- Party and storage rows use the existing canonical individual identity helper,
  with the legacy tuple only for incomplete records.
- Owner locks are matched by individual identity, not species.
- Live party rows now include starter evolution-family protection, unique HM
  protection independent of remaining PP, owner and PC-worth protection, and
  current PC-rated status.
- The transaction is revalidated before deposit and withdrawal. The expected
  outgoing identity must be present in storage after deposit even when its old
  party slot was in the middle of the party. Completion checks the exact
  incoming identity. If the incoming withdrawal is unavailable after deposit,
  the controller can withdraw the deposited outgoing member from its current
  active-box slot.
- Pre-deposit validation now checks the outgoing member in the party and the
  incoming member in its intended slot. Post-deposit validation reconstructs
  the original party at the recorded middle slot for re-evaluation.
- Original mode retains its existing shortcut identity tuple and does not use
  the Strategic Trainer validator.
- Policy reset now preserves `strategy_mode`.

## Validation

The new integration coverage adds 14 transaction tests. Focused Phase 6 tests
and related PC tests passed: **72 passed, 1 skipped**. Ruff passed with the
cached Ruff executable. Compilation and `git diff --check` passed.

Additional tests cover Original-mode withdrawal, exact outgoing deposit,
duplicate species slots, cross-box changes, changed identities, stale
revalidation, protected outgoing Pokemon, no-PP HM protection, and reset mode
preservation.

The real validator regression failed before the fix with `request is None`
instead of `('deposit', 2)`, demonstrating that pre-deposit validation required
the outgoing member to already be in storage. The same test passed after the
lifecycle correction. The requested `uv.exe` was found at
`C:\Users\todd\.local\bin\uv.exe`, but `uv run` could not acquire its cache
lock due Windows access denial. The cached Ruff executable ran successfully.

## Remaining limitations

Comparative gameplay replays and full emulator transaction traces remain
deferred to Phase 6D. No new gameplay behavior or swap planner was added.
