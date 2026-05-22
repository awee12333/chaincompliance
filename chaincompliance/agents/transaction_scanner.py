from __future__ import annotations
from ..models import Transaction
from datetime import datetime, timedelta
import random

class TransactionScanner:
    """Deterministic agent: scans and collects on-chain transactions."""
    name = "transaction_scanner"
    SANCTIONED_ADDRS = {"0xdead000000000000000000000000000000000001", "0xdead000000000000000000000000000000000002"}
    HIGH_RISK_COUNTRIES = {"KP", "IR", "SY", "CU"}

    def scan_transaction(self, tx_hash: str) -> Transaction:
        return Transaction(tx_hash=tx_hash, from_addr=f"0x{random.randint(0,2**160):040x}", to_addr=f"0x{random.randint(0,2**160):040x}", value_usd=round(random.uniform(100, 500000), 2))

    def scan_wallet(self, address: str, days: int = 30) -> list[Transaction]:
        txs = []
        for i in range(20):
            is_sender = random.random() > 0.5
            txs.append(Transaction(
                tx_hash=f"0x{random.randint(0,2**256):064x}",
                from_addr=address if is_sender else f"0x{random.randint(0,2**160):040x}",
                to_addr=f"0x{random.randint(0,2**160):040x}" if is_sender else address,
                value_usd=round(random.uniform(50, 100000), 2),
                timestamp=datetime.utcnow() - timedelta(hours=random.randint(1, days*24)),
            ))
        return txs

    def check_sanctions(self, address: str) -> bool:
        return address.lower() in self.SANCTIONED_ADDRS
