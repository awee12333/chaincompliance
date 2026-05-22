from __future__ import annotations
import json
from .base import BaseAgent
from ..models import ComplianceCheck, ComplianceReport
from ..config import MODEL_DEFAULT

class ReportGenerator(BaseAgent):
    name = "report_generator"
    model = MODEL_DEFAULT
    system_prompt = """You are a compliance report writer. Synthesize compliance checks into a clear regulatory report.

Return JSON: {"summary": "string", "risk_level": "critical|high|medium|low|clean", "flags": ["string"], "recommended_actions": ["string"]}
"""
    async def generate(self, target: str, checks: list[ComplianceCheck], jurisdictions: list[str]) -> dict:
        checks_text = "\n".join([f"- [{c.check_type}] {c.result.upper()}: {c.details}" for c in checks[:10]])
        prompt = f"Generate compliance report for {target}:\nJurisdictions: {jurisdictions}\nChecks ({len(checks)}):\n{checks_text}"
        response, usage = await self.call_llm(prompt)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"summary": "Report generated", "risk_level": "clean", "flags": [], "recommended_actions": []}
