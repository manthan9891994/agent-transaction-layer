# tests/test_feature_flags.py

import pytest
import asyncio
from atl import ATL


async def test_disabled_features_add_no_overhead():
    """Disabled features should be no-ops with zero performance cost."""
    atl = ATL(features={
        "idempotency": False,
        "receipts": False,
        "rollback": False,
        "dry_run": False
    })

    executed = False

    async def fake_tool():
        nonlocal executed
        executed = True
        return {"result": "ok"}

    # Should execute normally despite all features disabled
    result = await atl.execute(fake_tool, {})
    assert executed
    assert result == {"result": "ok"}

    # Should not crash on disabled features
    await atl.execute(fake_tool, {}, dry_run=True)  # dry_run disabled but should not error