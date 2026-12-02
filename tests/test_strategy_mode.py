import pytest

from pokesim.app.manager import Manager
from pokesim.app.registry import Registry
from pokesim.app.errors import Conflict
from pokesim.strategy import (
    ORIGINAL_MODE,
    STRATEGIC_TRAINER_MODE,
    explain_strategy_mode,
    normalize_strategy_settings,
)


def test_missing_settings_are_original_and_explainable():
    settings = normalize_strategy_settings()
    assert settings == {'version': 1, 'mode': ORIGINAL_MODE}
    explanation = explain_strategy_mode(settings, game_version='red')
    assert explanation['mode'] == ORIGINAL_MODE
    assert explanation['supported'] is True
    assert explanation['enhanced_behavior'] is False


def test_strategic_trainer_is_versioned_and_red_only():
    settings = normalize_strategy_settings(
        {'version': 1, 'mode': STRATEGIC_TRAINER_MODE}, game_version='red')
    assert settings == {'version': 1, 'mode': STRATEGIC_TRAINER_MODE}
    with pytest.raises(ValueError, match='only for Pokemon Red'):
        normalize_strategy_settings(settings, game_version='blue')


@pytest.mark.parametrize('value', [
    {'version': 2, 'mode': ORIGINAL_MODE},
    {'version': 1, 'mode': 'unknown'},
    {'version': 1},
    {'version': 1, 'mode': ORIGINAL_MODE, 'future': True},
    ['original'],
])
def test_strategy_settings_reject_invalid_values(value):
    with pytest.raises(ValueError):
        normalize_strategy_settings(value)


def test_existing_adventure_settings_default_to_original():
    validated = Manager.validate_adventure_settings({'policy': 'strategic'})
    assert validated['policy'] == 'strategic'
    assert validated['strategy'] == {'version': 1, 'mode': ORIGINAL_MODE}


def test_adventure_settings_round_trip_is_copy_safe():
    source = {'version': 1, 'mode': STRATEGIC_TRAINER_MODE}
    validated = Manager.validate_adventure_settings({'strategy': source})
    source['mode'] = ORIGINAL_MODE
    assert validated['strategy']['mode'] == STRATEGIC_TRAINER_MODE


def test_original_explanation_is_stable_for_other_supported_games():
    explanation = explain_strategy_mode(None, game_version='crystal')
    assert explanation['mode'] == ORIGINAL_MODE
    assert explanation['supported'] is True


def test_strategy_settings_persist_and_stay_adventure_local(tmp_path):
    registry = Registry(tmp_path)
    registry.add_rom('red-rom', 'red-sha1', 'red')
    registry.add_rom('blue-rom', 'blue-sha1', 'blue')
    red_settings = Manager.validate_adventure_settings(
        {'strategy': {'version': 1, 'mode': STRATEGIC_TRAINER_MODE}}, 'red')
    original_settings = Manager.validate_adventure_settings({}, 'red')
    first = registry.create('red', 'red-rom', red_settings, 'a' * 32)
    second = registry.create('original', 'red-rom', original_settings, 'b' * 32)
    registry.close()

    reopened = Registry(tmp_path)
    assert reopened.adventure(first['id'])['settings']['strategy']['mode'] == STRATEGIC_TRAINER_MODE
    assert reopened.adventure(second['id'])['settings']['strategy']['mode'] == ORIGINAL_MODE
    reopened.close()


def test_manager_rejects_opt_in_for_non_red_adventures():
    with pytest.raises(Conflict, match='only for Pokemon Red'):
        Manager.validate_adventure_settings(
            {'strategy': {'version': 1, 'mode': STRATEGIC_TRAINER_MODE}}, 'blue')
