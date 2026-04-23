# tests/test_receipts.py

import pytest
import asyncio
from atl import ATL
from atl.models import TransactionStatus


async def test_receipts_record_all_actions():
    """Every tool execution should create an immutable receipt."""
    atl = ATL(features={"receipts": True})

    async def fake_tool(param: str):
        return {"output": param}

    # Execute tool
    result = await atl.execute(fake_tool, {"param": "test"})

    # Check receipt was written
    receipts = atl._store.get_all()
    assert len(receipts) == 1

    receipt = receipts[0]
    assert receipt["tool_name"] == "fake_tool"
    assert receipt["inputs"] == '{"param": "test"}'
    assert receipt["output"] == '{"output": "test"}'
    assert receipt["status"] == TransactionStatus.COMMITTED.value