# Phase 6D results

## Outcome

Canonical identities now reach real PartyMon and StoredMon evaluations and merge into replacement inputs. Recovery clears the pending transaction after the exact outgoing individual returns, preventing another deposit from that transaction. Existing Phase 6 changes are preserved.

Neither completed comparison executed a replacement. The champion opportunity was blocked by live PC access and party ownership. The story opportunity was blocked only by PC access. These runs do not establish actual team improvement or an emulator-completed replacement. See PARTY_SELECTION_RESULTS.md for the paired outcomes and exact identities.

## Review and implementation

- Reviewed commit `9f7f252de36559e2dbc2619aae9c2cb7ffb8861d` and the repository AGENTS.md. The initial working tree was clean.
- The commit merged evaluations by canonical identity, but the snapshot adapter omitted that identity from decoded records. The adapter now uses the existing trainer ID, DVs and evolution-family identity implementation.
- The recovery fix checks the restored outgoing identity before pending-goal handling and PC revalidation, records recovery, and clears all swap selection fields through the existing reset path.
- The existing audit replay JSON now includes evaluation attempts by phase, eligibility skip counters, accepted and rejected evaluation records, committed swap decisions, confirmed deposits and withdrawals, recovery events, initial and final individuals, pending transaction state, checkpoint SHA-256, seed and requested budget.
- Recommendation records include the exact incoming and outgoing identities, storage slot, estimated whole-team benefit, roles gained and lost, protection checks and rejection reason.
- Transfer telemetry retains the last confirmed location through partial cartridge writes. It does not classify a capture or evolution as a PC transfer.
- Telemetry is opt-in through the replay runner. Normal application play leaves the audit callback unset. No policy eligibility, scoring threshold, planner, emulator or training logic was added.

## Checkpoint inspection

Both requested private directories were searched recursively. There were 64 checkpoint files, comprising 60 distinct SHA-256 hashes. The baseline directory supplied 42 and baseline-champion supplied 22. Every checkpoint decoded successfully with the existing headless runtime. All metadata hashes matched their state files. A subsequent read-only hash pass confirmed that all 64 remained unchanged.

All 384 party records and 3,298 stored records matched the canonical identities in their corresponding evaluations. Every replacement row received battle power, matchup readiness, offensive coverage, roles and training investment. These totals include duplicate checkpoint files.

None of the 64 initial decoded maps was a compatible Pokemon Center. All 64 offline replacement evaluations were positive, with predicted benefits from 17.8 to 287.9. This is an advisory comparison, not evidence that the live policy was eligible to act.

The highest-benefit checkpoints were inside Cerulean Cave. The strongest city checkpoint was selected from Cerulean City at benefit 283.9. A second city checkpoint without an active collection project was selected at benefit 78.0. No checkpoint was edited or moved into a PC by artificial input.

All three available ROM copies have SHA-1 `ea9bcae617fdf159b045185467ae58b2e4a48b9a`.

## Validation and execution constraints

The user explicitly authorized bounded native Windows validation because WSL exposed only Docker Desktop and the required Linux load gate was unavailable. Jobs ran sequentially with background timeout supervision. Final worker priority was verified as BelowNormal and CPU affinity as mask 3, two CPUs. No Linux slice or Docker configuration was changed.

Focused tests cover real record adaptation and merging, exact recovery with the outgoing member appended rather than restored to its former slot, repeated PC steps without another deposit, telemetry decisions, partial cartridge writes, capture and evolution exclusion, audit hashes and existing replay behavior.

- Final focused coverage: 82 passing cases and 4 skips across the matrix and the corrected audit-module rerun. The non-audit-row modules contributed 59 passes and 3 skips. The final audit-row run reported 23 passes and 1 skip. No selected test remains failing.
- The replay fixtures now supply a real temporary checkpoint for hash verification and the battle fields required by the existing encounter telemetry. The skipped cases require optional assets absent from their default test paths. The private replay assets were exercised separately without changing those paths.
- Ruff 0.17.6 passed for all changed Python files.
- Focused compilation and `git diff --check` passed.
- No full suite was run.

The story Strategic Trainer replay took 392.132 wall seconds compared with 55.307 for Original. It was inspected after twice the earlier duration. Its CPU time continued advancing at BelowNormal priority, and it completed before the 600-second timeout. This elapsed-time difference is not presented as a strategy performance measurement.

No new dependencies, private input modifications, Docker changes, commits or pushes were made. Raw local evidence is under ignored `scratchpad/phase6d/`.

## Checkpoint hash manifest

The following hashes were calculated from the exact state-file bytes, not inferred from filenames or earlier reports. Every listed checkpoint was decoded in this phase.

- `D1`: `C:\Users\todd\PokeSim-Private\baseline\adventures\3b0990e3a5034a598582463c6c4d2cc3\states`
- `D2`: `C:\Users\todd\PokeSim-Private\baseline\pokesim-88761b33bc3f42aabf82369b7accfd80\adventures\3b0990e3a5034a598582463c6c4d2cc3\states`
- `D3`: `C:\Users\todd\PokeSim-Private\baseline-champion\pokesim-c3c84cf7773f4fc9acc40fcf57d55733\adventures\3b0990e3a5034a598582463c6c4d2cc3\states`

| Index | Directory | File | Frame | Decoded map | Predicted benefit | SHA-256 |
| ---: | --- | --- | ---: | --- | ---: | --- |
| 0 | D1 | auto-v1-1795973995921608812.state | 576505 | Route24 | 26.95 | `7efe55736ef430a872919793410d625273425c92901edcc597aa37f821e55bf8` |
| 1 | D1 | auto-v1-1795974296085332140.state | 594515 | Route24 | 26.95 | `53394779a01868f7032324d65faa50a679b7bf3bb754fca68d17e69dc3e0bc18` |
| 2 | D1 | auto-v1-1795974596172476514.state | 612520 | Route24 | 25.95 | `9277b51d7d8a602f272be6f7a66fc63995f99d6c3b64549a6df459bf9c4318e5` |
| 3 | D1 | auto-v1-1795974896539830044.state | 630542 | Route24 | 25.95 | `6682158a4c86968976b7dba131c0a1d3a82fd0bc1e36e442f0a7f719b08642da` |
| 4 | D1 | auto-v1-1795975196821944744.state | 648559 | Route24 | 25.95 | `65c15fe128b59d1894f413efca517f2948e22ee029ae36a4958c7576cd93515f` |
| 5 | D1 | auto-v1-1795975497070440843.state | 666574 | Route24 | 25.95 | `b99d63e28c6664e22c029acbdaaa45c92978fd7b97de883dc95c7156a526e4b9` |
| 6 | D1 | auto-v1-1795975797436638720.state | 684596 | Route24 | 25.95 | `f30889c1d1096b4f1720fd3dca0954395e49ba90fadd23f9fc74331bba85aae0` |
| 7 | D1 | auto-v1-1795976097657722094.state | 702609 | CeruleanCity | 25.95 | `e17ab188822117d1fcb96a19932b8c47e32ea44930d10b2546d990e224b6831a` |
| 8 | D1 | auto-v1-1795976398043059750.state | 720632 | Route25 | 26.0 | `e7bf5d6465607725c71ce01f60df00f43909ac803f78e72239287b9bf0ec5fc0` |
| 9 | D1 | auto-v1-1795976698300776467.state | 738648 | Route25 | 26.0 | `cfcff2d244c656e5c512a4ce9ba4299acddc4a319a0c2130876251a2ab8fe1cb` |
| 10 | D1 | auto-v1-1795976998605864913.state | 756666 | UndergroundPathNorthSouth | 26.0 | `069d7d74777679e1f192959cd7862c043e761ae54aac9da8933e9b9288aa6c3e` |
| 11 | D1 | auto-v1-1795977298742464006.state | 774674 | Route6 | 26.0 | `0529c8d00bc71847583c8201f3bdec8526653c6bbdb2b66ccc8357dcccfbac99` |
| 12 | D1 | auto-v1-1795977599071911315.state | 792694 | SSAnneCaptainsRoom | 26.0 | `cb357efe8f6e6f07e191c3546eedacd04855c4ef27b14c6b4fe9f6ab47e0480a` |
| 13 | D1 | auto-v1-1795977899679080558.state | 810730 | Route11 | 26.0 | `47f383c5c7f44c4de957a7da31f523b6e62d952224ee042ddd2fd57e4a359e50` |
| 14 | D1 | auto-v1-1795978199835278060.state | 828739 | Route11 | 26.0 | `0cc07b7e4440d6b8f16cc43f45baf74db291221c2f1fd8cd8a38c70dee634325` |
| 15 | D1 | auto-v1-1795978500235076339.state | 846763 | Route11 | 26.0 | `6cff782347bc1fb1f9e5f2f038e607dd442233b4b0d0f84a73fd975ce56ec2d8` |
| 16 | D1 | auto-v1-1795978800596802890.state | 864785 | Route11 | 26.0 | `0a2da90fa387f2a1d1528f0fed2b3f0f4b8d5ab4f81c4f285ffb85e197f9b09a` |
| 17 | D1 | auto-v1-1795979100894457095.state | 882803 | Route11 | 26.0 | `f814b2414cedb833a305a2874d28180c401178e6ada6abac06f8fd88d45e185e` |
| 18 | D1 | auto-v1-1795979401230811618.state | 900823 | VermilionCity | 17.8 | `0e0b6fca45230d020655e6f6804da198a0a10625c413c67d494ce75300dc90f7` |
| 19 | D1 | auto-v1-1795979540862815833.state | 909201 | VermilionGym | 17.8 | `2c877b5e5556bd0891ba691e2ed598eeaf7d8c7423bb46d62a37d80d32dffc59` |
| 20 | D1 | before-stall.state | 900823 | VermilionCity | 17.8 | `0e0b6fca45230d020655e6f6804da198a0a10625c413c67d494ce75300dc90f7` |
| 21 | D2 | auto-v1-1795988198133248231.state | 1395677 | RocketHideoutB4F | 18.0 | `8db381a79f03e96a4e6dbfce23b833555ebb1f1650fae991dccd0b0c506a8756` |
| 22 | D2 | auto-v1-1795988498265167031.state | 1413685 | Route8 | 18.0 | `a605b741fc180ca653d22bc8ba5b6bd607175ace26ab1d1187bb1d749e8de3d2` |
| 23 | D2 | auto-v1-1795988798665270153.state | 1431709 | PokemonTower3F | 33.0 | `101f64fcfda1c1259d76f7b2ea980e05cecdd5b065912e18d00e234a6230084c` |
| 24 | D2 | auto-v1-1795989098920218198.state | 1449724 | PokemonTower6F | 36.0 | `ce38af0083ee680a1189e235ec3b0ea4545b06ffd305b43f10b7ae9be3320ac4` |
| 25 | D2 | auto-v1-1795989398948253953.state | 1467726 | PokemonTower5F | 78.0 | `0f4e696d193496ae434688549905a6db214b8dcce643da6c1f221b0fafe344b8` |
| 26 | D2 | auto-v1-1795989699347352312.state | 1485750 | PokemonTower6F | 78.0 | `01e7d642e675267c5970aacdfc87aa1660c19d53fb6e1d941ab0d57599bfb38c` |
| 27 | D2 | auto-v1-1795989999579994796.state | 1503764 | PokemonTower6F | 78.0 | `60dac0f8ff3c661f9e1b1ff7f8ac5feeb1ef25db6eabf2545e7de3f6c0e91163` |
| 28 | D2 | auto-v1-1795990299716292683.state | 1521772 | PokemonTower6F | 78.0 | `9bb314b2bc763b6512e4088a992742c4f9dff0edd5efd726a1d073391f41db67` |
| 29 | D2 | auto-v1-1795990632542779953.state | 1539777 | PokemonTower2F | 78.0 | `f2ceeccd5408325b1bbe0bd00a261e350e87dd817d2c4009af6a6fdfb0e7c9d9` |
| 30 | D2 | auto-v1-1795990932653570412.state | 1557784 | PokemonTower6F | 78.0 | `727597319de4325cb2b2c8a758ee60528c6502e8f6c15afa23dca15dcf81b679` |
| 31 | D2 | auto-v1-1795991232968003985.state | 1575802 | PokemonTower4F | 78.0 | `4ff6bc9280113bf1fd086b110131a9f0a4a79d429ee64887a9fda439bdabf537` |
| 32 | D2 | auto-v1-1795991533044920077.state | 1593807 | PokemonTower7F | 78.0 | `5c357f1147d9ae2c053fc43b566c4f5317d1884745f914d4071ffeec67d6b049` |
| 33 | D2 | auto-v1-1795991833237495125.state | 1611819 | LavenderTown | 78.0 | `c9253208e77fa5050d1b487146a943fec114020798942321d1bf8f0ab20c65ef` |
| 34 | D2 | auto-v1-1795992133257649145.state | 1629820 | RockTunnelB1F | 78.0 | `9227ae1f48ab849894ab2bdf4aeb17ea57248634e6a9b6ed3ff87a02cb184cfe` |
| 35 | D2 | auto-v1-1795992433274814705.state | 1647821 | RockTunnelB1F | 78.0 | `b268aa49eae29da5183dc3ef6677787e1030dd9ded660384a2af96cf4a70b12b` |
| 36 | D2 | auto-v1-1795992733396005423.state | 1665828 | CeruleanCity | 78.0 | `fd8b34129a4784a7a03b07d6548b9b7aca705e11346d64c32d231b83ab1a6a1a` |
| 37 | D2 | auto-v1-1795993033518347701.state | 1683835 | Route11 | 78.0 | `1003703cb266e087c9b84ac1a0fe302636438a8de2210b99c8d779e5cccccd6d` |
| 38 | D2 | auto-v1-1795993333744293467.state | 1701849 | Route12 | 78.0 | `a75d6b3fe73662daf377dba9ba5929a111e05ea741d015f3d5310c5f77370688` |
| 39 | D2 | auto-v1-1795993633795188065.state | 1719852 | Route12 | 78.0 | `28596ebd187abbac316798a1e721c306c3b9dee934e43bb827d0ae0dd763afce` |
| 40 | D2 | auto-v1-1795993771226584752.state | 1728097 | Route12 | 78.0 | `1c538600883ac27f3a5998443c09ad481dc11b32d280dfedcbbc69547637246b` |
| 41 | D2 | before-stall.state | 1719852 | Route12 | 78.0 | `28596ebd187abbac316798a1e721c306c3b9dee934e43bb827d0ae0dd763afce` |
| 42 | D3 | auto-v1-1796064644363683120.state | 5913324 | CeruleanMart | 139.9 | `8d75a498fdcba451cfa96c416b1fc41db208baa73549f4c4a9654b99ea3b80f9` |
| 43 | D3 | auto-v1-1796064944548210049.state | 5931335 | CeruleanCave1F | 139.9 | `15d1c95957c784901a57b90230810f052ded946da207ad596011d4e86c42fa26` |
| 44 | D3 | auto-v1-1796065244634272685.state | 5949340 | CeruleanCave2F | 139.9 | `d919d772790c4fa34fd49f01b806a6e8bc6aa9e862a7fa6e0569f6d5f5b0707a` |
| 45 | D3 | auto-v1-1796065544920027275.state | 5967357 | CeruleanCave2F | 232.9 | `7ffdfef9f641ae03f786229e71008e079828f17d235bb1558a870208ae1eb483` |
| 46 | D3 | auto-v1-1796065844947474713.state | 5985360 | Route24 | 232.9 | `4f7acbdb9674405f0c60a17b0eeb4df126d1d4e3532abcd3420d8703a2988079` |
| 47 | D3 | auto-v1-1796066145200687821.state | 6003374 | CeruleanCity | 232.9 | `978ce19cbb3c4caaaf6ab62c9e8401a82875174e7a62416591976fc37ebcd04c` |
| 48 | D3 | auto-v1-1796066445264940522.state | 6021378 | SafariZoneCenter | 232.9 | `f0c727343c7245ef95e7b4afcad9944fa4bb44c127cc74f64971b89bd8b8522c` |
| 49 | D3 | auto-v1-1796066745546801104.state | 6039395 | SafariZoneCenter | 232.9 | `70a39d01ce4aad0adf757d3f310a6d7b7bcfcc8896c62ae06be9f011fbb3e4ac` |
| 50 | D3 | auto-v1-1796067045799139824.state | 6057410 | CeruleanCave2F | 283.9 | `818968ad9d4807b09c791e34dfc711a812133ec568cff5deacdf75fb1a412440` |
| 51 | D3 | auto-v1-1796067346101164230.state | 6075428 | CeruleanCity | 283.9 | `c1b900779fb97b43eac69f19fd879bb0f5b23710827e5813148aad18dd9bc44f` |
| 52 | D3 | auto-v1-1796067646249270381.state | 6093437 | CeruleanCaveB1F | 283.9 | `d6cf5a6abe3c5edd690d03e9ba8024e1245c0294c9d79f5f0b45a24c9c1935ab` |
| 53 | D3 | auto-v1-1796067946551133192.state | 6111455 | CeruleanCave2F | 283.9 | `4ba328c058717af54a8eda126377d3bf71978fa49bf25fcd8232041a12afa7e0` |
| 54 | D3 | auto-v1-1796068246981504068.state | 6129481 | CeruleanCave2F | 287.9 | `70804f7963a6e2cb74ea39ad04a9e9149033f3a6a1a330b5946902278e32187c` |
| 55 | D3 | auto-v1-1796068547182360552.state | 6147493 | CeruleanCave1F | 287.9 | `9d83aaeb0babcc4405bd5b3753cabc769a1d85f45f2e9dd071f2ac67c5f1db18` |
| 56 | D3 | auto-v1-1796068847563822890.state | 6165516 | CeruleanCaveB1F | 287.9 | `9917980c0361cdeeae3a2e224a4bc982a01f132be80ce11e516357a2278af7d4` |
| 57 | D3 | auto-v1-1796069148236136099.state | 6183556 | CeruleanCave1F | 287.9 | `e6642e7be391b837558f8b7701843aaab2412dd0df10f0316ac9506c262dc72f` |
| 58 | D3 | auto-v1-1796069448435359591.state | 6201568 | CeruleanCave2F | 287.9 | `2e7ec83acbe90c4861b7a93776981920bd0349fbca84d030f6ec57f5828abd3a` |
| 59 | D3 | auto-v1-1796069748937067533.state | 6219597 | CeruleanCave2F | 287.9 | `9fd0a39fe6679651a91c1cf5e200a05180ae7fc5e2f2f2a52775d85091b2c2a1` |
| 60 | D3 | auto-v1-1796069785757944704.state | 6221682 | CeruleanCave2F | 287.9 | `e2aab3b27d5002a3a7eff163d247242ad222a94174848bc4faaa42a52c7e9b38` |
| 61 | D3 | auto-v1-1796071003281667983.state | 6221682 | CeruleanCave2F | 287.9 | `e2aab3b27d5002a3a7eff163d247242ad222a94174848bc4faaa42a52c7e9b38` |
| 62 | D3 | before-stall.state | 6183556 | CeruleanCave1F | 287.9 | `e6642e7be391b837558f8b7701843aaab2412dd0df10f0316ac9506c262dc72f` |
| 63 | D3 | league-entry.state | 5822700 | LoreleisRoom | 139.9 | `6aa6c7b4f0140b7edd7cc3cf81fe9f2032cc4272ef004251fdaff06191d4861e` |
