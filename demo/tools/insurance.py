# demo/tools/insurance.py

import asyncio

async def charge_insurance(patient_id: str, service: str, amount: float = 0.0) -> dict:
    """Fake insurance charge — just prints and returns a confirmation."""
    await asyncio.sleep(0.1)
    print(f"  [INSURANCE] Charged ${amount} for {service} to patient {patient_id}")
    return {"charge_id": f"CH-{patient_id}-{service.replace(' ','_')}", "amount": amount, "service": service}

async def refund_insurance(patient_id: str, service: str, amount: float = 0.0) -> dict:
    """Compensation for charge_insurance."""
    await asyncio.sleep(0.1)
    print(f"  [INSURANCE] Refunded ${amount} for {service} to patient {patient_id} ← ROLLBACK")
    return {"refunded": True, "amount": amount, "service": service}