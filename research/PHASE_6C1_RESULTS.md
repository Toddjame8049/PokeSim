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
- Policy reset now preserves `strategy_mode`.

## Validation

The new integration coverage adds 8 transaction tests. Focused Phase 6 tests
and related PC tests passed: **66 passed, 1 skipped**. Compilation and
`git diff --check` passed. Ruff could not run because `uv`, the project Ruff
module, and a system Ruff executable are unavailable in this environment.

Additional tests cover Original-mode withdrawal, exact outgoing deposit,
duplicate species slots, cross-box changes, changed identities, stale
revalidation, protected outgoing Pokemon, no-PP HM protection, and reset mode
preservation.

The requested baseline rerun could not be executed because Git could not create
the temporary detached worktree under the repository's `.git/worktrees`
directory. The focused post-fix run above is the available executable evidence.

## Remaining limitations

Comparative gameplay replays and full emulator transaction traces remain
deferred to Phase 6D. No new gameplay behavior or swap planner was added.
