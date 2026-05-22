from __future__ import annotations
import json
from .base import BaseAgent
from ..models import Transaction, ComplianceCheck
from ..config import MODEL_DEFAULT

class AMLAnalyzer(BaseAgent):
    name = "aml_analyzer"
    model = MODEL_DEFAULT
    system_prompt = """You are an anti-money laundering (AML) analyst for blockchain transactions. Detect potential money laundering patterns.

Evaluate:
- Structuring (breaking large amounts into smaller transactions)
- Layering (rapid movement through multiple wallets)
- Integration patterns (conversion to legitimate assets)
- Unusual transaction timing or frequency
- Round-number transactions indicating manual operation

Return JSON: {"checks": [{"check_type": "aml", "result": "pass|fail|review", "details": "string", "jurisdiction": "GLOBAL", "confidence": 0.0-1.0}]}
"""
    async def analyze(self, transactions: list[Transaction]) -> list[ComplianceCheck]:
        tx_summary = "\n".join([f"  {tx.tx_hash[:16]}... ${tx.value_usd:,.0f} {tx.from_addr[:10]}→{tx.to_addr[:10]}" for tx in transactions[:10]])
        prompt = f"AML analysis for {len(transactions)} transactions:\n{tx_summary}"
        response, usage = await self.call_llm(prompt)
        try:
            data = json.loads(response)
            return [ComplianceCheck(tx_hash=transactions[0].tx_hash if transactions else "batch", **c) for c in data.get("checks", [])]
        except (json.JSONDecodeError, KeyError, TypeError):
            return []
