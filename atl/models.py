# atl/models.py

import uuid
from dataclasses import dataclass, field
from typing import Any, Optional, Callable
from enum import Enum
from datetime import datetime


class TransactionStatus(Enum):
    PENDING            = "pending"
    DRY_RUN            = "dry_run"
    COMMITTED          = "committed"
    ROLLED_BACK        = "rolled_back"
    AWAITING_APPROVAL  = "awaiting_approval"
    SKIPPED_DUPLICATE  = "skipped_duplicate"


@dataclass
class ActionReceipt:
    idempotency_key:  str
    tool_name:        str
    inputs:           dict
    output:           Any
    status:           TransactionStatus
    risk_score:       float
    timestamp:        str
    error:            Optional[str] = None
    compensated_by:   Optional[str] = None   # name of compensation fn if rolled back

    @staticmethod
    def make_key(tool_name: str, inputs: dict) -> str:
        import hashlib, json
        payload = f"{tool_name}:{json.dumps(inputs, sort_keys=True)}"
        return hashlib.sha256(payload.encode()).hexdigest()[:20]