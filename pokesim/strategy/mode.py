"""The small strategy-mode boundary used by the existing policy system.

This module deliberately contains no planning or gameplay decisions.  It only
normalizes the per-adventure mode selection and explains whether the optional
trainer mode is available for the selected game.
"""

from __future__ import annotations

from types import MappingProxyType

STRATEGY_SETTINGS_VERSION = 1
ORIGINAL_MODE = 'original'
STRATEGIC_TRAINER_MODE = 'strategic_trainer'
_MODES = frozenset({ORIGINAL_MODE, STRATEGIC_TRAINER_MODE})
DEFAULT_STRATEGY_SETTINGS = MappingProxyType({
    'version': STRATEGY_SETTINGS_VERSION,
    'mode': ORIGINAL_MODE,
})


def normalize_strategy_settings(value=None, *, game_version=None):
    """Return a validated copy of strategy settings.

    Missing settings are the Original mode.  A strategic trainer is currently
    available only for Red.  Keeping that restriction here makes all callers
    share the same compatibility rule.
    """
    if value is None:
        value = DEFAULT_STRATEGY_SETTINGS
    if not isinstance(value, dict) and not isinstance(value, MappingProxyType):
        raise ValueError('Strategy settings must be an object')
    if set(value) != {'version', 'mode'}:
        raise ValueError('Strategy settings must contain only version and mode')
    version = value['version']
    mode = value['mode']
    if type(version) is not int or version != STRATEGY_SETTINGS_VERSION:
        raise ValueError('Unsupported strategy settings version')
    if not isinstance(mode, str) or mode not in _MODES:
        raise ValueError('Unknown strategy mode')
    if mode == STRATEGIC_TRAINER_MODE and game_version not in (None, 'red'):
        raise ValueError('Strategic Trainer mode is supported only for Pokemon Red')
    return {'version': version, 'mode': mode}


def explain_strategy_mode(value=None, *, game_version=None):
    """Describe a mode without making a gameplay decision."""
    settings = normalize_strategy_settings(value, game_version=game_version)
    mode = settings['mode']
    supported = mode == ORIGINAL_MODE or game_version in (None, 'red')
    if mode == ORIGINAL_MODE:
        explanation = 'Uses the existing policy and goal behavior without strategic trainer enhancements.'
    elif supported:
        explanation = 'Enables the Strategic Trainer extension point for Pokemon Red; gameplay decisions remain unchanged in this foundation release.'
    else:
        explanation = 'Strategic Trainer mode is unavailable for this game.'
    return {
        'version': settings['version'],
        'mode': mode,
        'supported': supported,
        'enhanced_behavior': mode == STRATEGIC_TRAINER_MODE and supported,
        'explanation': explanation,
    }
