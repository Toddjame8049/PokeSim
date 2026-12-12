from dataclasses import asdict, replace

from pokesim.ram import PartyMon, Snapshot, StoredMon
from pokesim.strategy import ORIGINAL_MODE, evaluate_snapshot, evaluate_team


def mon(species, level=30, *, roles=(), coverage=(), readiness=80, pp=(20,), **extra):
    return {
        'species': species, 'level': level, 'hp': 100, 'max_hp': 100,
        'moves': (1,), 'pp': pp, 'roles': roles, 'coverage': coverage,
        'matchup_readiness': readiness, 'battle_power': level * 10, **extra,
    }


def test_duplicate_heavy_party_reports_duplicates_and_missing_role():
    result = evaluate_team(
        party=[mon('Pikachu', roles=('electric',)), mon('Pikachu', roles=('electric',))],
        required_roles=('water',))
    assert result.duplicate_species == ('Pikachu',)
    assert result.missing_roles == ('water',)


def test_capable_fighter_count_does_not_hide_an_overleveled_carry():
    result = evaluate_team(party=[mon('Snorlax', 80), mon('Pidgey', 12, readiness=40)], opponent_level=40)
    assert result.capable_fighters == 1
    assert result.members[1].training_cost > result.members[0].training_cost


def test_balanced_party_has_deterministic_coverage():
    party = [mon('Bulbasaur', roles=('grass',), coverage=('grass',)),
             mon('Squirtle', roles=('water',), coverage=('water',))]
    first = evaluate_team(party=party, required_roles=('grass', 'water'))
    second = evaluate_team(party=party, required_roles=('grass', 'water'))
    assert first.as_dict() == second.as_dict()
    assert first.role_coverage == ('fighter', 'grass', 'water')


def test_weak_moveset_and_pp_deficit_are_explained():
    result = evaluate_team(party=[mon('Oddish', pp=(0,), readiness=40)], opponent_level=35)
    assert result.members[0].capable_fighter is False
    assert 'has no usable PP' in result.members[0].reasons


def test_pc_candidate_replacement_adds_missing_role_and_respects_protection():
    result = evaluate_team(
        party=[mon('Charmander', roles=('fire',), protected=True),
               mon('Pidgey', roles=('fly',))],
        storage=[mon('Squirtle', roles=('water', 'fly'), battle_power=400)],
        required_roles=('water',))
    assert result.protected_members == ('Charmander',)
    assert result.recommendations[0].species == 'Squirtle'
    assert result.replacement_benefit[0][1] > 0


def test_starter_and_hm_protections_are_preserved_in_advice():
    result = evaluate_team(party=[mon('Bulbasaur', starter=True), mon('Pidgey', hm_protected=True)],
                           storage=[mon('Rattata', roles=('normal',))])
    assert result.protected_members == ('Bulbasaur', 'Pidgey')
    assert all('replacement' not in row.kind for row in result.recommendations)


def test_strategic_evaluation_is_red_only():
    result = evaluate_team(party=[mon('Cyndaquil')], game_version='crystal')
    assert result.advisory_enabled is False
    assert result.recommendations == ()


def test_original_mode_is_an_empty_advisory_and_does_not_change_decisions():
    result = evaluate_team(party=[mon('Pikachu')], mode=ORIGINAL_MODE, game_version='red')
    assert result.advisory_enabled is False
    assert result.members == ()
    assert 'does not apply' in result.explanation


def test_unknown_hp_pp_and_readiness_are_not_favorable():
    result = evaluate_team(party=[{'species': 'unknown', 'level': 80, 'battle_power': 100}])
    member = result.members[0]
    assert member.capable_fighter is False
    assert member.hp_ratio is None and member.usable_pp is None and member.matchup_readiness is None
    assert 'HP data is unavailable' in member.reasons
    assert 'PP data is unavailable' in member.reasons
    assert 'matchup readiness is unavailable' in member.reasons
    assert member.training_cost_basis == 'estimated_levels_and_readiness'


def test_capability_uses_matchup_score_without_level_parity():
    result = evaluate_team(party=[mon('Bulbasaur', 5, readiness=80)], opponent_level=100)
    assert result.members[0].capable_fighter is True


def test_usable_moves_supply_offensive_coverage_and_roles():
    result = evaluate_team(party=[mon('Squirtle', moves=(57,), pp=(1,), types=(21,), coverage=())])
    assert 'WATER' in result.offensive_coverage
    assert 'type:water' in result.role_coverage


def test_actual_defensive_weaknesses_are_derived_from_existing_matchups():
    result = evaluate_team(party=[mon('Pikachu', types=(23,))])
    assert 'GROUND' in result.defensive_weaknesses


def test_evolution_opportunities_use_generated_collection_data():
    result = evaluate_team(party=[mon(0x99, types=(22, 3))])
    assert result.members[0].evolution_opportunities
    assert result.members[0].evolution_potential > 0


def test_duplicate_candidate_is_not_recommended_without_whole_team_gain():
    result = evaluate_team(
        party=[mon('Pikachu', roles=('electric',), coverage=('ELECTRIC',)),
               mon('Pikachu', roles=('electric',), coverage=('ELECTRIC',))],
        storage=[mon('Pikachu', roles=('electric',), coverage=('ELECTRIC',), battle_power=1)])
    assert all(row.species != 'Pikachu' for row in result.recommendations)


def test_snapshot_adapter_uses_real_readiness_and_decoded_move_data():
    party = (PartyMon(0x99, 30, 30, 16, 'BULBASAUR', types=(22, 3), moves=(33,), pp=(35,), max_pp=(35,),
                      dvs=(10,) * 5, stat_exp=(0,) * 5),)
    snapshot = Snapshot(0, 1, 1, 1, 0, party, frozenset({1}), frozenset({1}), 1000, (), 0, 0, 0, 0, 0,
                      '', '', (0, 0, 0), False, False)
    result = evaluate_snapshot(snapshot)
    assert result.advisory_enabled is True
    assert result.members[0].matchup_readiness is not None
    assert result.members[0].usable_pp is not None
    assert result.members[0].usable_moves
    assert 'NORMAL' in result.members[0].offensive_coverage


def test_decoded_party_and_storage_evaluations_merge_by_canonical_identity():
    from pokesim.policies.strategic import StrategicPolicy
    from pokesim.trade.preferences import identity

    party = (PartyMon(0x99, 30, 30, 16, 'BULBASAUR', moves=(33,), pp=(35,),
                      dvs=(10,) * 5, stat_exp=(0,) * 5, trainer_id=123),)
    stored = StoredMon(1, 0, 0x99, 20, 'BULBASAUR', (33,), 8000, (9,) * 5, (0,) * 5,
                       trainer_id=123, hp=40, pp=(35,))
    snapshot = Snapshot(0, 1, 1, 1, 0, party, frozenset({1}), frozenset({1}), 1000, (), 0, 0, 0, 0, 0,
                        '', '', (0, 0, 0), False, False)
    snapshot = replace(snapshot, stored_details=(stored,),
                       stored_pokemon=((stored.box, stored.species, stored.level, stored.nick),))
    before = asdict(snapshot)
    evaluated = evaluate_snapshot(snapshot)
    assert evaluated.members[0].identity == identity(asdict(party[0]))
    assert evaluated.pc_alternatives[0].identity == identity(asdict(stored))
    assert evaluated.members[0].identity != evaluated.pc_alternatives[0].identity
    policy = StrategicPolicy(strategy_mode='strategic_trainer')
    party_rows, storage_rows, _ = policy._replacement_evaluation_inputs(snapshot)
    for row, member in ((party_rows[0], evaluated.members[0]),
                        (storage_rows[0], evaluated.pc_alternatives[0])):
        assert row['battle_power'] == member.battle_effectiveness > 0
        assert row['matchup_readiness'] == member.matchup_readiness
        assert row['coverage'] == member.offensive_coverage
        assert row['roles'] == member.roles
        assert row['training_investment'] == member.training_investment
    assert asdict(snapshot) == before

