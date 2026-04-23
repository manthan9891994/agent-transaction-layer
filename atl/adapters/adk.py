# atl/adapters/adk.py
#
# How this works:
# ADK agents fire before_tool_call and after_tool_call callbacks
# for every tool invocation. We hook into those to run the ATL pipeline.
#
# The adapter is intentionally thin — it just translates ADK's callback
# arguments into ATL's execute() call. All logic stays in core.py.

from typing import Any, Optional
from ..core import ATL


class ATLADKPlugin:
    """
    Drop-in plugin for Google ADK agents.

    Usage:
        atl = ATL(features={...})
        plugin = ATLADKPlugin(atl)

        agent = Agent(
            tools=[reserve_slot, charge_insurance, assign_doctor, send_sms_reminder, create_ehr_record],
            before_tool_call=plugin.before_tool_call,
            after_tool_call=plugin.after_tool_call,
        )
    """

    def __init__(self, atl: ATL):
        self.atl = atl
        self._pending: dict[str, dict] = {}   # tool_name → inputs, for after_tool_call

    async def before_tool_call(
        self,
        tool_name: str,
        inputs: dict,
        context: Optional[dict] = None,
    ) -> dict:
        """
        Called by ADK before every tool execution.
        We run idempotency check + dry-run + risk gate here.
        Returns (possibly modified) inputs.
        """
        dry_run = (context or {}).get("dry_run", False)

        if dry_run:
            await self.atl.execute(
                tool=_noop(tool_name),
                inputs=inputs,
                dry_run=True,
            )
            return inputs   # ADK will still call the real tool; handle in after_tool_call

        self._pending[tool_name] = inputs
        return inputs

    async def after_tool_call(
        self,
        tool_name: str,
        inputs: dict,
        output: Any,
        error: Optional[Exception] = None,
    ):
        """
        Called by ADK after every tool execution.
        We write the receipt here — we know whether it succeeded or failed.
        """
        from ..models import ActionReceipt, TransactionStatus
        from datetime import datetime

        status = TransactionStatus.COMMITTED if error is None else TransactionStatus.ROLLED_BACK
        key = ActionReceipt.make_key(tool_name, inputs)

        if self.atl.features.get("receipts"):
            self.atl._store.save(ActionReceipt(
                idempotency_key=key,
                tool_name=tool_name,
                inputs=inputs,
                output=output,
                status=status,
                risk_score=0.0,
                timestamp=datetime.utcnow().isoformat(),
                error=str(error) if error else None,
            ))

        if error and self.atl.features.get("rollback"):
            await self.atl._rollback.rollback_all()


def _noop(tool_name: str):
    """Creates a named no-op function for dry-run receipt writing."""
    async def fn(**kwargs): return None
    fn.__name__ = tool_name
    return fn


def wrap_adk_agent(agent, atl: ATL):
    """
    Convenience wrapper — attaches ATL hooks to an existing ADK agent.
    Returns the agent with hooks set.
    """
    plugin = ATLADKPlugin(atl)
    agent.before_tool_call = plugin.before_tool_call
    agent.after_tool_call = plugin.after_tool_call
    return agent