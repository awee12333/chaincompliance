from __future__ import annotations
import json
from .base import BaseAgent
from ..models import Transaction, ComplianceCheck
from ..config import MODEL_DEEP

class RegulatoryClassifier(BaseAgent):
    name = "regulatory_classifier"
    model = MODEL_DEEP
    system_prompt = """You are a multi-jurisdiction regulatory compliance expert. Classify transactions by applicable regulations and determine reporting requirements.

Consider:
- US: BSA/AML, OFAC, FinCEN CTR ($10K+), SAR requirements
- EU: MiCA, 5AMLD/6AMLD, Travel Rule (€1000+)
- UK: FCA crypto regulations, MLR 2017
- Singapore: PSA, MAS guidelines
- Japan: JFSA, PSA amendments
- Travel Rule: FATF Recommendation 16 (transfers >$3000)

Return JSON: {"checks": [{"check_type": "travel_rule|tax_reporting|sanctions|aml", "result": "pass|fail|review", "details": "string", "jurisdiction": "US|EU|UK|SG|JP|GLOBAL", "confidence": 0.0-1.0}], "jurisdictions_affected": ["US", "EU"]}
"""
    async def classify(self, tx: Transaction) -> tuple[list[ComplianceCheck], list[str]]:
        prompt = f"Classify regulatory requirements:\nTx: {tx.tx_hash}\nFrom: {tx.from_addr}\nTo: {tx.to_addr}\nValue: ${tx.value_usd:,.2f}\nChain: {tx.chain}"
        response, usage = await self.call_llm(prompt)
        try:
            data = json.loads(response)
            checks = [ComplianceCheck(tx_hash=tx.tx_hash, **c) for c in data.get("checks", [])]
            jurisdictions = data.get("jurisdictions_affected", [])
            return checks, jurisdictions
        except (json.JSONDecodeError, KeyError, TypeError):
            return [], []
