# tests/test_idempotency.py

import pytest
import asyncio
from atl import ATL


async def test_idempotency_prevents_double_execution():
    """Same call twice should execute once, return None on retry."""
    atl = ATL(features={"idempotency": True, "receipts": True})

    # First call should execute
    result1 = await atl.execute(
        tool=_fake_tool,
        inputs={"param": "test"},
        compensate=_fake_compensate
    )
    assert result1 == {"executed": True}

    # Second call should be skipped
    result2 = await atl.execute(
        tool=_fake_tool,
        inputs={"param": "test"},
        compensate=_fake_compensate
    )
    assert result2 is None  # idempotency returns None for skipped calls


async def _fake_tool(param: str):
    return {"executed": True}


async def _fake_compensate(param: str):
    return {"compensated": True}