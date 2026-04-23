# atl/store.py

import sqlite3
import json
from .models import ActionReceipt, TransactionStatus
from .store_base import ReceiptStoreBase


class ReceiptStore(ReceiptStoreBase):
    """
    SQLite-backed store for idempotency keys and action receipts.
    Zero setup — auto-creates the DB file on first use.
    Swap this class for a Redis or Postgres implementation without
    changing any other code (see store_base.py for the interface).
    """

    def __init__(self, db_path: str = "atl.db"):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._init_schema()

    def _init_schema(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS receipts (
                idempotency_key  TEXT PRIMARY KEY,
                tool_name        TEXT NOT NULL,
                inputs           TEXT NOT NULL,
                output           TEXT,
                status           TEXT NOT NULL,
                risk_score       REAL DEFAULT 0.0,
                timestamp        TEXT NOT NULL,
                error            TEXT,
                compensated_by   TEXT
            )
        """)
        self.conn.commit()

    def already_committed(self, key: str) -> bool:
        """Returns True if this exact call already succeeded — skip re-execution."""
        row = self.conn.execute(
            "SELECT status FROM receipts WHERE idempotency_key=? AND status=?",
            (key, TransactionStatus.COMMITTED.value)
        ).fetchone()
        return row is not None

    def save(self, receipt: ActionReceipt):
        self.conn.execute("""
            INSERT OR REPLACE INTO receipts
            (idempotency_key, tool_name, inputs, output, status,
             risk_score, timestamp, error, compensated_by)
            VALUES (?,?,?,?,?,?,?,?,?)
        """, (
            receipt.idempotency_key,
            receipt.tool_name,
            json.dumps(receipt.inputs),
            json.dumps(receipt.output),
            receipt.status.value,
            receipt.risk_score,
            receipt.timestamp,
            receipt.error,
            receipt.compensated_by,
        ))
        self.conn.commit()

    def get_all(self) -> list[dict]:
        """Fetch all receipts — useful for audit log display."""
        rows = self.conn.execute(
            "SELECT * FROM receipts ORDER BY timestamp DESC"
        ).fetchall()
        cols = [d[0] for d in self.conn.execute("SELECT * FROM receipts LIMIT 0").description]
        return [dict(zip(cols, row)) for row in rows]