# demo/tools/sms.py

import asyncio

async def send_sms_reminder(phone: str, message: str) -> dict:
    """Fake SMS — writes to demo/sent_sms.txt."""
    await asyncio.sleep(0.1)
    with open("demo/sent_sms.txt", "a") as f:
        f.write(f"TO: {phone} | MESSAGE: {message}\n")
    print(f"  [SMS] Sent reminder to {phone}")
    return {"message_id": f"SMS-{hash(phone+message) % 10000:04d}"}

async def log_sms_cancellation(phone: str, message: str) -> dict:
    """Compensation for send_sms_reminder — can't unsend, so we log it."""
    await asyncio.sleep(0.1)
    print(f"  [SMS] Logged cancellation notice for SMS to {phone} ← ROLLBACK")
    return {"cancellation_logged": True}