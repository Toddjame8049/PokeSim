# Phase 6C Results

## Scope

Phase 6C connects the Phase 6B advisory recommendation to the existing
`party_upgrade` Goal System V2 errand and `StorageController` PC flow. It does
not add a planner or a second party manager.

## Execution changes

- Red Strategic Trainer mode is the only mode that evaluates and starts a
  replacement.
- Original mode continues to use its previous party-upgrade behavior.
- The selected incoming Pokemon is carried by exact species and `(box,
  position)` storage slot.
- The selected outgoing party index and species are retained through the
  deposit and withdrawal sequence.
- The recommendation is re-evaluated immediately before withdrawal. A changed
  slot, protected outgoing Pokemon, lost required role, or changed best choice
  rejects the withdrawal and exits the PC menu through the existing path.
- Accepted, rejected, completed, and failed decisions are recorded with the
  selected identities, slot, benefit, and explanation.
- Existing shortcut failure handling and goal monitoring remain responsible for
  interrupted PC operations.

## Focused validation

Tests cover exact identity-specific withdrawal, duplicate species in different
slots, changed storage slots, protected outgoing Pokemon, stale replacement
rejection, and Original-mode evaluator equivalence.

## Limitations

No comparative gameplay replay was run. Phase 6D will validate completed swaps,
PC visits, interruptions, recoveries, and progression against Original mode.
The decision log is currently held on the policy instance and is not persisted
as a new save payload.
