"""Deterministic, advisory team evaluation for Strategic Trainer mode.

This module reports opportunities only.  It does not create goals, change a
party, catch a Pokemon, or alter the existing policy.  Mechanical estimates
are delegated to the existing battle-power and readiness modules when a full
game record is available.  Snapshot fields are accepted so read-only tools can
inspect checkpoints without constructing a second game-state model.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass, replace
from typing import Any, Iterable, Mapping

from pokecore.identity import same as same_identity

from ..battle_power import battle_power
from ..pokemon import TYPES, stored_strength
from ..trade.preferences import identity as canonical_identity
from ..strategy_data import MOVES, SPECIES
from ..planning.readiness import READY, READY_HP
from ..policies.battle import HM_MOVES, effectiveness
from ..policies.collection import EVOS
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
    moves, pp = _sequence(_value(mon, 'moves')), _sequence(_value(mon, 'pp'))
    covered = set(str(item).upper() for item in _sequence(_value(mon, 'move_types')))
    for mid, remaining in zip(moves, pp):
        move = MOVES.get(mid)
        if remaining and move and (move.get('power') or move.get('name') in {'SEISMIC_TOSS', 'NIGHT_SHADE', 'SONICBOOM', 'DRAGON_RAGE', 'SUPER_FANG', 'PSYWAVE'}):
            covered.add(TYPES.get(move['type'], f'TYPE_{move["type"]}').upper())
    return frozenset(covered)


def _usable_moves(mon):
    moves, pp = _sequence(_value(mon, 'moves')), _sequence(_value(mon, 'pp'))
    if not pp:
        return ()
    names = []
    for mid, remaining in zip(moves, pp):
        if remaining and mid in MOVES:
            names.append(str(MOVES[mid].get('name', f'MOVE_{mid}')))
    return tuple(names)


def _roles(mon):
    return frozenset(str(item) for item in _sequence(_value(mon, 'roles')))


def _usable_pp(mon):
    pp = _sequence(_value(mon, 'pp'))
    if not pp:
        return None
    return sum(max(0, int(value)) for value in pp if isinstance(value, (int, float)))


def _evolution_opportunities(mon):
    species = _value(mon, 'species')
    return tuple({'species': row['species'], 'method': row['method'], 'requirement': row.get('requirement')}
                 for row in EVOS.get(species, ()))


def _derived_roles(mon):
    roles = set(_roles(mon))
    for typ in _value(mon, 'types', ()) or ():
        roles.add(f'type:{TYPES.get(typ, f"TYPE_{typ}").lower()}')
    moves = _sequence(_value(mon, 'moves'))
    pp = _sequence(_value(mon, 'pp'))
    for index, mid in enumerate(moves):
        remaining = pp[index] if index < len(pp) else 1
        if mid not in MOVES:
            continue
        if mid in HM_MOVES:
            roles.add(f'hm:{MOVES[mid]["name"].lower()}')
        if remaining and MOVES[mid].get('power'):
            roles.add('fighter')
    if _evolution_opportunities(mon):
        roles.add('evolution')
    return frozenset(roles)


def _replacement_benefit(candidate, members, coverage, offensive):
    replaceable = [member for member in members if not member.protected]
    if not replaceable:
        return 0.0
    best = None
    for member in replaceable:
        remaining = [row for row in members if row is not member]
        remaining_roles = {role for row in remaining for role in row.roles}
        remaining_offense = {typ for row in remaining for typ in row.offensive_coverage}
        lost_roles = set(member.roles) - remaining_roles - set(candidate.roles)
        new_roles = (remaining_roles | set(candidate.roles)) - set(coverage)
        new_offense = (remaining_offense | set(candidate.offensive_coverage)) - set(offensive)
        capable_delta = int(candidate.capable_fighter) - int(member.capable_fighter)
        score = len(new_roles) + len(new_offense) + capable_delta - 2 * len(lost_roles)
        score += (candidate.battle_effectiveness - member.battle_effectiveness) / 100
        best = score if best is None else max(best, score)
    return round(best, 4)


@dataclass(frozen=True)
class PokemonEvaluation:
    index: int
    species: Any
    level: int
    battle_effectiveness: float
    matchup_readiness: float | None
    usable_pp: int | None
    usable_moves: tuple[str, ...]
    hp_ratio: float | None
    offensive_coverage: tuple[str, ...]
    roles: tuple[str, ...]
    evolution_potential: float
    evolution_opportunities: tuple[Any, ...]
    training_investment: float
    training_cost: float
    training_cost_basis: str
    capable_fighter: bool
    protected: bool
    source: str
    reasons: tuple[str, ...] = ()
    identity: Any = None
    storage_slot: tuple[Any, Any] | None = None


@dataclass(frozen=True)
class PartyReplacementRecommendation:
    """One concrete, read-only party replacement decision."""

    accepted: bool
    incoming: PokemonEvaluation | None
    outgoing: PokemonEvaluation | None
    incoming_identity: Any = None
    outgoing_identity: Any = None
    incoming_storage_slot: tuple[Any, Any] | None = None
    expected_team_benefit: float = 0.0
    roles_gained: tuple[str, ...] = ()
    roles_lost: tuple[str, ...] = ()
    protection_checks: tuple[str, ...] = ()
    estimated_cost: float = 0.0
    reason: str = ''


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
    missing_roles: tuple[str, ...] = ()
    duplicate_species: tuple[Any, ...] = ()
    protected_members: tuple[Any, ...] = ()
    pc_alternatives: tuple[PokemonEvaluation, ...] = ()
    marginal_team_improvement: tuple[tuple[Any, float], ...] = ()
    replacement_benefit: tuple[tuple[Any, float], ...] = ()
    recommendations: tuple[AdvisoryRecommendation, ...] = ()
    explanation: str = ''

    def as_dict(self):
        return asdict(self)


def _team_weaknesses(members):
    """Return attack types that are weaknesses for every known team member."""
    typed = [tuple(_value(mon, 'types')) for mon in members if _value(mon, 'types')]
    if not typed:
        return ()
    attack_types = sorted({move.get('type') for move in MOVES.values() if move.get('power')})
    weak = []
    for attack_type in attack_types:
        if all(effectiveness(attack_type, types) > 1 for types in typed):
            weak.append(TYPES.get(attack_type, f'TYPE_{attack_type}').upper())
    return tuple(weak)


def _snapshot_mon(mon):
    data = dict(mon) if isinstance(mon, Mapping) else asdict(mon)
    data['identity'] = canonical_identity(data) or data.get('identity')
    if not data.get('types'):
        data['types'] = tuple(SPECIES.get(data.get('species'), {}).get('types', ()))
    if not data.get('dvs') or not data.get('stat_exp'):
        return data
    data['types'] = tuple(data.get('types') or SPECIES.get(data.get('species'), {}).get('types', ()))
    strength = stored_strength(data)
    stats = strength.get('calculated_stats') or {}
    if 'HP' in stats:
        data['max_hp'] = stats['HP']
    data.update({key.lower(): value for key, value in stats.items() if key != 'HP'})
    data['battle_power'] = strength.get('power')
    return data


def evaluate_snapshot(snapshot, *, game_version='red', opponent_bit=None, knowledge_priors=()):
    """Adapt an existing Red snapshot into the advisory evaluator.

    The adapter is read-only.  It asks the existing readiness and PC-worth
    code for their current views and never mutates the snapshot or storage.
    """
    if game_version != 'red':
        return TeamEvaluation(STRATEGIC_TRAINER_MODE, game_version, False,
                              explanation='Strategic Trainer evaluation is available only for Pokemon Red.')
    from ..policies.team import OPPONENTS, next_opponent, readiness, release_rated, stays_in_party

    bit = opponent_bit or next_opponent(snapshot)
    readiness_report = readiness(snapshot, bit)
    opponent_level = OPPONENTS.get(bit, ('unknown', '', 0))[2]
    party = []
    party_moves = [set(_sequence(_value(mon, 'moves'))) for mon in snapshot.party]
    for index, mon in enumerate(snapshot.party):
        row = _snapshot_mon(mon)
        member = next((item for item in readiness_report.get('members', ()) if item.get('index') == index), None)
        if member is not None:
            row['matchup_readiness'] = member.get('score')
            row['usable_pp'] = member.get('pp')
        row['protected'] = stays_in_party(snapshot, mon)
        hm_moves = set(_sequence(_value(mon, 'moves'))) & HM_MOVES
        row['hm_protected'] = bool(hm_moves and any(hm_moves - other for j, other in enumerate(party_moves) if j != index))
        party.append(row)
    storage = [_snapshot_mon(mon) for mon in snapshot.storage_entries()]
    try:
        rated = release_rated(snapshot)
    except (KeyError, TypeError, ValueError, AttributeError):
        rated = ()
    rated_by_slot = {row.entry.slot: row for row in rated}
    for row, mon in zip(storage, snapshot.storage_entries()):
        rated_row = rated_by_slot.get((_value(mon, 'box'), _value(mon, 'position')))
        if rated_row is not None:
            row['pc_score'] = rated_row.score
            row['pc_status'] = rated_row.status
            row['protected'] = rated_row.status != 'spare'
            row['pc_reason'] = rated_row.reason
    result = evaluate_team(
        party=party, storage=storage, game_version=game_version, opponent_level=opponent_level,
        required_roles=('fighter',), knowledge_priors=knowledge_priors)
    return replace(
        result,
        defensive_weaknesses=_team_weaknesses(party),
        explanation=f'{result.explanation} Existing readiness: {readiness_report.get("status", "unknown")}. '
                    f'Existing opponent: {readiness_report.get("opponent", "unknown")}.')


def _evaluate(mon, index, source, opponent_level, required_roles, knowledge_priors=()):
    level = int(_number(_value(mon, 'level'), 0))
    hp_value, max_hp_value = _value(mon, 'hp'), _value(mon, 'max_hp')
    hp_ratio = None
    if isinstance(hp_value, (int, float)) and isinstance(max_hp_value, (int, float)) and max_hp_value > 0:
        hp_ratio = max(0.0, min(1.0, hp_value / max_hp_value))
    readiness_value = _value(mon, 'matchup_readiness', _value(mon, 'readiness_score'))
    readiness = float(readiness_value) if isinstance(readiness_value, (int, float)) else None
    power = _power(mon)
    pp = _usable_pp(mon)
    usable_moves = _usable_moves(mon)
    coverage = _coverage(mon)
    roles = _derived_roles(mon)
    evolution_opportunities = _evolution_opportunities(mon)
    evolution = _number(_value(mon, 'evolution_potential'), float(len(evolution_opportunities)))
    training = _number(_value(mon, 'training_investment'), sum(_sequence(_value(mon, 'stat_exp'))))
    cost = max(0.0, opponent_level - level)
    if readiness is not None:
        cost += max(0.0, READY - readiness) / 10
    reasons = []
    if level < opponent_level:
        reasons.append('below the upcoming opponent level')
    if hp_ratio is None:
        reasons.append('HP data is unavailable')
    elif hp_ratio < READY_HP:
        reasons.append('below the existing HP readiness threshold')
    if pp is None:
        reasons.append('PP data is unavailable')
    elif pp == 0:
        reasons.append('has no usable PP')
    if readiness is None:
        reasons.append('matchup readiness is unavailable')
    elif readiness < READY:
        reasons.append('below the existing matchup readiness threshold')
    prior = sum(_number(row.get('weight'), 0) for row in knowledge_priors
                if isinstance(row, Mapping) and row.get('species') == _value(mon, 'species')
                and row.get('validation_status') == 'verified')
    capable = (hp_ratio is not None and hp_ratio >= READY_HP and pp is not None and pp > 0
               and power + prior > 0 and readiness is not None and readiness >= READY)
    protected = bool(_value(mon, 'protected')) or bool(_value(mon, 'starter')) or bool(_value(mon, 'hm_protected'))
    return PokemonEvaluation(
        index=index, species=_value(mon, 'species'), level=level,
        battle_effectiveness=round(power + prior, 4), matchup_readiness=readiness,
        usable_pp=pp, usable_moves=usable_moves,
        hp_ratio=None if hp_ratio is None else round(hp_ratio, 4),
        offensive_coverage=tuple(sorted(coverage)), roles=tuple(sorted(roles)),
        evolution_potential=evolution, evolution_opportunities=evolution_opportunities,
        training_investment=training, training_cost=round(cost, 4),
        training_cost_basis=str(_value(mon, 'training_cost_basis', 'estimated_levels_and_readiness')),
        capable_fighter=capable, protected=protected, source=source,
        reasons=tuple(reasons),
        identity=_value(mon, 'identity', _value(mon, 'uid', _value(mon, 'id'))),
        storage_slot=(
            (_value(mon, 'box'), _value(mon, 'position'))
            if source == 'storage' and _value(mon, 'box') is not None
            and _value(mon, 'position') is not None else None))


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
    party = tuple(party)
    storage = tuple(storage)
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
    candidate_benefits = tuple(
        _replacement_benefit(candidate, members, coverage, offensive)
        for candidate in alternatives)
    candidate_improvements = tuple(
        round(
            len((set(candidate.roles) | set(coverage)) - set(coverage))
            + len((set(candidate.offensive_coverage) | set(offensive)) - set(offensive)), 4)
        for candidate in alternatives)
    seen_recommendations = set()
    for role in missing:
        candidates = [candidate for candidate in alternatives if role in candidate.roles and not candidate.protected]
        if candidates:
            candidate_index = alternatives.index(max(candidates, key=lambda row: (
                row.battle_effectiveness, -row.training_cost, str(row.species))))
            candidate = alternatives[candidate_index]
            recommendation_key = ('pc_replacement', candidate.species, role)
            if recommendation_key not in seen_recommendations:
                seen_recommendations.add(recommendation_key)
                recommendations.append(AdvisoryRecommendation(
                    'pc_replacement', candidate.species, f'adds missing role {role}',
                    candidate.training_cost, round(candidate.battle_effectiveness, 4)))
    for candidate_index, candidate in enumerate(alternatives):
        improvement = candidate_improvements[candidate_index]
        benefit = candidate_benefits[candidate_index]
        existing_species = species_counts.get(candidate.species, 0)
        if (improvement and benefit > 0 and not candidate.protected and
                (not existing_species or candidate.battle_effectiveness > max(
                (member.battle_effectiveness for member in members if member.species == candidate.species), default=0))):
            recommendation_key = ('training_opportunity', candidate.species)
            if recommendation_key not in seen_recommendations:
                seen_recommendations.add(recommendation_key)
                recommendations.append(AdvisoryRecommendation(
                    'training_opportunity', candidate.species, 'adds role coverage without duplicating the party',
                    candidate.training_cost, float(improvement)))
    recommendations.sort(key=lambda row: (-row.benefit, row.estimated_cost, str(row.species)))
    return TeamEvaluation(
        mode, game_version, True, members, capable, tuple(sorted(coverage, key=str)),
        tuple(sorted(offensive, key=str)), _team_weaknesses(tuple(party)), missing, duplicates, protected, alternatives,
        tuple((candidate.species, candidate_improvements[i]) for i, candidate in enumerate(alternatives)),
        tuple((candidate.species, candidate_benefits[i]) for i, candidate in enumerate(alternatives)),
        tuple(recommendations[:MAX_RECOMMENDATIONS]),
        f'{capable} capable fighter(s), {len(coverage)} role(s), {len(missing)} missing role(s).')


def evaluate_party_replacement(*, party: Iterable[Any], storage: Iterable[Any] = (),
                               opponent_level: int = 0, required_roles: Iterable[str] = (),
                               owner_preferences: Iterable[Any] | Mapping[Any, Any] = (),
                               game_version: str | None = 'red',
                               mode: str = STRATEGIC_TRAINER_MODE,
                               minimum_benefit: float = 0.5) -> PartyReplacementRecommendation:
    """Choose the best concrete PC-to-party swap, without executing it.

    The comparison scores the complete resulting team for every incoming storage
    slot and every unprotected party slot.  A missing effectiveness estimate is
    neutral rather than positive evidence, and protected storage is not treated as
    withdrawable merely because it is a good candidate.
    """
    if mode == ORIGINAL_MODE:
        return PartyReplacementRecommendation(False, None, None,
                                              reason='Original mode does not apply strategic replacement evaluation.')
    if mode != STRATEGIC_TRAINER_MODE:
        raise ValueError(f'Unknown strategy mode: {mode}')
    if game_version not in (None, 'red'):
        return PartyReplacementRecommendation(False, None, None,
                                              reason='Strategic Trainer replacement evaluation is available only for Pokemon Red.')
    party_rows, storage_rows = tuple(party), tuple(storage)
    baseline = evaluate_team(party=party_rows, storage=storage_rows, opponent_level=opponent_level,
                             required_roles=required_roles, game_version=game_version)
    preference_keys = set(owner_preferences.keys()) if isinstance(owner_preferences, Mapping) else set(owner_preferences)
    required = frozenset(required_roles)

    def team_score(members):
        roles = set().union(*(set(member.roles) for member in members)) if members else set()
        offense = set().union(*(set(member.offensive_coverage) for member in members)) if members else set()
        capable = sum(member.capable_fighter for member in members)
        readiness = sum(member.matchup_readiness or 0 for member in members)
        effectiveness_score = sum(member.battle_effectiveness for member in members)
        return effectiveness_score + 10 * len(roles) + 8 * len(offense) + 15 * capable + readiness / 20

    baseline_score = team_score(baseline.members)
    best = None
    for candidate_index, candidate_raw in enumerate(storage_rows):
        candidate = baseline.pc_alternatives[candidate_index]
        pc_status = _value(candidate_raw, 'pc_status')
        candidate_protected = candidate.protected or (pc_status is not None and pc_status != 'spare')
        candidate_identity = candidate.identity if candidate.identity is not None else candidate_index
        slot = candidate.storage_slot or (candidate_index, None)
        if candidate_protected:
            continue
        for outgoing_index, outgoing in enumerate(baseline.members):
            protection = []
            if outgoing.protected:
                protection.append('outgoing Pokemon is protected')
            if any((outgoing.identity == key or same_identity(outgoing.identity, key))
                   for key in preference_keys):
                protection.append('owner preference protects outgoing Pokemon')
            remaining = [member for index, member in enumerate(baseline.members) if index != outgoing_index]
            remaining_roles = set().union(*(set(member.roles) for member in remaining)) if remaining else set()
            lost_required = (set(outgoing.roles) & required) - set(candidate.roles) - remaining_roles
            if lost_required:
                protection.append('required role would be lost: ' + ', '.join(sorted(lost_required)))
            hm_roles = {role for role in outgoing.roles if role.startswith('hm:')}
            lost_hm = hm_roles - set(candidate.roles) - remaining_roles
            if lost_hm:
                protection.append('required HM coverage would be lost: ' + ', '.join(sorted(lost_hm)))
            if protection:
                continue
            resulting = tuple(remaining + [candidate])
            benefit = round(team_score(resulting) - baseline_score, 4)
            roles_gained = tuple(sorted(set(candidate.roles) - set().union(*(set(row.roles) for row in remaining))))
            roles_lost = tuple(sorted(set(outgoing.roles) - set().union(*(set(row.roles) for row in remaining + [candidate]))))
            cost = round(candidate.training_cost + max(0.0, -_number(_value(candidate_raw, 'pc_score'), 0.0)), 4)
            key = (benefit, -cost, -candidate_index, -outgoing_index)
            if best is None or key > best[0]:
                best = (key, candidate, outgoing, candidate_identity, slot, benefit,
                        roles_gained, roles_lost, cost)
    if best is None:
        return PartyReplacementRecommendation(False, None, None,
                                              reason='Retain current party because no eligible protected-safe replacement exists.')
    _, candidate, outgoing, incoming_identity, slot, benefit, gained, lost, cost = best
    if benefit < minimum_benefit:
        return PartyReplacementRecommendation(False, candidate, outgoing, incoming_identity,
                                              outgoing.identity, slot, benefit, gained, lost,
                                              ('meaningful net improvement threshold not met',), cost,
                                              'Retain current party because the best eligible replacement does not provide meaningful net improvement.')
    return PartyReplacementRecommendation(True, candidate, outgoing, incoming_identity,
                                          outgoing.identity, slot, benefit, gained, lost,
                                          ('incoming storage is eligible', 'outgoing protections passed'), cost,
                                          'Accept replacement because the resulting complete team improves materially.')
