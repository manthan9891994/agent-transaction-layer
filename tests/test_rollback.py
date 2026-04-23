# tests/test_rollback.py

import pytest
import asyncio
from atl import ATL


async def test_rollback_fires_on_failure():
    """When a step fails, all previous compensations should fire in reverse."""
    atl = ATL(features={"rollback": True, "receipts": True})

    compensation_log = []

    async def step1():
        return {"step": 1}

    async def compensate1():
        compensation_log.append("compensate1")
        return {"compensated": 1}

    async def step2():
        return {"step": 2}

    async def compensate2():
        compensation_log.append("compensate2")
        return {"compensated": 2}

    async def failing_step():
        raise RuntimeError("Simulated failure")

    # Execute successful steps
    await atl.execute(step1, {}, compensate=compensate1)
    await atl.execute(step2, {}, compensate=compensate2)

    # Execute failing step
    with pytest.raises(RuntimeError):
        await atl.execute(failing_step, {})

    # Check compensations fired in reverse order
    assert compensation_log == ["compensate2", "compensate1"]