from pokesim.strategy import ORIGINAL_MODE, evaluate_team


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
    assert result.defensive_weaknesses == ('water',)


def test_capable_fighter_count_does_not_hide_an_overleveled_carry():
    result = evaluate_team(party=[mon('Snorlax', 80), mon('Pidgey', 12)], opponent_level=40)
    assert result.capable_fighters == 1
    assert result.members[1].training_cost > result.members[0].training_cost


def test_balanced_party_has_deterministic_coverage():
    party = [mon('Bulbasaur', roles=('grass',), coverage=('grass',)),
             mon('Squirtle', roles=('water',), coverage=('water',))]
    first = evaluate_team(party=party, required_roles=('grass', 'water'))
    second = evaluate_team(party=party, required_roles=('grass', 'water'))
    assert first.as_dict() == second.as_dict()
    assert first.role_coverage == ('grass', 'water')


def test_weak_moveset_and_pp_deficit_are_explained():
    result = evaluate_team(party=[mon('Oddish', pp=(0,), readiness=40)], opponent_level=35)
    assert result.members[0].capable_fighter is False
    assert 'has no usable PP' in result.members[0].reasons


def test_pc_candidate_replacement_adds_missing_role_and_respects_protection():
    result = evaluate_team(
        party=[mon('Charmander', roles=('fire',), protected=True),
               mon('Pidgey', roles=('fly',))],
        storage=[mon('Squirtle', roles=('water',), battle_power=400)],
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

