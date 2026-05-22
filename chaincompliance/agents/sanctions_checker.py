from __future__ import annotations
import json
from .base import BaseAgent
from ..models import Transaction, ComplianceCheck
from ..config import MODEL_DEFAULT

class SanctionsChecker(BaseAgent):
    name = "sanctions_checker"
    model = MODEL_DEFAULT
    system_prompt = """You are a blockchain sanctions compliance analyst. Check transactions against OFAC SDN list, EU sanctions, and other regulatory lists.

Evaluate:
- Direct sanctions list matches
- Indirect exposure (1-hop from sanctioned entity)
- Mixer/tumbler usage indicators
- Tornado Cash and similar protocol interactions
- Geographic risk indicators

Return JSON: {"checks": [{"check_type": "sanctions", "result": "pass|fail|review", "details": "string", "jurisdiction": "US|EU|UK|SG|JP|GLOBAL", "confidence": 0.0-1.0}]}
"""
    async def check(self, tx: Transaction) -> list[ComplianceCheck]:
        prompt = f"Check sanctions compliance:\nTx: {tx.tx_hash}\nFrom: {tx.from_addr}\nTo: {tx.to_addr}\nValue: ${tx.value_usd:,.2f}\nChain: {tx.chain}"
        response, usage = await self.call_llm(prompt)
        try:
            data = json.loads(response)
            return [ComplianceCheck(tx_hash=tx.tx_hash, **c) for c in data.get("checks", [])]
        except (json.JSONDecodeError, KeyError, TypeError):
            return []
