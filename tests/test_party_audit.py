from dataclasses import asdict, replace
from types import SimpleNamespace

from pokesim.ram import PartyMon
from pokesim.replay.party_audit import PartyAudit
from pokesim.trade.preferences import identity


def snapshot(party, storage):
    return SimpleNamespace(party=party, storage_entries=lambda: storage)


def test_audit_counts_decisions_and_exact_transfers_without_counting_capture_or_evolution():
    outgoing = PartyMon(0x99, 30, 30, 16, 'BULBASAUR', trainer_id=123, dvs=(10,) * 5)
    incoming = replace(outgoing, dvs=(9,) * 5)
    pc = SimpleNamespace(species=0x99, incoming_identity=identity(asdict(incoming)),
                         outgoing_identity=identity(asdict(outgoing)), recovery_required=False)
    policy = SimpleNamespace(pc=pc, swap_decisions=[], replacement_audit=None)
    audit = PartyAudit(policy, snapshot((outgoing,), [asdict(incoming)]))
    policy.replacement_audit({'status': 'skipped', 'conditions': ['pc_access', 'priority']})
    policy.replacement_audit({'status': 'evaluated', 'phase': 'selection', 'accepted': True,
                              'incoming_identity': pc.incoming_identity, 'expected_team_benefit': 42})
    policy.replacement_audit({'status': 'evaluated', 'phase': 'revalidation', 'accepted': False,
                              'reason': 'meaningful net improvement threshold not met'})
    audit.observe(snapshot((), [asdict(incoming), asdict(outgoing)]), 1)
    audit.observe(snapshot((incoming,), [asdict(outgoing)]), 2)
    audit.observe(snapshot((replace(incoming, species=0x09),), [asdict(outgoing)]), 3)
    summary = audit.summary()
    assert summary['counts']['deposit'] == summary['counts']['withdrawal'] == 1
    assert summary['evaluation_attempts'] == {'selection': 1, 'revalidation': 1}
    assert summary['recommendations'] == {'accepted': 1, 'rejected': 1}
    assert summary['skipped_eligibility'] == {'pc_access': 1, 'priority': 1}
    transfers = [row for row in summary['events'] if 'individual' in row]
    assert [row['individual']['identity'] for row in transfers] == [pc.outgoing_identity, pc.incoming_identity]
    captured = replace(incoming, dvs=(8,) * 5)
    audit.observe(snapshot((incoming, captured), [asdict(outgoing)]), 4)
    assert audit.summary()['counts']['withdrawal'] == 1


def test_audit_observes_recovery_and_cleared_transaction():
    mon = PartyMon(0x99, 30, 30, 16, 'BULBASAUR', trainer_id=123, dvs=(10,) * 5)
    pc = SimpleNamespace(species=1, recovery_required=True, incoming_identity='incoming',
                         outgoing_identity=identity(asdict(mon)))
    policy = SimpleNamespace(pc=pc, swap_decisions=[], replacement_audit=None)
    audit = PartyAudit(policy, snapshot((), [asdict(mon)]))
    audit.observe(snapshot((), [asdict(mon)]), 1)
    policy.swap_decisions.append({'status': 'recovered', 'outgoing': pc.outgoing_identity})
    pc.species = pc.incoming_identity = pc.outgoing_identity = None
    pc.recovery_required = False
    audit.observe(snapshot((mon,), []), 2)
    audit.observe(snapshot((mon,), []), 3)
    assert audit.summary()['counts'] == {'recovery_started': 1, 'withdrawal': 1, 'recovered': 1}
    assert audit.summary()['pending_transaction']['species'] is None


def test_audit_waits_for_storage_confirmation_across_partial_cartridge_writes():
    mon = PartyMon(0x99, 30, 30, 16, 'BULBASAUR', trainer_id=123, dvs=(10,) * 5)
    audit = PartyAudit(SimpleNamespace(), snapshot((mon,), []))
    audit.observe(snapshot((), []), 1)
    assert audit.summary()['counts'] == {}
    audit.observe(snapshot((), [asdict(mon)]), 2)
    audit.observe(snapshot((mon,), [asdict(mon)]), 3)
    audit.observe(snapshot((mon,), []), 4)
    assert audit.summary()['counts'] == {'deposit': 1, 'withdrawal': 1}
