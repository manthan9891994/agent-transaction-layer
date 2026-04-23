# atl/rollback.py

from typing import Callable, Any
from datetime import datetime


class RollbackRegistry:
    """
    Tracks executed steps in order.
    On failure, runs compensation functions in REVERSE order (LIFO).
    """

    def __init__(self):
        self._stack: list[tuple[str, Callable, dict]] = []
        # each entry: (tool_name, compensation_fn, original_inputs)

    def register(self, tool_name: str, compensate: Callable, inputs: dict):
        """Call this after a step succeeds to register its undo."""
        self._stack.append((tool_name, compensate, inputs))

    async def rollback_all(self) -> list[dict]:
        """
        Fire all compensation functions in reverse order.
        Returns a log of what was compensated.
        """
        log = []
        for tool_name, compensate_fn, inputs in reversed(self._stack):
            try:
                result = await compensate_fn(**inputs)
                log.append({
                    "compensated": tool_name,
                    "fn": compensate_fn.__name__,
                    "result": result,
                    "timestamp": datetime.utcnow().isoformat(),
                    "status": "ok"
                })
                print(f"[ATL] Compensated: {tool_name} via {compensate_fn.__name__}()")
            except Exception as e:
                log.append({
                    "compensated": tool_name,
                    "fn": compensate_fn.__name__,
                    "error": str(e),
                    "timestamp": datetime.utcnow().isoformat(),
                    "status": "failed"
                })
                print(f"[ATL] Compensation failed for {tool_name}: {e}")
        self._stack.clear()
        return log

    def clear(self):
        self._stack.clear()