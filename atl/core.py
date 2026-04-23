# atl/core.py

import asyncio
import functools
from datetime import datetime
from typing import Callable, Any, Optional

from .models import ActionReceipt, TransactionStatus
from .store import ReceiptStore
from .rollback import RollbackRegistry
from .policy import PolicyEngine


class ATL:
    """
    Agent Transaction Layer — framework-agnostic transaction safety for AI agents.

    Usage:
        atl = ATL(features={"idempotency": True, "receipts": True, "rollback": True})

        # Option A: explicit execute()
        result = await atl.execute(tool=reserve_slot, inputs={...}, compensate=cancel_slot)

        # Option B: decorator
        @atl.transactional(compensate=cancel_slot)
        async def reserve_slot(date: str, time: str, patient: str): ...
    """

    def __init__(
        self,
        features: dict = None,
        store: str = "atl.db",
        policy: str = "policy.yaml",
    ):
        self.features = features or {
            "idempotency":   True,
            "receipts":      True,
            "rollback":      True,
            "dry_run":       True,
            "risk_scoring":  False,
            "approval_gate": False,
        }
        self._store   = ReceiptStore(store)
        self._policy  = PolicyEngine(policy) if self.features.get("risk_scoring") else None
        self._rollback = RollbackRegistry()

    async def execute(
        self,
        tool:       Callable,
        inputs:     dict,
        compensate: Optional[Callable] = None,
        dry_run:    bool = False,
        risk_score: float = 0.0,
    ) -> Any:
        """
        Single entry point called by all framework adapters.
        Runs the full feature pipeline then executes the tool.
        """
        tool_name = tool.__name__
        key = ActionReceipt.make_key(tool_name, inputs)

        # ── Idempotency check ──────────────────────────────────────────────
        if self.features.get("idempotency"):
            if self._store.already_committed(key):
                print(f"[ATL] Skipping {tool.__name__} — already committed (key={key})")
                return None   # caller treats this as a no-op

        # ── Dry-run mode ───────────────────────────────────────────────────
        if dry_run and self.features.get("dry_run"):
            print(f"[ATL DRY-RUN] Would call {tool.__name__}({inputs})")
            if self.features.get("receipts"):
                self._store.save(ActionReceipt(
                    idempotency_key=key,
                    tool_name=tool.__name__,
                    inputs=inputs,
                    output=None,
                    status=TransactionStatus.DRY_RUN,
                    risk_score=risk_score,
                    timestamp=datetime.utcnow().isoformat(),
                ))
            return {"dry_run": True, "tool": tool.__name__, "inputs": inputs}

        # ── Risk scoring + approval gate ───────────────────────────────────
        if self.features.get("risk_scoring") and self._policy:
            risk_score = self._policy.score(tool.__name__, inputs)
            if self.features.get("approval_gate"):
                if risk_score >= self._policy.threshold:
                    approved = await self._request_approval(tool.__name__, inputs, risk_score)
                    if not approved:
                        raise PermissionError(
                            f"[ATL] {tool.__name__} rejected by approval gate (score={risk_score})"
                        )

        # ── Execute ────────────────────────────────────────────────────────
        try:
            result = await tool(**inputs)

            # Register compensation AFTER success (so we can undo it)
            if self.features.get("rollback") and compensate:
                self._rollback.register(tool.__name__, compensate, inputs)

            # Write receipt
            if self.features.get("receipts"):
                self._store.save(ActionReceipt(
                    idempotency_key=key,
                    tool_name=tool.__name__,
                    inputs=inputs,
                    output=result,
                    status=TransactionStatus.COMMITTED,
                    risk_score=risk_score,
                    timestamp=datetime.utcnow().isoformat(),
                ))

            return result

        except Exception as e:
            print(f"[ATL] {tool.__name__} failed: {e}")

            # Write failure receipt
            if self.features.get("receipts"):
                self._store.save(ActionReceipt(
                    idempotency_key=key,
                    tool_name=tool.__name__,
                    inputs=inputs,
                    output=None,
                    status=TransactionStatus.ROLLED_BACK,
                    risk_score=risk_score,
                    timestamp=datetime.utcnow().isoformat(),
                    error=str(e),
                ))

            # Trigger rollback chain
            if self.features.get("rollback"):
                print("[ATL] Triggering rollback chain...")
                await self._rollback.rollback_all()

            raise

    def transactional(self, compensate: Optional[Callable] = None, risk_score: float = 0.0):
        """
        Decorator API. Wraps any async tool function.

        @atl.transactional(compensate=cancel_slot)
        async def reserve_slot(date: str, time: str, patient: str): ...
        """
        def decorator(fn: Callable):
            @functools.wraps(fn)
            async def wrapper(*args, **kwargs):
                inputs = kwargs if not args else {**dict(enumerate(args)), **kwargs}
                return await self.execute(
                    tool=fn,
                    inputs=inputs,
                    compensate=compensate,
                    risk_score=risk_score,
                )
            return wrapper
        return decorator

    async def _request_approval(
        self, tool_name: str, inputs: dict, score: float
    ) -> bool:
        """
        Local demo: console prompt.
        Production: replace with Slack/webhook/email call.
        """
        print(f"\n[ATL APPROVAL REQUIRED]")
        print(f"  Tool:       {tool_name}")
        print(f"  Inputs:     {inputs}")
        print(f"  Risk score: {score:.2f}")
        answer = input("  Approve? (y/n): ").strip().lower()
        return answer == "y"

    def reset(self):
        """Clear rollback registry between workflow runs."""
        self._rollback.clear()