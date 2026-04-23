# demo/scenarios/dry_run.py

from atl import ATL
from demo.tools.slot import reserve_slot, cancel_slot
from demo.tools.insurance import charge_insurance, refund_insurance
from demo.tools.doctor import assign_doctor, unassign_doctor
from demo.tools.sms import send_sms_reminder, log_sms_cancellation
from demo.tools.ehr import create_ehr_record, delete_ehr_record

async def run():
    print("\n=== SCENARIO: Dry Run Preview ===\n")
    print("Nothing will be executed. Showing what WOULD happen.\n")

    atl = ATL(features={"idempotency": True, "receipts": True, "rollback": True, "dry_run": True})

    await atl.execute(reserve_slot,       {"date": "2024-06-17", "time": "09:00", "patient": "Carol"}, compensate=cancel_slot, dry_run=True)
    await atl.execute(charge_insurance,   {"patient_id": "P003", "service": "cancer_screening", "amount": 0.0}, compensate=refund_insurance, dry_run=True)
    await atl.execute(assign_doctor,      {"patient_id": "P003", "doctor_name": "Johnson"}, compensate=unassign_doctor, dry_run=True)
    await atl.execute(send_sms_reminder,  {"phone": "+1555123456", "message": "Appointment confirmed for June 17"}, compensate=log_sms_cancellation, dry_run=True)
    await atl.execute(create_ehr_record,  {"patient_id": "P003", "appointment_type": "cancer_screening"}, compensate=delete_ehr_record, dry_run=True)

    print("\n✓ Dry run complete. No receipts committed. No tools executed.")