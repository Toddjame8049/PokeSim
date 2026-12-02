"""Read-only reporting helpers built from the existing Red snapshot decoder."""
from __future__ import annotations

from pokesim.ram import LEADERS, HALL_OF_FAME_MAP
from pokesim.strategy_data import event_set


GYM_LEADER_FLAGS = (
    'EVENT_BEAT_BROCK', 'EVENT_BEAT_MISTY', 'EVENT_BEAT_LT_SURGE', 'EVENT_BEAT_ERIKA',
    'EVENT_BEAT_KOGA', 'EVENT_BEAT_SABRINA', 'EVENT_BEAT_BLAINE', 'EVENT_BEAT_VIRIDIAN_GYM_GIOVANNI',
)
ELITE_FOUR_FLAGS = {
    'Lorelei': 'EVENT_BEAT_LORELEIS_ROOM_TRAINER_0',
    'Bruno': 'EVENT_BEAT_BRUNOS_ROOM_TRAINER_0',
    'Agatha': 'EVENT_BEAT_AGATHAS_ROOM_TRAINER_0',
    'Lance': 'EVENT_BEAT_LANCE',
}


def _flag_report(flags: bytes, names: tuple[str, ...] | list[str] | dict[str, str]) -> dict[str, bool]:
    items = names.items() if isinstance(names, dict) else zip(names, names)
    return {label: event_set(flags, flag) for label, flag in items}


def report(snapshot) -> dict:
    """Return a JSON-safe state report without reading or writing emulator memory."""
    state = snapshot.to_dict()
    gym_leaders = _flag_report(snapshot.event_flags, dict(zip(LEADERS, GYM_LEADER_FLAGS)))
    elite_four = _flag_report(snapshot.event_flags, ELITE_FOUR_FLAGS)
    champion = event_set(snapshot.event_flags, 'EVENT_BEAT_CHAMPION_RIVAL')
    state.update({
        'badge_count': len(snapshot.badge_list),
        'gym_leader_victories': gym_leaders,
        'league': {
            'elite_four_victories': elite_four,
            'champion_victory': champion,
            'hall_of_fame_count': snapshot.hall_of_fame_count,
            'hall_of_fame_completed': snapshot.hall_of_fame_count > 0 or snapshot.map == HALL_OF_FAME_MAP,
        },
    })
    return state
