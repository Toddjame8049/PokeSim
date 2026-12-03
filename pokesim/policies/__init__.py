from ..runtime.policy import Action, Policy, PolicyContext
from .guided_random import GuidedRandomPolicy
from .smart_random import SmartRandomPolicy
from .strategic import StrategicPolicy

POLICIES = {"guided_random": GuidedRandomPolicy, "smart_random": SmartRandomPolicy, "strategic": StrategicPolicy}
__all__ = ["Action", "Policy", "PolicyContext", "POLICIES", "make_policy"]


def make_policy(name: str, seed=None) -> Policy:
    if name == 'strategic':
        from .. import config
        strategy = getattr(config, 'STRATEGY', None) or {}
        return POLICIES[name](seed=seed, strategy_mode=strategy.get('mode', 'original'))
    return POLICIES[name](seed=seed)
