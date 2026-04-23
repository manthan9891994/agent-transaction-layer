# demo/tools/ehr.py

import asyncio

_FAIL_ON_CALL = False   # flip to True to simulate failure in mid_failure scenario

async def create_ehr_record(patient_id: str, appointment_type: str) -> dict:
    await asyncio.sleep(0.1)
    if _FAIL_ON_CALL:
        raise RuntimeError("EHR system down (simulated failure)")
    print(f"  [EHR] Created record: '{appointment_type}' for patient {patient_id}")
    return {"record_id": f"EHR-{patient_id}-{appointment_type.replace(' ','_')}"}

async def delete_ehr_record(patient_id: str, appointment_type: str) -> dict:
    await asyncio.sleep(0.1)
    print(f"  [EHR] Deleted record for '{appointment_type}' patient {patient_id} ← ROLLBACK")
    return {"deleted": True}