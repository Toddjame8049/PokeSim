"""Focused regressions for the Red Strategic Trainer catch gate."""

from dataclasses import replace

from pokesim.policies.battle import useful_capture
from pokesim.strategy.catching import duplicate_capture_decision
from test_capture_diversity import collection, sid
from test_strategy import mon


def test_new_species_remains_an_allowed_collection_target():
    state = collection(owned=frozenset({1}), stored_pokemon=())
    candidate = mon(species=sid(25), level=4)
    advice = duplicate_capture_decision(state, candidate, pc_worth=False)

    assert advice['accepted']
    assert advice['exception'] == 'new_entry'


def test_duplicate_capture_records_pc_verdict_and_rejects_no_benefit():
    species = sid(67)
    state = collection(party=(mon(species=species),), owned=frozenset({1, 67}), stored_pokemon=())
    candidate = mon(species=species, level=15)
    advice = duplicate_capture_decision(state, candidate, pc_worth=False)

    assert not advice['accepted']
    assert advice['existing_copies'] == 1
    assert advice['pc_worth'] is False
    assert advice['exception'] == 'none'


def test_unknown_species_is_not_favorable_in_strategic_mode():
    state = collection(owned=frozenset({1}), stored_pokemon=())
    assert not useful_capture(state, 999, 50, strategy_mode='strategic_trainer',
                              candidate=mon(species=999))


def test_original_capture_path_is_unchanged():
    state = collection(party=(mon(level=10),), owned=frozenset({1, 67}), stored_pokemon=())
    assert useful_capture(state, sid(67), 4, keeps=lambda: True)
    assert not useful_capture(state, sid(67), 4, keeps=lambda: False)


def test_strategic_advice_does_not_mutate_snapshot():
    state = collection(party=(mon(species=sid(67)),), owned=frozenset({1, 67}), stored_pokemon=())
    before = state.party
    duplicate_capture_decision(state, replace(mon(species=sid(67)), level=30), pc_worth=False)
    assert state.party == before
