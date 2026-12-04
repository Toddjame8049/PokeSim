from pokesim.strategy import evaluate_party_replacement
from pokesim.strategy.catching import duplicate_quality_upgrade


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
