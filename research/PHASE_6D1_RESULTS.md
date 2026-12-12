# Phase 6D.1 targeted emulator transaction validation

Date: 2026-12-12. Reviewed `AGENTS.md` and commit `b57cce3d9a4b12b7dec10ec6a0e5301990147f53`. Existing Phase 6 implementation is unchanged. This is an instrumented validation, with no policy or performance optimization.

The target transaction succeeds in both modes. Strategic also completes a beneficial Cubone-for-Machop swap. However, Strategic fails the overall continued-gameplay and final transaction-clearing checks: it repeatedly targets Spearow in a nearly full box, remains inside the Pokemon Center, and finishes with that third transaction pending. Original leaves the center and continues gameplay. This validation therefore does not establish a fully working end-to-end Strategic replacement loop.

## Isolation and enforced limits

All emulator work used the local Windows headless emulator and the private backup ROM and checkpoint. No connection was made to `localhost:8930`, the Ubuntu adventure, its database, or its Docker volume. No dependencies, Docker settings, original private inputs, training, planner or emulator code were changed. No commit or push was made.

The previously approved native Windows exception was applied with stronger enforcement than the earlier Phase 6D helper. A Windows Job Object was configured and queried before starting each worker. The worker was created suspended, assigned to the job, and verified as a member before its thread resumed. Limits were:

- Aggregate job committed memory: 9,999,998,976 bytes, the 10 GB decimal ceiling rounded down to a page boundary.
- CPU affinity mask 3, two logical CPUs, below the approved maximum of 12.
- BelowNormal process priority, enforced through the job.
- One heavy job at a time through a nonblocking Windows file lock.
- A 600-second wall timeout for each replay, with whole-job termination on timeout and kill-on-close protection.

The resource-only probe passed before any emulator was loaded. Every completed job has a separate limits record and resource record. The memory setting is a hard job commit limit, not periodic working-set monitoring. See Microsoft's [extended job limit documentation](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information) and [basic job limit documentation](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_limit_information).

## Checkpoint provenance

Source checkpoint:

`C:\Users\todd\PokeSim-Private\baseline\pokesim-88761b33bc3f42aabf82369b7accfd80\adventures\3b0990e3a5034a598582463c6c4d2cc3\states\auto-v1-1795992733396005423.state`

Source SHA-256: `fd8b34129a4784a7a03b07d6548b9b7aca705e11346d64c32d231b83ab1a6a1a`.

Source metadata SHA-256: `0fc8c66c42e2fe386925cced73acd73ee10e477b9db0115fb1e5bef4d19e05e5`.

Source location: CeruleanCity, map 3, [25, 25], frame 1,665,828. This is the story checkpoint identified in [PARTY_SELECTION_RESULTS.md](PARTY_SELECTION_RESULTS.md).

Derived checkpoint:

`C:\Users\todd\AppData\Local\Temp\pokesim-phase6d1\cerulean-center-derived.state`

Derived SHA-256: `7743f88322aaf7a9a13ca38adec762b9f6e6f7ab0db75e6603ecdc0009c4a0fb`.

Derived metadata SHA-256: `b63dd1417ad0e8a19feffc1373eafe7cab37a27b89d5ebf661414d6c7c4c4e88`.

Derived location: CeruleanPokecenter, map 64, [3, 7], frame 1,666,424. It has no active battle, textbox or start menu. The center has the width required by the existing PC-access condition.

ROM SHA-1: `ea9bcae617fdf159b045185467ae58b2e4a48b9a`.

Navigation used only existing button press, tick and button release APIs. The table records held frames followed by released frames. No policy step ran during navigation. The saved policy state was asserted equal to the state loaded before walking. No direct RAM or Pokemon edits were made.

| Input | Held | Released | Resulting map and position |
| --- | ---: | ---: | --- |
| Down | 16 | 8 | 3 [25, 26] |
| Left | 96 | 8 | 3 [20, 26] |
| Left | 64 | 8 | 3 [15, 26] |
| Up | 96 | 8 | 3 [15, 26], blocked |
| Right | 8 | 16 | 3 [16, 26] |
| Up | 96 | 16 | 3 [16, 20] |
| Right | 40 | 16 | 3 [19, 20] |
| Up | 40 | 60 | 64 [3, 7] |

The 596-frame walk and resulting checkpoint were saved outside the repository. Navigation finished with exit code 0 and peak job memory 92,741,632 bytes.

## Paired replay method

Both modes use the same derived checkpoint, ROM, seed 7 and requested budget of 18,000 frames. They run sequentially through the existing audit `run_one` entry point with zero lead-in, no randomizer and Fair wild DVs off. The existing policy RNG is seeded identically. Goal reseeding is disabled because it writes cartridge RNG memory, which this task prohibits. This differs from the earlier Phase 6D replay configuration and matters when comparing historical timing.

Instrumentation records canonical party identities, read-only evaluator inputs on party changes, existing audit events, process CPU time, wall time and a CPU-time cProfile. It does not alter recommendations or stop the replay early. Existing action batches may overshoot the frame budget.

Private evidence and derived artifacts are retained under `C:\Users\todd\AppData\Local\Temp\pokesim-phase6d1`. The paired audit files are `derived-original.json` and `derived-strategic.json`. Team observations, profiles, logs and resource records use the same prefixes.

## Observed transfers and exact individuals

Both modes deposit Paras at frame 1,667,324 and withdraw Haunter at frame 1,667,692. Strategic records completion at frame 1,667,902, after confirming Haunter in the party and the selected storage slot no longer holding it. Its selection and both revalidations report the expected 78.0 benefit.

| Individual | Canonical identity | Original final party | Strategic final party |
| --- | --- | --- | --- |
| Beedrill L44 | `37332a76100a97f465567045-13` | Yes | Yes |
| Charmeleon L34 | `83c58d77b00d296a10dd4820-4` | Yes | Yes |
| Pidgey L15 | `75700c1466db1400c6021d6f-16` | Yes | Yes |
| Paras L11 | `6f766a9daf33b75ad66e491f-46` | Deposited | Deposited |
| Oddish L16 | `f01f6e9483789ad45b9d4ee7-43` | Yes | Yes |
| Machop L17 | `fd1e3653e0b54b5c186634d4-66` | Yes | Deposited |
| Haunter L26 | `a689dd21863f0e378e15bcc1-92` | Withdrawn | Withdrawn |
| Cubone L22 | `bc02b8f0cb416d505170ce2b-104` | No | Withdrawn |

Strategic independently selects Cubone at frame 1,667,938, accepts the transaction at 1,667,956, deposits Machop at 1,668,506, withdraws Cubone at 1,668,860 and records completion at 1,669,026. This second deposit follows a new recommendation after the first completion. It is not an accidental repeat of the Paras deposit. The initial second-swap prediction is 14.9, with 15.0 at post-deposit revalidation.

Charmeleon's exact identity, starter protection and sole Cut role remain intact through every recorded party transition and at replay end. The required `fighter` role remains present. No release or third deposit occurs. Neither successful swap needs transaction recovery.

| Audit result | Original | Strategic Trainer |
| --- | ---: | ---: |
| Actual frames | 18,027 | 18,002 |
| Errors | 0 | 0 |
| Policy recoveries | 1 | 10 |
| Selection evaluations | 0 | 13 |
| Revalidation evaluations | 0 | 4 |
| Accepted evaluated recommendations | 0 | 17 |
| Rejected evaluated recommendations | 0 | 0 |
| Transaction acceptance events | 0 | 12 |
| Confirmed deposits | 1 | 2 |
| Confirmed withdrawals | 1 | 2 |
| Strategic completion events | 0 | 2 |
| Transaction recovery events | 0 | 0 |
| Wild encounters | 1 | 0 |
| Captures | 0 | 0 |

Original uses the legacy replacement path, so it has no strategic evaluation or completion events. Its successful transfer and cleared pending fields are independently observed. Recommendation evaluations and committed acceptance events count different stages and must not be added together. Policy recovery counts are general progress recovery, not evidence that an outgoing Pokemon was recovered from storage.

Strategic eligibility telemetry records 167 `pending_transaction` skips. Original records 455 `mode`, 17 `pending_transaction` and 422 `pc_access` skips. Multiple conditions can block one evaluation check.

## Realized team benefit

The existing team score is the sum of battle effectiveness, 10 per covered role, 8 per offensive coverage type, 15 per capable fighter, and total matchup readiness divided by 20. Scores below use decoded actual party records merged by canonical identity. They are evaluator scores, not measured battle win rates.

| Actual roster | Score | Gain from starting team |
| --- | ---: | ---: |
| Starting six | 514.75 | 0 |
| After Paras to Haunter, both modes | 593.65 | 78.90 |
| After Machop to Cubone, Strategic | 608.80 | 94.05 |
| Final Original snapshot | 593.75 | 79.00 |
| Final Strategic snapshot | 609.10 | 94.35 |

The target's realized 78.90 consists of 60 battle-effectiveness points, 10 for the new Ghost role, 8 for Ghost offensive coverage and 0.90 readiness. The stored Haunter has no matchup-readiness value, whereas its actual party evaluation yields 18, explaining the 0.90 difference from the 78.0 prediction. No starting role is lost in this first swap.

The first membership-change observations are taken during cartridge withdrawal processing. Cubone's decoded status subsequently changes from 8 to 0 and its readiness rises from 5 to 11, adding 0.30 to the final Strategic score. Strategic's settled team therefore improves by 94.35 from the initial team. Its final team has the ground role and coverage in place of the fighting type role. The required fighter role and Cut remain covered.

Original retains the first improved roster through the end, but Haunter has fainted during continued gameplay. Its readiness falls from 18 to 0 while Beedrill's evaluated effectiveness rises by 1, yielding a final net score gain of 79.00. This is an explicit limit on interpreting evaluator improvement as a healthy or battle-proven team. Strategic retains its second improved roster, but its unresolved third transaction prevents a successful overall result.

Unprofiled controls use the same checkpoint, seed and full 18,000-frame budget. Their final evaluations use the retained final decoded snapshots. Automated comparisons confirm exact equality with each profiled run's actual frame count, goal frames, complete party audit, encounters, captures, errors and policy recoveries. Profiling and observer calls did not change those outcomes.

## Continued gameplay and pending work

Original leaves the center, visits multiple outdoor maps, and records a wild encounter at frame 1,679,963. Its final pending transaction has null species, storage slot and both identities, with `recovery_required=false`.

Strategic records all 609 post-step observations on map 64. Its goal frames are 60 boot, 14,204 party_upgrade and 3,738 party_box. After the two completed swaps, it repeatedly evaluates Spearow L15, identity `ad2bbe2be048a52dd19fd8a7-21`, in internal storage slot `[0, 1]` for Pidgey L15, identity `75700c1466db1400c6021d6f-16`, at predicted benefit 8.95. The final pending transaction still names these identities and slot, with `recovery_required=false`. This third replacement never deposits or withdraws a Pokemon.

The target and second transactions clear successfully. The final pending state belongs to a distinct third transaction. No emulator transaction-recovery path was forced by editing inputs or policy state. The controlled recovery regression test is the separate evidence for exact outgoing restoration and no subsequent unintended deposit.

The unprofiled transition trace confirms the cause of the follow-on stall:

| Frame | Active internal box | Goal | Relevant state |
| ---: | ---: | --- | --- |
| 1,670,038 | 1 | party_upgrade | Spearow transaction accepted for box 0 |
| 1,671,100 | 0 | party_upgrade | Box 0 has 19 members, `switch_box=2` |
| 1,671,248 | 0 | party_box | Replacement fields cleared by the box-switch goal |
| 1,671,512 | 2 | party_box | Switched to empty box 2 |
| 1,671,690 | 2 | party_upgrade | Same Spearow transaction accepted again |

This cycle repeats. Internal box numbers are zero-based. Selection checks the currently active box's space in `strategic.py:1065-1085`. After entering the candidate's nearly full box, `Snapshot.switch_box` in `ram.py:216-227` requests a box with more room. The `party_box` offer at `strategic.py:722-730` commits `_end_swap`, and the next eligible selection chooses the same candidate again. The successful target swap needs no rule change, but continued play after later selection is blocked by this existing replacement and box-switch interaction. It is not a failed outgoing recovery. Eligibility, arbitration and policy decisions were left unchanged as requested.

Final positions are Route 12, map 22 [45, 8], frame 1,684,451 for Original, and CeruleanPokecenter, map 64 [11, 3], frame 1,684,426 for Strategic.

## Slowdown investigation

The prior report measured 392.132 wall seconds for Strategic and 55.307 for Original, a 7.09x ratio. It did not retain per-run CPU profiles or CPU totals. That historical cause cannot be established retrospectively from elapsed time alone. No optimization was attempted.

A second profiled pair uses the unmodified source city checkpoint with the same seed 7 and 18,000-frame budget in both modes. It disables goal reseeding to comply with the no-RAM-edit constraint. This controls the checkpoint and workload between the new modes, but is not an exact reproduction of the earlier goal-reseeded run. Both new source runs complete 18,020 frames without an error or a replacement. The profile uses process CPU time, with wall and total process CPU measured separately.

| Checkpoint | Mode | Wall seconds | Process CPU seconds | Peak job committed bytes |
| --- | --- | ---: | ---: | ---: |
| Source city | Original | 242.082 | 108.781 | 103,968,768 |
| Source city | Strategic | 242.747 | 108.672 | 102,436,864 |
| Derived center | Original | 287.513 | 132.781 | 108,023,808 |
| Derived center | Strategic | 171.957 | 62.016 | 103,743,488 |

The new source ratio is 1.003x wall and 0.999x CPU, not 7.1x. Each source run calls the existing shopping plan 351 times and `item_for` 77,925 times. Shopping accounts for 74.469 CPU seconds in Original and 74.391 in Strategic, about 68% of process CPU. Its repeated inventory-fit, supply-room and sale/ledger calculations dominate both profiles. This is the measured common CPU cost, not evidence of a Strategic-only regression.

The source pair also matches actual frame count, goal frames, party levels, encounters, captures, errors and recoveries. Neither mode evaluates a replacement at the source checkpoint. Its two replacement-input calls per mode are read-only observer calls. Strategic's extra 834 `details()` calls cost only 0.469 cumulative CPU seconds. Party audit observation costs 4.703 CPU seconds for Original and 4.516 for Strategic. These measurements do not support attributing a 7.1x ratio to replacement evaluation or audit telemetry.

The center pair is unsuitable for comparing mode throughput because the policies do different work. Original travels while Strategic cycles between PC goals. Their shopping-plan counts are 455 and 179, consuming 97.516 and 37.844 CPU seconds respectively. Strategic's 22 replacement-input evaluations, including five read-only observer calls, consume 3.578 cumulative CPU seconds.

Wall time exceeds process CPU substantially in all four runs. That difference includes time off CPU, such as scheduling and waiting, and cannot be charged to a policy function. It is consistent with substantial environmental timing variation, but does not prove which external factor produced the old 7.1x ratio. Deterministic cProfile instrumentation also has substantial overhead, so these absolute timings are not production throughput benchmarks. The profile identifies where current CPU work goes and does not reproduce the reported mode-specific slowdown.

The center controls without cProfile take 59.790 wall / 26.203 CPU seconds for Original and 38.364 wall / 14.406 CPU seconds for Strategic. Their peak job memory is 99,766,272 and 95,232,000 bytes respectively. They reproduce the profiled outcomes exactly, including Strategic's stall. Their faster timing is due to removing diagnostic profiling, not a code optimization or better Strategic progress.

## Validation and retained evidence

All successful emulator runs and checks finish within the hard memory, CPU and timeout limits. No timeout or memory-limit termination occurs. One initial diagnostic helper invocation fails on import order before loading an emulator. The helper is corrected to import the evaluator after the normal runtime initialization. The failure log and resource record are retained as `diagnostic-import-failure.*`. Application source is unchanged.

Focused checks run sequentially in a separate bounded job:

- `pytest -n 0 -q tests/test_team_evaluation.py tests/test_phase6_party_selection.py tests/test_party_audit.py tests/test_replay_audit_rows.py tests/test_replay_audit_reseed.py`: **82 passed, 4 skipped**.
- Ruff checks on the relevant evaluator, policy, storage, replay, test and diagnostic helper files: passed.
- Python compilation of those files: passed.
- Evidence assertions covering exact transfers, final rosters, starter and Cut protection, required roles, checkpoint hashes, paired outcome equality and enforced resource settings: passed.
- `git diff --check`: passed. The new report is also checked separately because it is untracked.

The recovery regression `test_rejected_postdeposit_incoming_forces_exact_outgoing_recovery` passes. It verifies that the recovered outgoing individual can return at a new party index, clears the pending transaction, and prevents a subsequent deposit. That remains controlled test evidence. No recovery failure was induced in these private emulator runs.

The checks job peaks at 115,089,408 committed bytes and exits 0. Existing Phase 6 source, tests and prior reports remain unchanged. The only new tracked-scope file is this report.

Evidence directory: `C:\Users\todd\AppData\Local\Temp\pokesim-phase6d1`.

- `navigation-trace.json`, `navigation-status.json`, `navigation.png`, and the derived state and metadata preserve navigation provenance.
- `derived-original.*`, `derived-strategic.*` and their `-teams`, `-profile` and `-metrics` files contain the primary paired evidence.
- `source-original.*`, `source-strategic.*` and `profile-summary.json` contain the matched source profiles and function costs.
- `derived-original-unprofiled.*`, `derived-strategic-unprofiled.*` and their `-trace.json` files contain final snapshots, scores and box-transition evidence.
- Each run's `.limits.json` and `.resource.json` records queried enforcement, assignment before resume, exit status and peak committed memory.
- `checks.json`, individual check logs and `evidence-verification.json` record the completed checks. The latter rehashes both checkpoints and metadata after validation.
- Diagnostic Python helpers are retained in ignored `scratchpad/phase6d1` and copied into the evidence directory. `artifact-sha256.json` records the retained evidence hashes.

To reproduce on this Windows checkout, invoke `bounded.py` with a unique label, timeout `600`, the existing virtualenv Python, then `replay.py MODE LABEL` for the profiled derived run. Append `source` for the source profile. Use `diagnose.py MODE LABEL 18000` for the unprofiled final-state and box trace. Run these sequentially from the checkout root. The helper refuses to launch a worker unless its job limits are verified. Never point these commands at the live service or live data.
