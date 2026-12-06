"""Thread-safe immutable policy version registry."""

import threading
from typing import Dict, Optional

from voiceguard.models.policy import PolicyDefinition
from voiceguard.policies.defaults import get_default_policy


class PolicyRegistry:
    """Stores immutable PolicyDefinition snapshots keyed by policy_version."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._policies: Dict[str, PolicyDefinition] = {
            "2026.1.0": get_default_policy("2026.1.0"),
        }

    def register(self, policy: PolicyDefinition) -> None:
        with self._lock:
            if policy.policy_version in self._policies:
                raise ValueError(
                    f"Policy version '{policy.policy_version}' is immutable and already registered."
                )
            self._policies[policy.policy_version] = policy.model_copy(deep=True)

    def get(self, version: str) -> Optional[PolicyDefinition]:
        with self._lock:
            policy = self._policies.get(version)
            return policy.model_copy(deep=True) if policy else None

    def get_or_default(self, version: str) -> PolicyDefinition:
        policy = self.get(version)
        if policy is not None:
            return policy
        return get_default_policy(version)
