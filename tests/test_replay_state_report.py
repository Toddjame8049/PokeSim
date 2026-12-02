from types import SimpleNamespace

from pokesim.replay.state_report import report


def snapshot(*, flags=b'', badges=0, hof=0, map_id=5):
    return SimpleNamespace(
        event_flags=flags,
        badge_list=[name for bit, name in enumerate(
            ('Boulder', 'Cascade', 'Thunder', 'Rainbow', 'Soul', 'Marsh', 'Volcano', 'Earth'))
                    if badges & (1 << bit)],
        hall_of_fame_count=hof,
        map=map_id,
        to_dict=lambda: {'badges': [], 'items': [], 'party': []},
    )


def flag(*names):
    from pokesim.strategy_data import EVENTS
    data = bytearray(max(EVENTS.values()) // 8 + 1)
    for name in names:
        index = EVENTS[name]
        data[index // 8] |= 1 << (index % 8)
    return bytes(data)


def test_reports_badges_gym_leaders_and_league_flags_from_existing_events():
    state = report(snapshot(flags=flag('EVENT_BEAT_BROCK', 'EVENT_BEAT_LANCE', 'EVENT_BEAT_CHAMPION_RIVAL'),
                            badges=0b101, hof=1))

    assert state['badge_count'] == 2
    assert state['gym_leader_victories']['Brock'] is True
    assert state['gym_leader_victories']['Lt. Surge'] is False
    assert state['league']['elite_four_victories']['Lance'] is True
    assert state['league']['elite_four_victories']['Lorelei'] is False
    assert state['league']['champion_victory'] is True
    assert state['league']['hall_of_fame_completed'] is True


def test_hall_of_fame_map_is_a_completion_signal_without_a_counter():
    from pokesim.ram import HALL_OF_FAME_MAP
    state = report(snapshot(map_id=HALL_OF_FAME_MAP))
    assert state['league']['hall_of_fame_completed'] is True
