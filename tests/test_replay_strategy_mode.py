"""Replay mode selection and policy activation regressions."""

from types import SimpleNamespace

from pokesim import config
from pokesim.adapter import Gen1Adapter
from pokesim.policies import make_policy
from pokesim.replay import audit


def test_audit_replay_defaults_to_original(monkeypatch):
    captured = {}

    def fake_run(args):
        captured['mode'] = args.strategy_mode
        return {}

    monkeypatch.setattr(audit, 'run_one', fake_run)
    audit.main(['run', 'rom.gb', 'checkpoint.state', '10', 'out.json'])
    assert captured['mode'] == 'original'


def test_audit_replay_accepts_strategic_trainer(monkeypatch):
    captured = {}

    def fake_run(args):
        captured['mode'] = args.strategy_mode
        return {}

    monkeypatch.setattr(audit, 'run_one', fake_run)
    audit.main(['run', 'rom.gb', 'checkpoint.state', '10', 'out.json',
                '--strategy-mode', 'strategic_trainer'])
    assert captured['mode'] == 'strategic_trainer'


def test_policy_factory_activates_validated_strategy_mode(monkeypatch):
    monkeypatch.setattr(config, 'STRATEGY', {'mode': 'strategic_trainer'}, raising=False)
    policy = make_policy('strategic', seed=7)
    assert policy.strategy_mode == 'strategic_trainer'


def test_gen1_replay_adapter_passes_mode_and_keeps_old_callers_original(monkeypatch):
    calls = []

    class FakePolicy:
        def __init__(self, seed, strategy_mode):
            calls.append((seed, strategy_mode))
            self.collection = SimpleNamespace(version=None, wild=None)

    monkeypatch.setattr('pokesim.policies.strategic.StrategicPolicy', FakePolicy)
    monkeypatch.setattr('pokesim.planning.cost.wild_odds', lambda rom, version: ())
    monkeypatch.setattr('pokesim.tm_shop.cartridge_data', lambda raw: ({}, {}))
    adapter = Gen1Adapter.__new__(Gen1Adapter)
    adapter.version = 'red'
    adapter.rom = SimpleNamespace(read_bytes=lambda: b'')

    adapter.new_policy(SimpleNamespace(strategy_mode='strategic_trainer'), 7)
    adapter.new_policy(SimpleNamespace(), 8)

    assert calls == [(7, 'strategic_trainer'), (8, 'original')]
