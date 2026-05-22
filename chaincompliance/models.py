from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Literal
from datetime import datetime
import uuid

RiskLevel = Literal["critical", "high", "medium", "low", "clean"]
Jurisdiction = Literal["US", "EU", "UK", "SG", "JP", "GLOBAL"]

class Transaction(BaseModel):
    tx_hash: str
    from_addr: str
    to_addr: str
    value_usd: float
    chain: str = "ethereum"
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ComplianceCheck(BaseModel):
    id: str = Field(default_factory=lambda: uuid.uuid4().hex[:12])
    tx_hash: str
    check_type: str  # sanctions, aml, travel_rule, tax_reporting
    result: Literal["pass", "fail", "review"] = "review"
    details: str = ""
    jurisdiction: Jurisdiction = "GLOBAL"
    confidence: float = 0.8

class ComplianceReport(BaseModel):
    run_id: str = Field(default_factory=lambda: uuid.uuid4().hex[:16])
    target: str
    target_type: str = "transaction"  # transaction, wallet, protocol
    risk_level: RiskLevel = "clean"
    checks: list[ComplianceCheck] = []
    flags: list[str] = []
    summary: str = ""
    jurisdictions_affected: list[str] = []
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class TokenUsage(BaseModel):
    agent_name: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    model: str = ""
