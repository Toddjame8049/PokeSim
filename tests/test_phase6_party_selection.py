from pokesim.strategy import evaluate_party_replacement
from pokesim.strategy.catching import duplicate_quality_upgrade
from pokesim.policies.storage import StorageController
from pokesim.policies.strategic import StrategicPolicy
from types import SimpleNamespace
from dataclasses import dataclass

from pokesim.trade.preferences import identity as canonical_identity


def mon(species, power, *, roles=(), coverage=(), level=40, **extra):
    return {
        'species': species, 'level': level, 'hp': 100, 'max_hp': 100,
        'moves': (1,), 'pp': (20,), 'roles': roles, 'coverage': coverage,
        'matchup_readiness': 80, 'battle_power': power, **extra,
    }


def test_duplicate_quality_uses_strongest_stored_copy():
    assert duplicate_quality_upgrade(150, (100, 200)) == -50


def test_duplicate_quality_identifies_weaker_stored_copy():
    assert duplicate_quality_upgrade(250, (100, 200)) == 50


def test_duplicate_quality_does_not_treat_unknown_as_positive():
    assert duplicate_quality_upgrade(250, (100, None)) is None
    assert duplicate_quality_upgrade(None, (100,)) is None


def test_duplicate_quality_handles_multiple_copies():
    assert duplicate_quality_upgrade(180, (100, 120, 160)) == 20


def test_replacement_returns_specific_storage_slot_and_team_gain():
    result = evaluate_party_replacement(
        party=[mon('starter', 200, roles=('fighter',), starter=True),
               mon('weak', 20, roles=('fighter',))],
        storage=[mon('reserve', 240, roles=('fighter', 'water'), box=2, position=7)],
        required_roles=('fighter',),
    )
    assert result.accepted
    assert result.incoming.species == 'reserve'
    assert result.outgoing.species == 'weak'
    assert result.incoming_storage_slot == (2, 7)
    assert 'water' in result.roles_gained
    assert result.expected_team_benefit > 0.5


def test_replacement_protects_starter_and_required_hm():
    result = evaluate_party_replacement(
        party=[mon('starter', 20, roles=('fighter',), starter=True),
               mon('hm', 20, roles=('hm:surf',), hm_protected=True)],
        storage=[mon('reserve', 250, roles=('fighter',))],
        required_roles=('hm:surf',),
    )
    assert not result.accepted
    assert result.outgoing is None


def test_protected_storage_is_not_withdrawable():
    result = evaluate_party_replacement(
        party=[mon('weak', 20, roles=('fighter',))],
        storage=[mon('reserve', 250, roles=('fighter',), pc_status='protected', box=1, position=3)],
    )
    assert not result.accepted
    assert 'eligible' in result.reason


def test_no_meaningful_gain_retains_party():
    result = evaluate_party_replacement(
        party=[mon('same', 200, roles=('fighter',))],
        storage=[mon('copy', 200, roles=('fighter',), box=0, position=0)],
    )
    assert not result.accepted
    assert 'meaningful net improvement' in result.reason


def test_original_mode_is_unchanged():
    result = evaluate_party_replacement(party=[mon('same', 200)], storage=[mon('reserve', 300)], mode='original')
    assert not result.accepted
    assert 'Original mode' in result.reason


def storage_snapshot(entries, party_count=5):
    return SimpleNamespace(
        party=tuple(object() for _ in range(party_count)),
        active_box=entries[0]['box'] if entries else 0,
        box_full=False,
        boxed_pokemon=tuple((row['species'], row.get('level', 1)) for row in entries),
        storage_entries=lambda: entries,
    )


@dataclass
class TransactionMon:
    species: str
    level: int = 30
    nick: str = ''
    max_hp: int = 100
    moves: tuple = (1,)
    trainer_id: int = 7
    dvs: tuple = (1, 2, 3, 4, 5)
    dex: int = 25
    hp: int = 100
    status: int = 0
    pp: tuple = (20,)
    roles: tuple = ('fighter',)
    coverage: tuple = ()
    battle_power: int = 100
    matchup_readiness: int = 80


def transaction_entry(mon, box, position):
    return {'box': box, 'position': position, 'species': mon.species, 'level': mon.level,
            'nick': mon.nick, 'max_hp': mon.max_hp, 'moves': mon.moves,
            'trainer_id': mon.trainer_id, 'dvs': mon.dvs, 'dex': mon.dex,
            'roles': mon.roles, 'coverage': mon.coverage, 'battle_power': mon.battle_power,
            'matchup_readiness': mon.matchup_readiness, 'hp': mon.hp, 'pp': mon.pp,
            'identity': canonical_identity({
                'species': mon.species, 'trainer_id': mon.trainer_id, 'dvs': mon.dvs,
                'dex': mon.dex,
            })}


def test_integration_real_strategic_policy_replaces_a_full_party():
    outgoing = TransactionMon('Pidgey', dex=16, battle_power=20)
    incoming = TransactionMon('Eevee', dex=25, battle_power=240, coverage=('water',))
    party = tuple(TransactionMon(f'party-{index}', dex=index + 1, battle_power=20 if index == 2 else 100)
                  for index in range(6))
    entries = [transaction_entry(incoming, 1, 4)]
    snapshot = storage_snapshot(entries, party_count=6)
    snapshot.party = party[:2] + (outgoing,) + party[3:]
    policy = StrategicPolicy(seed=1, strategy_mode='strategic_trainer')
    incoming_key = canonical_identity({'species': incoming.species, 'trainer_id': incoming.trainer_id,
                                       'dvs': incoming.dvs, 'dex': incoming.dex})
    outgoing_key = canonical_identity({'species': outgoing.species, 'trainer_id': outgoing.trainer_id,
                                       'dvs': outgoing.dvs, 'dex': outgoing.dex})
    policy.pc.species = incoming.species
    policy.pc.storage_slot = (1, 4)
    policy.pc.outgoing_index = 2
    policy.pc.incoming_identity = incoming_key
    policy.pc.outgoing_identity = outgoing_key
    policy.pc.outgoing_species = outgoing.species

    before_deposit = policy.pc.step(snapshot, SimpleNamespace(cursor=(0, 0), menu_index=0, scroll=0),
                                    'pc', 'party_upgrade', None, {})
    assert before_deposit.request == ('deposit', 2)

    deposited = transaction_entry(outgoing, 1, 7)
    snapshot.party = party[:2] + party[3:]
    snapshot.storage_entries = lambda: [transaction_entry(incoming, 1, 4), deposited]
    policy.pc.operation = None
    before_withdrawal = policy.pc.step(snapshot, SimpleNamespace(cursor=(0, 0), menu_index=0, scroll=0),
                                       'pc', 'party_upgrade', None, {})
    assert before_withdrawal.request == ('withdraw', 4)

    snapshot.party = party[:2] + party[3:] + (incoming,)
    snapshot.storage_entries = lambda: [deposited]
    assert policy._replacement_final_valid(snapshot)


def test_integration_real_controller_requests_cross_box_before_validation():
    incoming = TransactionMon('Eevee')
    policy = StrategicPolicy(seed=1, strategy_mode='strategic_trainer')
    policy.pc.species = incoming.species
    policy.pc.storage_slot = (2, 4)
    policy.pc.incoming_identity = canonical_identity({'species': incoming.species,
                                                      'trainer_id': incoming.trainer_id,
                                                      'dvs': incoming.dvs, 'dex': incoming.dex})
    snapshot = storage_snapshot([transaction_entry(incoming, 2, 4)], party_count=5)
    snapshot.active_box = 1
    decision = policy.pc.step(snapshot, SimpleNamespace(cursor=(0, 0), menu_index=0, scroll=0),
                               'pc', 'party_upgrade', None, {})
    assert decision.request == ('change_box', 2)


def test_integration_real_controller_rejects_same_species_duplicate():
    wanted = TransactionMon('Eevee', dvs=(1, 2, 3, 4, 5))
    other = TransactionMon('Eevee', dvs=(5, 4, 3, 2, 1))
    outgoing = TransactionMon('Pidgey', dex=16)
    policy = StrategicPolicy(seed=1, strategy_mode='strategic_trainer')
    policy.pc.species = wanted.species
    policy.pc.storage_slot = (1, 4)
    policy.pc.incoming_identity = canonical_identity({'species': wanted.species,
                                                      'trainer_id': wanted.trainer_id,
                                                      'dvs': wanted.dvs, 'dex': wanted.dex})
    policy.pc.outgoing_identity = canonical_identity({'species': outgoing.species,
                                                      'trainer_id': outgoing.trainer_id,
                                                      'dvs': outgoing.dvs, 'dex': outgoing.dex})
    snapshot = storage_snapshot([transaction_entry(other, 1, 4)], party_count=6)
    snapshot.party = tuple(TransactionMon(f'party-{index}') for index in range(2)) + (outgoing,) + tuple(
        TransactionMon(f'party-{index}') for index in range(3, 6))
    decision = policy.pc.step(snapshot, SimpleNamespace(cursor=(0, 0), menu_index=0, scroll=0),
                              'pc', 'party_upgrade', None, {})
    assert decision.request is None


def test_integration_real_controller_recovers_outgoing_without_incoming_validation():
    outgoing = TransactionMon('Pidgey', dex=16)
    outgoing_key = canonical_identity({'species': outgoing.species, 'trainer_id': outgoing.trainer_id,
                                       'dvs': outgoing.dvs, 'dex': outgoing.dex})
    policy = StrategicPolicy(seed=1, strategy_mode='strategic_trainer')
    policy.pc.species = 'Eevee'
    policy.pc.storage_slot = (1, 4)
    policy.pc.incoming_identity = 'missing-incoming'
    policy.pc.outgoing_identity = outgoing_key
    snapshot = storage_snapshot([{'box': 1, 'position': 7, 'species': outgoing.species,
                                 'identity': outgoing_key}], party_count=5)
    snapshot.party = tuple(TransactionMon(f'party-{index}', dex=100 + index) for index in range(5))
    decision = policy.pc.step(snapshot, SimpleNamespace(cursor=(0, 0), menu_index=0, scroll=0),
                              'pc', 'party_upgrade', None, {})
    assert decision.request == ('withdraw', 7)


def test_integration_real_controller_prefers_incoming_over_recovery_candidate():
    outgoing = TransactionMon('Pidgey', dex=16)
    incoming = TransactionMon('Eevee')
    outgoing_key = canonical_identity({'species': outgoing.species, 'trainer_id': outgoing.trainer_id,
                                       'dvs': outgoing.dvs, 'dex': outgoing.dex})
    incoming_key = canonical_identity({'species': incoming.species, 'trainer_id': incoming.trainer_id,
                                       'dvs': incoming.dvs, 'dex': incoming.dex})
    controller = StorageController(species=incoming.species, storage_slot=(1, 4),
                                   incoming_identity=incoming_key, outgoing_identity=outgoing_key)
    snapshot = storage_snapshot([transaction_entry(outgoing, 1, 7), transaction_entry(incoming, 1, 4)],
                                party_count=5)
    assert controller.target(snapshot, 'party_upgrade', None, {}) == 4


def test_integration_original_controller_preserves_shortcut_transaction():
    policy = StrategicPolicy(seed=1, strategy_mode='original')
    policy.pc.species = 'Eevee'
    policy.pc.storage_slot = (1, 4)
    policy.pc.outgoing_index = 2
    snapshot = storage_snapshot([{'box': 1, 'position': 4, 'species': 'Eevee', 'level': 30}], party_count=6)
    snapshot.party = tuple(TransactionMon(f'party-{index}') for index in range(6))
    deposit = policy.pc.step(snapshot, SimpleNamespace(cursor=(0, 0), menu_index=0, scroll=0),
                              'pc', 'party_upgrade', None, {})
    assert deposit.request == ('deposit', 2)
    snapshot.party = tuple(object() for _ in range(5))
    policy.pc.operation = None
    withdraw = policy.pc.step(snapshot, SimpleNamespace(cursor=(0, 0), menu_index=0, scroll=0),
                              'pc', 'party_upgrade', None, {})
    assert withdraw.request == ('withdraw', 4)


def test_integration_original_deposit_and_withdraw_sequence():
    controller = StorageController(operation='deposit', species='Eevee', storage_slot=(1, 4), outgoing_index=2)
    snapshot = storage_snapshot([{'box': 1, 'position': 4, 'species': 'Eevee', 'level': 30}], party_count=6)
    deposited = controller.step(snapshot, SimpleNamespace(cursor=(0, 0)), 'pc', 'party_upgrade', None, {})
    assert deposited.request == ('deposit', 2)

    snapshot.party = tuple(object() for _ in range(5))
    controller.operation = None
    withdrawn = controller.step(snapshot, SimpleNamespace(cursor=(0, 0)), 'pc', 'party_upgrade', None, {})
    assert withdrawn.request == ('withdraw', 4)


def test_integration_strategic_sequence_uses_exact_identity_for_both_halves():
    outgoing = TransactionMon('Pidgey', dex=16)
    incoming = TransactionMon('Eevee', dex=25)
    incoming_key = canonical_identity({'species': incoming.species, 'trainer_id': incoming.trainer_id,
                                       'dvs': incoming.dvs, 'dex': incoming.dex})
    outgoing_key = canonical_identity({'species': outgoing.species, 'trainer_id': outgoing.trainer_id,
                                       'dvs': outgoing.dvs, 'dex': outgoing.dex})
    entries = [transaction_entry(incoming, 2, 4)]
    controller = StorageController(operation='deposit', species='Eevee', storage_slot=(2, 4),
                                   outgoing_index=2, outgoing_identity=outgoing_key,
                                   incoming_identity=incoming_key,
                                   replacement_validator=lambda snapshot: True)
    snapshot = storage_snapshot(entries, party_count=6)
    snapshot.active_box = 2
    deposited = controller.step(snapshot, SimpleNamespace(cursor=(0, 0)), 'pc', 'party_upgrade', None, {})
    assert deposited.request == ('deposit', 2)

    snapshot.party = tuple(object() for _ in range(5))
    controller.operation = None
    withdrawn = controller.step(snapshot, SimpleNamespace(cursor=(0, 0)), 'pc', 'party_upgrade', None, {})
    assert withdrawn.request == ('withdraw', 4)


def test_integration_strategic_sequence_requests_cross_box_change_before_withdrawal():
    incoming = TransactionMon('Eevee')
    controller = StorageController(species='Eevee', storage_slot=(2, 4),
                                   incoming_identity=canonical_identity({
                                       'species': incoming.species, 'trainer_id': incoming.trainer_id,
                                       'dvs': incoming.dvs, 'dex': incoming.dex,
                                   }))
    snapshot = storage_snapshot([transaction_entry(incoming, 2, 4)])
    snapshot.active_box = 1
    decision = controller.step(snapshot, SimpleNamespace(cursor=(0, 0), menu_index=0, scroll=0),
                               'pc', 'party_upgrade', None, {})
    assert decision.request == ('change_box', 2)


def test_integration_same_species_identity_mismatch_is_rejected():
    wanted = TransactionMon('Eevee', level=40)
    other = TransactionMon('Eevee', level=40, dvs=(5, 4, 3, 2, 1))
    controller = StorageController(species='Eevee', storage_slot=(1, 4),
                                   incoming_identity=canonical_identity({
                                       'species': wanted.species, 'trainer_id': wanted.trainer_id,
                                       'dvs': wanted.dvs, 'dex': wanted.dex,
                                   }))
    snapshot = storage_snapshot([transaction_entry(other, 1, 4)])
    assert controller.target(snapshot, 'party_upgrade', None, {}) is None


def test_integration_middle_party_slot_is_validated_after_deposit():
    policy = StrategicPolicy(seed=1, strategy_mode='strategic_trainer')
    policy.pc.species = 'Eevee'
    policy.pc.storage_slot = (1, 4)
    policy.pc.outgoing_index = 2
    policy.pc.outgoing_identity = 'deposited-outgoing'
    snapshot = storage_snapshot([{'box': 1, 'position': 4, 'species': 'Eevee', 'identity': 'incoming'}], party_count=5)
    snapshot.party = tuple(TransactionMon(f'party-{index}') for index in range(5))
    assert policy._replacement_revalidate(snapshot) is False


def test_integration_owner_locked_outgoing_is_not_selected():
    outgoing = TransactionMon('Pidgey', dex=16)
    incoming = TransactionMon('Eevee', dex=25)
    outgoing_row = {'species': outgoing.species, 'identity': canonical_identity({
        'species': outgoing.species, 'trainer_id': outgoing.trainer_id,
        'dvs': outgoing.dvs, 'dex': outgoing.dex,
    })}
    result = evaluate_party_replacement(
        party=[outgoing_row], storage=[incoming.__dict__ | {'box': 1, 'position': 1}],
        owner_preferences={outgoing_row['identity']: {'state': 'locked'}},
    )
    assert not result.accepted


def test_integration_failed_withdrawal_recovers_deposited_outgoing():
    outgoing = TransactionMon('Pidgey', dex=16)
    outgoing_key = canonical_identity({'species': outgoing.species, 'trainer_id': outgoing.trainer_id,
                                       'dvs': outgoing.dvs, 'dex': outgoing.dex})
    controller = StorageController(species='Eevee', storage_slot=(1, 4), outgoing_index=2,
                                   outgoing_identity=outgoing_key, incoming_identity='missing-incoming')
    snapshot = storage_snapshot([{'box': 1, 'position': 7, 'species': 'Pidgey', 'identity': outgoing_key}], party_count=5)
    decision = controller.step(snapshot, SimpleNamespace(cursor=(0, 0)), 'pc', 'party_upgrade', None, {})
    assert decision.request == ('withdraw', 7)


def test_integration_completion_requires_exact_incoming_identity():
    policy = StrategicPolicy(seed=1, strategy_mode='strategic_trainer')
    policy.pc.species = 'Eevee'
    policy.pc.storage_slot = (1, 4)
    policy.pc.incoming_identity = 'wanted'
    policy.pc.destination = 1
    incoming = TransactionMon('Eevee')
    snapshot = SimpleNamespace(storage_entries=lambda: [], party=(incoming,))
    assert not policy._incoming_in_party(snapshot)
    policy.pc.incoming_identity = canonical_identity({'species': incoming.species,
                                                      'trainer_id': incoming.trainer_id,
                                                      'dvs': incoming.dvs, 'dex': incoming.dex})
    assert policy._incoming_in_party(snapshot)


def test_storage_controller_withdraws_the_exact_duplicate_slot():
    controller = StorageController(species='Eevee', storage_slot=(1, 4))
    snapshot = storage_snapshot([
        {'box': 1, 'position': 3, 'species': 'Eevee', 'level': 20},
        {'box': 1, 'position': 4, 'species': 'Eevee', 'level': 5},
    ])
    assert controller.target(snapshot, 'party_upgrade', None, {}) == 4


def test_storage_controller_rejects_changed_storage_slot():
    controller = StorageController(species='Eevee', storage_slot=(1, 4))
    snapshot = storage_snapshot([{'box': 1, 'position': 4, 'species': 'Jolteon', 'level': 30}])
    assert controller.target(snapshot, 'party_upgrade', None, {}) is None


def test_storage_controller_reuses_change_box_for_cross_box_candidate():
    controller = StorageController(species='Eevee', storage_slot=(2, 4))
    snapshot = storage_snapshot([{'box': 2, 'position': 4, 'species': 'Eevee', 'level': 30}])
    snapshot.active_box = 0
    assert controller.box_target(snapshot, 'party_upgrade', None, {}) == 2


def test_storage_controller_rejects_changed_identity_in_same_slot():
    controller = StorageController(species='Eevee', storage_slot=(0, 0),
                                   incoming_identity=('Eevee', 30, '', None, ()))
    snapshot = storage_snapshot([{'box': 0, 'position': 0, 'species': 'Eevee', 'level': 20}])
    assert controller.target(snapshot, 'party_upgrade', None, {}) is None


def test_storage_controller_revalidates_before_withdrawal():
    controller = StorageController(species='Eevee', storage_slot=(0, 0),
                                   replacement_validator=lambda snapshot: False)
    snapshot = storage_snapshot([{'box': 0, 'position': 0, 'species': 'Eevee', 'level': 30}])
    decision = controller.step(snapshot, SimpleNamespace(cursor=(0, 0)), 'pc', 'party_upgrade', None, {})
    assert 'stale' in decision.reason


def test_storage_controller_deposits_the_selected_party_index():
    controller = StorageController(operation='deposit', outgoing_index=2)
    snapshot = storage_snapshot([
        {'box': 0, 'position': 0, 'species': 'Eevee', 'level': 30},
    ], party_count=6)
    assert controller.target(snapshot, 'party_upgrade', None, {}) == 2


def test_original_mode_has_no_strategic_withdrawal_validator():
    controller = StorageController(species='Eevee', storage_slot=(0, 0), outgoing_index=0)
    snapshot = storage_snapshot([{'box': 0, 'position': 0, 'species': 'Eevee', 'level': 30}])
    decision = controller.step(snapshot, SimpleNamespace(cursor=(0, 0)), 'pc', 'party_upgrade', None, {})
    assert decision.request == ('withdraw', 0)


def test_reset_preserves_strategy_mode():
    policy = StrategicPolicy(seed=1, strategy_mode='strategic_trainer')
    policy.reset()
    assert policy.strategy_mode == 'strategic_trainer'


def test_protected_outgoing_replacement_is_rejected_by_evaluator():
    result = evaluate_party_replacement(
        party=[mon('protected', 20, roles=('fighter',), protected=True)],
        storage=[mon('reserve', 250, roles=('fighter',), box=0, position=0)],
    )
    assert not result.accepted
    assert 'protected-safe' in result.reason


def test_hm_protection_does_not_require_remaining_pp():
    result = evaluate_party_replacement(
        party=[mon('hm', 20, moves=(57,), pp=(0,)),
               mon('weak', 20, moves=(1,), pp=(20,))],
        storage=[mon('reserve', 250, roles=('fighter',), box=0, position=0)],
        required_roles=('hm:surf',),
    )
    assert result.accepted
    assert result.outgoing.species == 'weak'


def test_real_validator_rejects_outgoing_identity_at_the_wrong_party_index():
    outgoing = TransactionMon('Pidgey', dex=16)
    incoming = TransactionMon('Eevee', dex=25, battle_power=240)
    policy = StrategicPolicy(strategy_mode='strategic_trainer')
    policy.pc.species = incoming.species
    policy.pc.storage_slot = (1, 4)
    policy.pc.outgoing_index = 2
    policy.pc.incoming_identity = canonical_identity({
        'species': incoming.species, 'trainer_id': incoming.trainer_id,
        'dvs': incoming.dvs, 'dex': incoming.dex,
    })
    policy.pc.outgoing_identity = canonical_identity({
        'species': outgoing.species, 'trainer_id': outgoing.trainer_id,
        'dvs': outgoing.dvs, 'dex': outgoing.dex,
    })
    snapshot = storage_snapshot([transaction_entry(incoming, 1, 4)])
    snapshot.party = (TransactionMon('party-0'), outgoing, TransactionMon('party-2'))
    assert policy._replacement_revalidate(snapshot) is False
    assert policy.swap_decisions[-1]['reason'] == 'Outgoing identity changed at its party index'


def test_pending_replacement_survives_failed_withdrawal_when_outgoing_is_recoverable():
    outgoing = TransactionMon('Pidgey', dex=16)
    incoming = TransactionMon('Eevee', dex=25)
    policy = StrategicPolicy(strategy_mode='strategic_trainer')
    policy.pc.species = incoming.species
    policy.pc.storage_slot = (2, 4)
    policy.pc.destination = (10, 10)
    policy.pc.incoming_identity = canonical_identity({
        'species': incoming.species, 'trainer_id': incoming.trainer_id,
        'dvs': incoming.dvs, 'dex': incoming.dex,
    })
    outgoing_entry = transaction_entry(outgoing, 2, 9)
    policy.pc.outgoing_identity = outgoing_entry['identity']
    snapshot = storage_snapshot([outgoing_entry])
    snapshot.party = tuple(TransactionMon(f'party-{index}', dex=100 + index) for index in range(5))
    assert policy._replacement_recovery_pending(snapshot) is True
    assert policy.pc.species == incoming.species


def test_replacement_evaluation_matches_live_members_by_identity_not_position():
    policy = StrategicPolicy(strategy_mode='strategic_trainer')
    first = transaction_entry(TransactionMon('first', dex=31), 1, 1)
    second = transaction_entry(TransactionMon('second', dex=32), 1, 2)
    rows = [first, second]
    evaluations = [
        SimpleNamespace(identity=second['identity'], battle_effectiveness=222,
                         matchup_readiness=82, offensive_coverage=('ICE',), roles=('fighter',),
                         training_investment=2),
        SimpleNamespace(identity=first['identity'], battle_effectiveness=111,
                         matchup_readiness=81, offensive_coverage=('FIRE',), roles=('fighter',),
                         training_investment=1),
    ]
    policy._merge_replacement_evaluations(rows, evaluations)
    assert rows[0]['battle_power'] == 111
    assert rows[0]['coverage'] == ('FIRE',)
    assert rows[1]['battle_power'] == 222
    assert rows[1]['coverage'] == ('ICE',)


def test_rejected_postdeposit_incoming_forces_exact_outgoing_recovery():
    outgoing = TransactionMon('Pidgey', dex=16)
    incoming = TransactionMon('Eevee', dex=25, battle_power=0, matchup_readiness=None)
    outgoing_entry = transaction_entry(outgoing, 1, 9)
    incoming_entry = transaction_entry(incoming, 1, 4)
    policy = StrategicPolicy(strategy_mode='strategic_trainer')
    policy.pc.species = incoming.species
    policy.pc.storage_slot = (1, 4)
    policy.pc.outgoing_index = 2
    policy.pc.incoming_identity = incoming_entry['identity']
    policy.pc.outgoing_identity = outgoing_entry['identity']
    snapshot = storage_snapshot([incoming_entry, outgoing_entry], party_count=5)
    snapshot.party = tuple(TransactionMon(f'party-{index}', dex=100 + index) for index in range(5))
    assert policy._replacement_revalidate(snapshot) is False
    assert policy.pc.recovery_required is True
    decision = policy.pc.step(snapshot, SimpleNamespace(cursor=(0, 0), menu_index=0, scroll=0),
                               'pc', 'party_upgrade', None, {})
    assert decision.request == ('withdraw', 9)

    # The recovered member is appended by the cartridge, not restored at index 2.
    snapshot.party = (*snapshot.party, outgoing)
    snapshot.storage_entries = lambda: [incoming_entry]
    decision = policy.pc.step(snapshot, SimpleNamespace(cursor=(0, 0)),
                               'pc', 'party_upgrade', None, {})
    assert decision.request is None
    assert policy.pc.species is None
    assert policy.pc.storage_slot is None
    assert policy.pc.outgoing_identity is None
    assert policy.pc.incoming_identity is None
    assert policy.pc.recovery_required is False
    assert policy.swap_decisions[-1]['status'] == 'recovered'
    again = policy.pc.step(snapshot, SimpleNamespace(cursor=(0, 0)),
                            'pc', 'party_upgrade', None, {})
    assert again.request is None
