# atl/store_base.py

from abc import ABC, abstractmethod
from typing import List, Dict, Any
from .models import ActionReceipt


class ReceiptStoreBase(ABC):
    """
    Abstract interface for receipt storage.
    Implement this to swap in Redis, Postgres, etc.
    """

    @abstractmethod
    def already_committed(self, key: str) -> bool:
        """Returns True if this exact call already succeeded."""
        pass

    @abstractmethod
    def save(self, receipt: ActionReceipt) -> None:
        """Save a receipt to storage."""
        pass

    @abstractmethod
    def get_all(self) -> List[Dict[str, Any]]:
        """Fetch all receipts for audit."""
        pass