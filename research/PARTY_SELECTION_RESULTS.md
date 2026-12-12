# Party selection validation results

## What the evidence establishes

Real decoded evaluations merge by canonical identity. Controlled integration tests demonstrate exact outgoing recovery, transaction clearing and no repeated deposit from the pending transaction. Both completed replay pairs demonstrate continued gameplay without a PC replacement. They do not prove actual team improvement or successful live replacement completion.

## Paired replay method

Each pair uses the same unmodified checkpoint, ROM, seed 7, requested budget of 18,000 frames, no lead-in, no randomizer, Fair wild DVs off, and goal reseeding on. Both modes use this checkout. Existing decision batches can overshoot the requested budget slightly. Different encounter totals are possible after modes choose different actions despite the identical seed.

The existing entry point is `python -m pokesim.replay audit run ROM STATE 18000 OUT --seed 7 --reseed-goals --strategy-mode MODE`. Run Original and Strategic Trainer sequentially under the approved resource limits. The ROM is the verified Red asset described in PHASE_6D_RESULTS.md.

## Champion city opportunity

Checkpoint: `C:\Users\todd\PokeSim-Private\baseline-champion\pokesim-c3c84cf7773f4fc9acc40fcf57d55733\adventures\3b0990e3a5034a598582463c6c4d2cc3\states\auto-v1-1796067346101164230.state`

SHA-256: `c1b900779fb97b43eac69f19fd879bb0f5b23710827e5813148aad18dd9bc44f`

Decoded frame 6075428, CeruleanCity at [19, 18]. Offline predicted team benefit: 283.9.

Incoming: Rhydon L52, identity `0332907e72e21990dc3fd491-111`, storage slot `[5, 3]`.

Outgoing: Hitmonchan L30, identity `7299faadee188de910591ebe-106`.

Predicted roles gained: type:ground, type:rock. Predicted roles lost: type:fighting.

| Mode | Frames | Errors | Policy recoveries | Encounters | Captures | Replacement evaluations | Deposits | Withdrawals |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| original | 18011 | 0 | 0 | 8 | 0 | 0 | 0 | 0 |
| strategic_trainer | 18006 | 0 | 0 | 11 | 0 | 0 | 0 | 0 |

| Initial member | Canonical identity | Protected starter | Sole HM protection |
| --- | --- | --- | --- |
| Snorlax L84 | `158482f2a0aa731df5377f36-143` | False | True |
| Charizard L53 | `83c58d77b00d296a10dd4820-4` | True | True |
| Beedrill L59 | `37332a76100a97f465567045-13` | False | False |
| Weezing L47 | `47d8ef32788218fd693e1fbb-109` | False | False |
| Fearow L45 | `17cb89a6955daae0e01b7d46-21` | False | True |
| Hitmonchan L30 | `7299faadee188de910591ebe-106` | False | False |

Strategic eligibility skips: `{'goal_owns_party': 358, 'pc_access': 358}`. These count policy checks, not frames, and multiple conditions may block one check.

Observed goal frames: `{'boot': 60, 'restock': 1716, 'collect_hunt completion Electrode': 16230}`.

Pending transaction at end: `{'species': None, 'storage_slot': None, 'incoming_identity': None, 'outgoing_identity': None, 'recovery_required': False}`.

No recommendation was evaluated or committed during this replay. No deposit, withdrawal or recovery was observed. All six canonical party identities were preserved. Starter and HM carriers remained in the party. This is preservation evidence, not a completed-swap protection test.

## Story city opportunity

Checkpoint: `C:\Users\todd\PokeSim-Private\baseline\pokesim-88761b33bc3f42aabf82369b7accfd80\adventures\3b0990e3a5034a598582463c6c4d2cc3\states\auto-v1-1795992733396005423.state`

SHA-256: `fd8b34129a4784a7a03b07d6548b9b7aca705e11346d64c32d231b83ab1a6a1a`

Decoded frame 1665828, CeruleanCity at [25, 25]. Offline predicted team benefit: 78.0.

Incoming: Haunter L26, identity `a689dd21863f0e378e15bcc1-92`, storage slot `[1, 1]`.

Outgoing: Paras L11, identity `6f766a9daf33b75ad66e491f-46`.

Predicted roles gained: type:ghost. Predicted roles lost: none.

| Mode | Frames | Errors | Policy recoveries | Encounters | Captures | Replacement evaluations | Deposits | Withdrawals |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| original | 18040 | 0 | 0 | 3 | 0 | 0 | 0 | 0 |
| strategic_trainer | 18040 | 0 | 0 | 3 | 0 | 0 | 0 | 0 |

| Initial member | Canonical identity | Protected starter | Sole HM protection |
| --- | --- | --- | --- |
| Beedrill L44 | `37332a76100a97f465567045-13` | False | False |
| Charmeleon L34 | `83c58d77b00d296a10dd4820-4` | True | True |
| Pidgey L15 | `75700c1466db1400c6021d6f-16` | False | False |
| Paras L11 | `6f766a9daf33b75ad66e491f-46` | False | False |
| Oddish L16 | `f01f6e9483789ad45b9d4ee7-43` | False | False |
| Machop L17 | `fd1e3653e0b54b5c186634d4-66` | False | False |

Strategic eligibility skips: `{'pc_access': 356}`. These count policy checks, not frames, and multiple conditions may block one check.

Observed goal frames: `{'boot': 60, 'snorlax': 16380, 'curiosity': 238, 'train_partner': 172, 'restock': 1190}`.

Pending transaction at end: `{'species': None, 'storage_slot': None, 'incoming_identity': None, 'outgoing_identity': None, 'recovery_required': False}`.

No recommendation was evaluated or committed during this replay. No deposit, withdrawal or recovery was observed. All six canonical party identities were preserved. Starter and HM carriers remained in the party. This is preservation evidence, not a completed-swap protection test.

## Evidence limits

All four replays preserved the six starting canonical identities and every starting HM move. The champion pair retained Cut, Fly, Surf and Strength. The story pair retained Cut. Both modes ended without a pending replacement transaction. No accepted or rejected live replacement recommendation, transaction completion or recovery event occurred because selection eligibility never passed.

No live team improvement is claimed. Offline benefit is a predicted evaluator score, not a measured replacement outcome. Recovery completion is verified by controlled integration tests, not by an induced failure in the private emulator replays. The private checkpoints were not modified to force eligibility.

Use the full 64-checkpoint manifest in PHASE_6D_RESULTS.md when reproducing an inspection. Earlier Phase 6 reports named different checkpoints for their hash and replay sections. This report associates every result with its actual state-file hash.
