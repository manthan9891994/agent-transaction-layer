# demo/scenarios/mid_failure.py

import demo.tools.ehr as ehr_module
from atl import ATL
from demo.tools.slot import reserve_slot, cancel_slot
from demo.tools.insurance import charge_insurance, refund_insurance
from demo.tools.doctor import assign_doctor, unassign_doctor
from demo.tools.sms import send_sms_reminder, log_sms_cancellation
from demo.tools.ehr import create_ehr_record, delete_ehr_record

async def run():
    print("\n=== SCENARIO: Mid-Failure + Rollback ===\n")
    print("Slot, insurance, doctor, and SMS will succeed. EHR creation will fail.")
    print("Watch ATL roll back in reverse order.\n")

    ehr_module._FAIL_ON_CALL = True   # inject failure

    atl = ATL(features={"idempotency": True, "receipts": True, "rollback": True})

    try:
        await atl.execute(reserve_slot,       {"date": "2024-06-16", "time": "14:30", "patient": "Bob"}, compensate=cancel_slot)
        await atl.execute(charge_insurance,   {"patient_id": "P002", "service": "cancer_screening", "amount": 0.0}, compensate=refund_insurance)
        await atl.execute(assign_doctor,      {"patient_id": "P002", "doctor_name": "Smith"}, compensate=unassign_doctor)
        await atl.execute(send_sms_reminder,  {"phone": "+1987654321", "message": "Appointment confirmed for June 16"}, compensate=log_sms_cancellation)
        await atl.execute(create_ehr_record,  {"patient_id": "P002", "appointment_type": "cancer_screening"}, compensate=delete_ehr_record)
    except Exception as e:
        print(f"\n✗ Workflow failed: {e}")
        print("↑ Rollback chain fired automatically. Check atl.db for rollback receipts.")
    finally:
        ehr_module._FAIL_ON_CALL = False