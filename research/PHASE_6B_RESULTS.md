# Phase 6B Results

## Scope

Phase 6B adds a deterministic, read-only party replacement evaluator for Red
Strategic Trainer mode. It reuses `evaluate_team` and the existing PC status
signals. Swap execution, goals, and storage mutation remain unchanged.

## Decision model

Each available storage entry is evaluated by identity and `(box, position)`
slot against every party slot. The resulting complete team is scored using
battle effectiveness, role and offensive coverage, capable-fighter count, and
upcoming matchup readiness. Training investment and PC score contribute to the
estimated replacement cost. Starter, HM, required-role, protected-storage,
and owner-preference checks can veto a swap. A swap is accepted only when its
net team score exceeds the meaningful-improvement threshold.

The result records incoming and outgoing identities, the incoming storage slot,
roles gained and lost, protection checks, estimated cost, and an acceptance or
retention reason. Unknown effectiveness is neutral and never positive evidence.

## Validation

Focused tests cover stronger and weaker stored duplicates, unknown
effectiveness, multiple copies, concrete storage slots, starter and HM
protection, protected storage, insufficient improvement, and Original mode.

## Limitations

The evaluator is advisory only. It does not create or execute `party_upgrade`
goals, visit the PC, or perform a swap. Replay validation and a demonstrated
in-game beneficial replacement remain pending for the next phase.
