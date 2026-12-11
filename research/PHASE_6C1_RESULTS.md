# Phase 6C.1 Results

## Correctness fixes

- Original mode no longer receives the Strategic Trainer withdrawal validator.
  Its existing deposit and withdraw sequence remains active.
- Strategic Trainer deposits the evaluator-selected party index instead of
  choosing a replacement through `reserve_to_deposit`.
- Cross-box candidates use the existing change-box path before withdrawal.
- Incoming species, identity, and storage slot are checked before acting.
- Live party rows now include starter evolution-family protection, unique HM
  protection independent of remaining PP, owner and PC-worth protection, and
  current PC-rated status.
- The transaction is revalidated before deposit and withdrawal. After deposit,
  the expected outgoing identity must be present in storage. Completion checks
  the exact incoming slot and identity.
- Interrupted, rejected, failed, completed, and restored swap state clears or
  records through the existing policy recovery path.
- Policy reset now preserves `strategy_mode`.

## Validation

Focused Phase 6 tests and related PC upgrade tests passed: **78 passed, 1
skipped**. Ruff, compilation, and `git diff --check` passed.

Additional tests cover Original-mode withdrawal, exact outgoing deposit,
duplicate species slots, cross-box changes, changed identities, stale
revalidation, protected outgoing Pokemon, no-PP HM protection, and reset mode
preservation.

## Remaining limitations

Comparative gameplay replays and full emulator transaction traces remain
deferred to Phase 6D. No new gameplay behavior or swap planner was added.
