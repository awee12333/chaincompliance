# ⚖️ ChainCompliance

**Real-time regulatory compliance for the on-chain economy.**

Multi-agent compliance monitoring platform covering sanctions, AML, travel rule, and multi-jurisdiction regulatory requirements. Powered by MiMo API.

## Architecture
```
Transaction → [1. TransactionScanner] → [2. SanctionsChecker]       ─┐
               (Deterministic)          [3. AMLAnalyzer]             ├→ [5. ReportGenerator]
                                        [4. RegulatoryClassifier]    ─┘    (LLM: mimo-v2.5)
                                         (LLM: parallel)
```

| Agent | Type | Model | Purpose |
|-------|------|-------|---------|
| Transaction Scanner | Deterministic | — | Collect and parse on-chain transactions |
| Sanctions Checker | LLM | mimo-v2.5 | OFAC/EU sanctions screening |
| AML Analyzer | LLM | mimo-v2.5 | Anti-money laundering pattern detection |
| Regulatory Classifier | LLM | mimo-v2.5pro | Multi-jurisdiction regulatory classification |
| Report Generator | LLM | mimo-v2.5 | Compliance report synthesis |

**Token target:** ~10M tokens/day

## Quick Start
```bash
uv venv .venv && source .venv/bin/activate && uv pip install -e ".[dev]"
export MIMO_API_KEY="your-key"
chaincompliance check 0xabc123...
chaincompliance wallet 0x1234...
uvicorn chaincompliance.api.app:app --port 8000
```
### Frontend
```bash
cd frontend && npm install && npm run dev
```

## License
Apache 2.0
