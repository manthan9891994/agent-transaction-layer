# atl/policy.py

import yaml
from typing import Any


class PolicyEngine:
    """
    Loads policy.yaml and scores tool calls.
    Only instantiated if risk_scoring=True.
    """

    def __init__(self, path: str = "policy.yaml"):
        try:
            with open(path) as f:
                self._config = yaml.safe_load(f)
        except FileNotFoundError:
            # Graceful fallback — no policy means no blocking
            self._config = {"approval_threshold": 1.0, "tools": {}}

    @property
    def threshold(self) -> float:
        return self._config.get("approval_threshold", 0.7)

    def score(self, tool_name: str, inputs: dict) -> float:
        tools = self._config.get("tools", {})
        if tool_name in tools:
            return tools[tool_name].get("risk_score", 0.3)
        return self._config.get("default_risk_score", 0.3)