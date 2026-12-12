"""Read-only party replacement observations for checkpoint audits."""
from collections import Counter
from dataclasses import asdict, is_dataclass


def members(snapshot):
    from pokesim.trade.preferences import identity
    rows = [asdict(mon) if is_dataclass(mon) else vars(mon).copy() for mon in snapshot.party]
    return [{**row, 'identity': identity(row)} for row in rows]


class PartyAudit:
    def __init__(self, policy, snapshot):
        self.policy = policy
        self.initial = members(snapshot)
        self.previous = self.initial
        self.storage = getattr(snapshot, 'storage_entries', lambda: [])()
        from pokesim.trade.preferences import identity
        self.locations_by_identity = {identity(row): 'storage' for row in self.storage if identity(row)}
        self.locations_by_identity.update({row['identity']: 'party' for row in self.initial if row['identity']})
        self.events = []
        self.skipped = Counter()
        self.attempts = Counter()
        self.decisions = len(getattr(policy, 'swap_decisions', ()))
        self.recovering = False
        self.locations = Counter()
        if hasattr(policy, 'replacement_audit'):
            policy.replacement_audit = self.record

    def record(self, event):
        if event['status'] == 'skipped':
            self.skipped.update(event['conditions'])
        else:
            if event['status'] == 'evaluated':
                self.attempts[event['phase']] += 1
            self.events.append(event)

    def observe(self, snapshot, frame):
        self.locations[str(getattr(snapshot, 'map', 'unknown'))] += 1
        current = members(snapshot)
        stored = getattr(snapshot, 'storage_entries', lambda: [])()
        from pokesim.trade.preferences import identity
        party_keys = {row['identity'] for row in current}
        # Keep the last confirmed location across intermediate cartridge writes.
        # Withdrawal can show a party copy before removing its storage copy.
        for location, rows in (('party', current), ('storage', stored)):
            for mon in rows:
                key = identity(mon)
                if key is None or (location == 'storage' and key in party_keys):
                    continue
                previous = self.locations_by_identity.get(key)
                if previous is not None and previous != location:
                    self.events.append({'status': 'deposit' if location == 'storage' else 'withdrawal',
                                        'frame': frame, 'individual': {**mon, 'identity': key}})
                self.locations_by_identity[key] = location
        self.previous = current
        self.storage = stored
        decisions = getattr(self.policy, 'swap_decisions', ())
        self.events.extend({'frame': frame, **row} for row in decisions[self.decisions:])
        self.decisions = len(decisions)
        pc = getattr(self.policy, 'pc', None)
        recovering = bool(pc and getattr(pc, 'recovery_required', False))
        if recovering and not self.recovering:
            self.events.append({'status': 'recovery_started', 'frame': frame,
                                'incoming': pc.incoming_identity, 'outgoing': pc.outgoing_identity})
        self.recovering = recovering

    def summary(self):
        pc = getattr(self.policy, 'pc', None)
        return {'evaluation_attempts': dict(self.attempts), 'skipped_eligibility': dict(self.skipped),
                'recommendations': dict(Counter('accepted' if row['accepted'] else 'rejected'
                                                for row in self.events if row['status'] == 'evaluated')),
                'counts': dict(Counter(row['status'] for row in self.events)), 'events': self.events,
                'initial_party': self.initial, 'final_party': self.previous,
                'observations_by_map': dict(self.locations),
                'pending_transaction': {key: getattr(pc, key, None) for key in
                                        ('species', 'storage_slot', 'incoming_identity',
                                         'outgoing_identity', 'recovery_required')}}
