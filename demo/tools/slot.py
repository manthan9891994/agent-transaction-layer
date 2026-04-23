# demo/tools/slot.py

import asyncio

async def reserve_slot(date: str, time: str, patient: str) -> dict:
    """Fake slot reservation — just prints and returns a confirmation."""
    await asyncio.sleep(0.1)   # simulate network latency
    print(f"  [SLOT] Reserved {date} {time} slot for {patient}")
    return {"slot_id": f"SL-{date.replace('-','')}-{time.replace(':','')}-{patient[:3].upper()}", "date": date, "time": time}

async def cancel_slot(date: str, time: str, patient: str) -> dict:
    """Compensation for reserve_slot."""
    await asyncio.sleep(0.1)
    print(f"  [SLOT] Cancelled {date} {time} slot for {patient} ← ROLLBACK")
    return {"cancelled": True, "date": date, "time": time}