# demo/scenarios/happy_path.py

from atl import ATL
from demo.tools.slot import reserve_slot, cancel_slot
from demo.tools.insurance import charge_insurance, refund_insurance
from demo.tools.doctor import assign_doctor, unassign_doctor
from demo.tools.sms import send_sms_reminder, log_sms_cancellation
from demo.tools.ehr import create_ehr_record, delete_ehr_record

async def run():
    print("\n=== SCENARIO: Happy Path ===\n")
    atl = ATL(features={"idempotency": True, "receipts": True, "rollback": True})

    await atl.execute(reserve_slot,       {"date": "2024-06-15", "time": "10:00", "patient": "Alice"}, compensate=cancel_slot)
    await atl.execute(charge_insurance,   {"patient_id": "P001", "service": "cancer_screening", "amount": 0.0}, compensate=refund_insurance)
    await atl.execute(assign_doctor,      {"patient_id": "P001", "doctor_name": "Patel"}, compensate=unassign_doctor)
    await atl.execute(send_sms_reminder,  {"phone": "+1234567890", "message": "Appointment confirmed for June 15"}, compensate=log_sms_cancellation)
    await atl.execute(create_ehr_record,  {"patient_id": "P001", "appointment_type": "cancer_screening"}, compensate=delete_ehr_record)

    print("\n✓ All steps completed. Check atl.db for receipts.")