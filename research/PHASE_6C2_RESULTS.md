# Phase 6C.2 Results

## Scope

Reviewed commit `bc8f0af` and preserved the Phase 6C.1 changes. The correction is limited to replacement transaction lifecycle state and the existing Phase 4B evaluation adapter.

## Corrections

- Pending strategic replacements remain active while the deposited outgoing individual is still recoverable after a failed withdrawal.
- The outgoing individual is checked at its recorded party index immediately before deposit.
- Incoming completion uses the intended canonical individual identity and storage slot.
- Revalidation uses the existing snapshot evaluator, current upcoming opponent data when available, readiness, moveset-derived mechanics, coverage, training values, and existing party protections.
- PC release protection is recorded as `release_protected` and is not treated as withdrawal ineligibility. Explicit owner, starter, HM, and project protections remain eligibility protections.
- Recovery selection continues to prefer the intended incoming identity and only falls back to the exact deposited outgoing identity.
- Original-mode shortcut identity behavior remains unchanged.

## Integration evidence

The real `StrategicPolicy` and real `StorageController` transaction tests cover:

- Full six-member strategic replacement
- Middle-party-slot deposit
- Cross-box withdrawal request
- Same-species identity mismatch
- Exact incoming identity completion
- Owner-locked outgoing selection
- Failed withdrawal and exact outgoing recovery
- Intended incoming preference over recovery candidates
- Original-mode deposit and withdrawal
- Exact outgoing identity at the recorded party index
- Pending replacement retention during recovery

The real replacement validator is attached for the successful strategic transaction regression. No validator bypass is used by that test.

## Validation commands and results

- Focused tests: `99 passed, 2 skipped`
- Command: `.venv\\Scripts\\python.exe -m pytest -n 0 -q tests\\test_phase6_party_selection.py tests\\test_box_switch.py tests\\test_box_capacity.py tests\\test_scenarios.py`
- Ruff: passed with the installed Ruff executable
- Compilation: `python -m compileall -q pokesim tests\\test_phase6_party_selection.py` passed
- Diff check: `git diff --check` passed
- The requested `C:\\Users\\todd\\.local\\bin\\uv.exe` was located. `uv run` remained unavailable because uv could not acquire its Windows cache lock, so the focused commands used the existing project virtual environment.

## Diagnostic replay status

The bounded search found cartridge save files at the Desktop, including `Pokemon - Red Version (USA, Europe).sav`. No PokeSim private checkpoint, scenario manifest, replay input, or state directory with PC-access metadata was available through the configured workspace or environment variables. Running a replay against the cartridge save alone would not provide the required PokeSim policy state and would risk changing private input handling, so no diagnostic replay was fabricated or run.

The available replay evidence is therefore the focused real policy/controller integration matrix above. No private inputs, emulator code, planner behavior, dependencies, Docker files, commits, or pushes were changed.
