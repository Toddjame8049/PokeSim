from pokesim.strategy import evaluate_party_replacement
from pokesim.strategy.catching import duplicate_quality_upgrade
from pokesim.policies.storage import StorageController
from pokesim.policies.strategic import StrategicPolicy
from types import SimpleNamespace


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
