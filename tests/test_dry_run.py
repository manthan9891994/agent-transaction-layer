# tests/test_dry_run.py

import pytest
import asyncio
from atl import ATL


async def test_dry_run_previews_without_executing():
    """Dry run should log what would happen but not execute tools."""
    atl = ATL(features={"dry_run": True, "receipts": True})

    executed = False

    async def fake_tool():
        nonlocal executed
        executed = True
        return {"result": "executed"}

    # Dry run should return preview without executing
    result = await atl.execute(fake_tool, {}, dry_run=True)

    assert not executed
    assert result == {"dry_run": True, "tool": "fake_tool", "inputs": {}}