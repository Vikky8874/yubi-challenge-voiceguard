"""Policy loader utilities."""

import json
from pathlib import Path

from voiceguard.models.policy import PolicyDefinition


def load_policy_from_file(path: str | Path) -> PolicyDefinition:
    """Load a PolicyDefinition from a JSON file."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return PolicyDefinition.model_validate(data)
