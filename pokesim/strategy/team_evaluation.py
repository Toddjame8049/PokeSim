"""Deterministic, advisory team evaluation for Strategic Trainer mode.

This module reports opportunities only.  It does not create goals, change a
party, catch a Pokemon, or alter the existing policy.  Mechanical estimates
are delegated to the existing battle-power and readiness modules when a full
game record is available.  Snapshot fields are accepted so read-only tools can
inspect checkpoints without constructing a second game-state model.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
from typing import Any, Iterable, Mapping

from ..battle_power import battle_power
from ..planning.readiness import READY, READY_HP
from .mode import ORIGINAL_MODE, STRATEGIC_TRAINER_MODE

CAPABLE_LEVEL_MARGIN = 0
MAX_RECOMMENDATIONS = 8


def _value(mon: Any, name: str, default=None):
    if isinstance(mon, Mapping):
        return mon.get(name, default)
    return getattr(mon, name, default)


def _number(value, default=0.0):
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) else default


def _sequence(value):
    return tuple(value) if isinstance(value, (list, tuple, set, frozenset)) else ()


def _power(mon):
    supplied = _value(mon, 'battle_power')
    if isinstance(supplied, (int, float)):
        return float(supplied)
    try:
        calculated = battle_power(mon if isinstance(mon, Mapping) else asdict(mon))
    except (KeyError, TypeError, ValueError, AttributeError):
        calculated = None
    return float(calculated) if isinstance(calculated, (int, float)) else 0.0


def _coverage(mon):
    explicit = _sequence(_value(mon, 'coverage'))
    if explicit:
        return frozenset(str(item).upper() for item in explicit)
    move_types = _sequence(_value(mon, 'move_types'))
    return frozenset(str(item).upper() for item in move_types)


def _roles(mon):
    return frozenset(str(item) for item in _sequence(_value(mon, 'roles')))


def _usable_pp(mon):
    pp = _sequence(_value(mon, 'pp'))
    moves = _sequence(_value(mon, 'moves'))
    return sum(max(0, int(value)) for value in pp if isinstance(value, (int, float))) if pp else len(moves)


@dataclass(frozen=True)
class PokemonEvaluation:
    index: int
    species: Any
    level: int
    battle_effectiveness: float
    matchup_readiness: float
    usable_pp: int
    hp_ratio: float
    offensive_coverage: tuple[str, ...]
    roles: tuple[str, ...]
    evolution_potential: float
    training_investment: float
    training_cost: float
    capable_fighter: bool
    protected: bool
    source: str
    reasons: tuple[str, ...] = ()


@dataclass(frozen=True)
class AdvisoryRecommendation:
    kind: str
    species: Any
    reason: str
    estimated_cost: float
    benefit: float


@dataclass(frozen=True)
class TeamEvaluation:
    mode: str
    game_version: str | None
    advisory_enabled: bool
    members: tuple[PokemonEvaluation, ...] = ()
    capable_fighters: int = 0
    role_coverage: tuple[str, ...] = ()
    offensive_coverage: tuple[str, ...] = ()
    defensive_weaknesses: tuple[str, ...] = ()
    duplicate_species: tuple[Any, ...] = ()
    protected_members: tuple[Any, ...] = ()
    pc_alternatives: tuple[PokemonEvaluation, ...] = ()
    marginal_team_improvement: tuple[tuple[Any, float], ...] = ()
    replacement_benefit: tuple[tuple[Any, float], ...] = ()
    recommendations: tuple[AdvisoryRecommendation, ...] = ()
    explanation: str = ''

    def as_dict(self):
        return asdict(self)


def _evaluate(mon, index, source, opponent_level, required_roles, knowledge_priors=()):
    level = int(_number(_value(mon, 'level'), 0))
    hp = _number(_value(mon, 'hp'), 1)
    max_hp = max(1.0, _number(_value(mon, 'max_hp'), hp or 1))
    hp_ratio = max(0.0, min(1.0, hp / max_hp))
    readiness = _number(_value(mon, 'matchup_readiness', _value(mon, 'readiness_score')), 0.0)
    power = _power(mon)
    pp = _usable_pp(mon)
    coverage = _coverage(mon)
    roles = _roles(mon)
    evolution = _number(_value(mon, 'evolution_potential'), 0.0)
    training = _number(_value(mon, 'training_investment'), sum(_sequence(_value(mon, 'stat_exp'))))
    cost = max(0.0, opponent_level - level) + max(0.0, READY - readiness) / 10
    reasons = []
    if level < opponent_level:
        reasons.append('below the upcoming opponent level')
    if hp_ratio < READY_HP:
        reasons.append('below the existing HP readiness threshold')
    if pp == 0:
        reasons.append('has no usable PP')
    if readiness and readiness < READY:
        reasons.append('below the existing matchup readiness threshold')
    prior = sum(_number(row.get('weight'), 0) for row in knowledge_priors
                if isinstance(row, Mapping) and row.get('species') == _value(mon, 'species')
                and row.get('validation_status') == 'verified')
    capable = (level >= opponent_level + CAPABLE_LEVEL_MARGIN and hp_ratio >= READY_HP
               and pp > 0 and power + prior > 0 and (readiness >= READY or not readiness))
    protected = bool(_value(mon, 'protected')) or bool(_value(mon, 'starter')) or bool(_value(mon, 'hm_protected'))
    return PokemonEvaluation(
        index, _value(mon, 'species'), level, round(power + prior, 4), readiness, pp, round(hp_ratio, 4),
        tuple(sorted(coverage)), tuple(sorted(roles)), evolution, training, round(cost, 4), capable,
        protected, source, tuple(reasons))


def evaluate_team(*, party: Iterable[Any], storage: Iterable[Any] = (), mode: str = STRATEGIC_TRAINER_MODE,
                  game_version: str | None = 'red', opponent_level: int = 0, required_roles: Iterable[str] = (),
                  knowledge_priors: Iterable[Mapping[str, Any]] = ()) -> TeamEvaluation:
    """Return a stable advisory snapshot.  Original mode returns no advice."""
    if mode == ORIGINAL_MODE:
        return TeamEvaluation(ORIGINAL_MODE, game_version, False,
                              explanation='Original mode does not apply strategic evaluation.')
    if mode != STRATEGIC_TRAINER_MODE:
        raise ValueError(f'Unknown strategy mode: {mode}')
    if game_version not in (None, 'red'):
        return TeamEvaluation(mode, game_version, False,
                              explanation='Strategic Trainer evaluation is available only for Pokemon Red.')
    priors = tuple(knowledge_priors)
    members = tuple(_evaluate(mon, i, 'party', opponent_level, required_roles, priors)
                    for i, mon in enumerate(party))
    alternatives = tuple(_evaluate(mon, i, 'storage', opponent_level, required_roles, priors)
                         for i, mon in enumerate(storage))
    species_counts = Counter(member.species for member in members)
    duplicates = tuple(sorted((species for species, count in species_counts.items() if count > 1), key=str))
    coverage = frozenset(item for member in members for item in member.roles)
    offensive = frozenset(item for member in members for item in member.offensive_coverage)
    required = frozenset(required_roles)
    missing = tuple(sorted(required - coverage, key=str))
    protected = tuple(member.species for member in members if member.protected)
    capable = sum(member.capable_fighter for member in members)
    recommendations = []
    for role in missing:
        candidates = [candidate for candidate in alternatives if role in candidate.roles]
        if candidates:
            candidate = max(candidates, key=lambda row: (row.battle_effectiveness, -row.training_cost, str(row.species)))
            recommendations.append(AdvisoryRecommendation(
                'pc_replacement', candidate.species, f'adds missing role {role}',
                candidate.training_cost, round(candidate.battle_effectiveness, 4)))
    for candidate in alternatives:
        improvement = len((set(candidate.roles) | set(coverage)) - set(coverage))
        if improvement and candidate.species not in duplicates:
            recommendations.append(AdvisoryRecommendation(
                'training_opportunity', candidate.species, 'adds role coverage without duplicating the party',
                candidate.training_cost, float(improvement)))
    recommendations.sort(key=lambda row: (-row.benefit, row.estimated_cost, str(row.species)))
    return TeamEvaluation(
        mode, game_version, True, members, capable, tuple(sorted(coverage, key=str)),
        tuple(sorted(offensive, key=str)), missing, duplicates, protected, alternatives,
        tuple((candidate.species, round(len(set(candidate.roles) - set(coverage)), 4))
              for candidate in alternatives),
        tuple((candidate.species, round(candidate.battle_effectiveness - min(
            (member.battle_effectiveness for member in members if not member.protected), default=0), 4))
              for candidate in alternatives), tuple(recommendations[:MAX_RECOMMENDATIONS]),
        f'{capable} capable fighter(s), {len(coverage)} role(s), {len(missing)} missing role(s).')
