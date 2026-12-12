# Phase 6C.2 Results

## Scope

Reviewed commit `d56a0fc` and preserved the existing Phase 6C.1 and Phase 6C.2 changes. The final correction is limited to replacement evaluation consistency and transaction recovery.

## Corrections

- Initial selection and revalidation now call the same real-state evaluation input builder.
- Live evaluator results are matched to reconstructed party and storage rows by canonical individual identity, never by positional zip alignment.
- A post-deposit rejection marks recovery as required even when the incoming Pokemon remains in storage.
- The StorageController then selects the exact deposited outgoing identity before reconsidering the incoming candidate.
- Original mode and existing starter, HM, owner, project, and release protections remain intact.

## Regression coverage

The focused integration tests cover the successful six-member replacement, middle-slot deposit, cross-box withdrawal, same-species identity mismatch, exact completion identity, Original-mode behavior, recovery without incoming validation, identity-based evaluator merging, and post-deposit rejection with the incoming still stored.

## Private asset verification

The confirmed directories were searched recursively read-only:

- `C:\Users\todd\PokeSim-Private\baseline` contained 1,069 files.
- `C:\Users\todd\PokeSim-Private\baseline-champion` contained 894 files.
- Verified Red ROM SHA-1: `ea9bcae617fdf159b045185467ae58b2e4a48b9a`.
- Selected checkpoint: `baseline\adventures\3b0990e3a5034a598582463c6c4d2cc3\states\auto-v1-1795973995921608812.state`.
- Checkpoint frame: `576505`.
- Checkpoint SHA-256: `7efe55736ef430a872919793410d625273425c92901edcc597aa37f821e55bf8`.

The named PC-access checkpoint was `baseline\adventures\3b0990e3a5034a598582463c6c4d2cc3\states\before-stall.state`.
Its verified metadata reports Vermilion City, a full six-member party, active box 2, and 21 stored Pokemon across boxes 1 and 2. Available storage candidates were Drowzee L9, Spearow L15, Ekans L15, Mankey L12, Oddish L12, Weedle L7, Abra L10, Oddish L12, Geodude L9, Magikarp L5, Clefairy L9, Zubat L10, Geodude L8, Zubat L8, Kakuna L6, Pidgey L3, Rattata L3, Rattata L2, Rattata L4, Ekans L12, and Pidgey L6.

## Bounded diagnostic replay

The existing replay infrastructure ran the Strategic Trainer mode from the verified PC-access checkpoint for 18,000 requested frames with seed 7 and reseeded goals.

| Result | Value |
| --- | ---: |
| Frames | 18,019 |
| Errors | 0 |
| Policy recoveries | 1 |
| Encounters | 0 |
| Captures | 0 |
| Starting owned | 18 |
| Ending owned | 18 |
| Deposits | 0 |
| Withdrawals | 0 |
| Accepted replacements | 0 |
| Rejected replacements | 0 |
| Final party change | None |

No replacement occurred. The checkpoint had no suitable accepted replacement decision in the bounded window. The run remained in Vermilion City, made no PC transaction, and completed without replay errors. The earlier verified early checkpoint replay also recorded no accepted replacement and rejected duplicate opportunities through existing PC-worth or zero-benefit protections.

## Validation

- Focused matrix: `101 passed, 2 skipped`.
- Ruff passed for the changed policy and test files.
- Compilation passed for `pokesim` and the focused test module.
- `git diff --check` passed.
- Replay output was written only to external Temp files.
- No private ROM, state, metadata, planner, emulator, dependency, Docker, or input file was modified or copied into Git.
- No commit or push was made.
