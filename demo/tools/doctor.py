# demo/tools/doctor.py

import asyncio

async def assign_doctor(patient_id: str, doctor_name: str) -> dict:
    """Fake doctor assignment — just prints and returns a confirmation."""
    await asyncio.sleep(0.1)
    print(f"  [DOCTOR] Assigned Dr. {doctor_name} to patient {patient_id}")
    return {"assignment_id": f"AS-{patient_id}-{doctor_name.replace(' ','_')}", "doctor": doctor_name}

async def unassign_doctor(patient_id: str, doctor_name: str) -> dict:
    """Compensation for assign_doctor."""
    await asyncio.sleep(0.1)
    print(f"  [DOCTOR] Unassigned Dr. {doctor_name} from patient {patient_id} ← ROLLBACK")
    return {"unassigned": True, "doctor": doctor_name}