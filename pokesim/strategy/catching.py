"""Explainable duplicate-capture advice for the Red Strategic Trainer mode."""

from dataclasses import asdict
from ..events import LEGENDARY_DEX
from ..strategy_data import SPECIES
from .team_evaluation import evaluate_team


def _record(mon):
    return dict(mon) if isinstance(mon, dict) else asdict(mon)


def duplicate_quality_upgrade(candidate_effectiveness, existing_effectiveness):
    """Compare a candidate with every known copy, returning no positive signal
    when either side has unknown effectiveness."""
    if not isinstance(candidate_effectiveness, (int, float)) or candidate_effectiveness <= 0:
        return None
    values = tuple(existing_effectiveness)
    known = [value for value in values
             if isinstance(value, (int, float)) and value > 0]
    if len(known) != len(values) or not known:
        return None
    return candidate_effectiveness - max(known)


def duplicate_capture_decision(snapshot, candidate, *, pc_worth, protected_species=()):
    """Return a bounded decision for an owned, non-exception encounter.

    The PC worth result remains authoritative for retention. The team evaluator supplies only the
    marginal strategic signal, so this function does not create a second storage oracle.
    """
    species = candidate.species
    data = SPECIES.get(species, {})
    dex = data.get('dex')
    existing = [_record(mon) for mon in snapshot.party]
    try:
        existing.extend(_record(mon) for mon in snapshot.storage_entries())
    except AttributeError:
        return {
            'accepted': False, 'species': species, 'existing_copies': None,
            'strategic_benefit': None, 'pc_worth': pc_worth, 'exception': 'unknown_storage',
            'reason': 'Reject duplicate because storage information is unavailable',
        }
    copies = sum(mon.get('species') == species for mon in existing)
    if dex not in getattr(snapshot, 'owned', ()):
        return {
            'accepted': True, 'species': species, 'existing_copies': copies,
            'strategic_benefit': None, 'pc_worth': pc_worth, 'exception': 'new_entry',
            'reason': 'Accept the new species entry',
        }
    if dex in LEGENDARY_DEX or getattr(snapshot, 'enemy_shiny', False):
        exception = 'unique_or_shiny'
        return {
            'accepted': True, 'species': species, 'existing_copies': copies,
            'strategic_benefit': None, 'pc_worth': pc_worth, 'exception': exception,
            'reason': 'Accept the protected unique or shiny encounter',
        }
    if not data or copies == 0:
        return {
            'accepted': False, 'species': species, 'existing_copies': copies,
            'strategic_benefit': None, 'pc_worth': pc_worth, 'exception': 'unknown_encounter',
            'reason': 'Reject duplicate because encounter data is incomplete',
        }

    party = []
    for mon in existing[:len(snapshot.party)]:
        row = dict(mon)
        row['protected'] = row.get('protected', False) or row.get('species') in protected_species
        party.append(row)
    storage = existing[len(snapshot.party):]
    baseline = evaluate_team(party=party, storage=storage, game_version='red')
    candidate_row = _record(candidate)
    candidate_row['protected'] = False
    with_candidate = evaluate_team(party=party, storage=[*storage, candidate_row], game_version='red')
    candidate_eval = with_candidate.pc_alternatives[-1]
    benefit = with_candidate.replacement_benefit[-1][1]
    copy_powers = [row.battle_effectiveness for row in (*baseline.members, *baseline.pc_alternatives)
                   if row.species == species]
    quality_upgrade = duplicate_quality_upgrade(candidate_eval.battle_effectiveness, copy_powers)
    quality_signal = quality_upgrade if quality_upgrade is not None else 0
    new_roles = set(candidate_eval.roles) - set(baseline.role_coverage)
    new_offense = set(candidate_eval.offensive_coverage) - set(baseline.offensive_coverage)
    strategic_benefit = round(max(benefit, 0) + len(new_roles) + len(new_offense) + max(quality_signal, 0) / 100, 4)
    accepted = bool(pc_worth) and strategic_benefit > 0
    if accepted:
        reason = 'Accept duplicate because PC worth and marginal team benefit are positive'
    elif not pc_worth:
        reason = 'Reject duplicate because the existing PC worth oracle does not retain it'
    else:
        reason = 'Reject duplicate because it adds no measurable team benefit'
    return {
        'accepted': accepted, 'species': species, 'existing_copies': copies,
        'strategic_benefit': strategic_benefit, 'pc_worth': pc_worth,
        'exception': 'none', 'reason': reason,
    }
