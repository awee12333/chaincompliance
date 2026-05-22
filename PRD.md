# ChainCompliance — Product Requirements Document

## 1. Executive Summary

- **Project Name**: ChainCompliance
- **Tagline**: Real-time regulatory compliance for the on-chain economy.
- **One-line Description**: An automated multi-agent pipeline that classifies blockchain transactions, screens them against AML/sanctions rules, and produces audit-ready regulator reports without human review.
- **Target Token Consumption**: 6,000,000 tokens/day (≈180M/month)
- **Key Differentiator**: Hybrid deterministic + LLM architecture — deterministic agents own ground-truth facts (sanctions hits, rule matches) while LLM agents handle reasoning, classification, and narrative report generation. Compliance officers get the auditability of rule engines with the contextual judgment of an analyst.

ChainCompliance targets crypto exchanges, VASPs (Virtual Asset Service Providers), and in-house compliance teams that today spend 4–8 minutes of analyst time per flagged transaction. We compress that to sub-second triage with a defensible audit trail.

---

## 2. Problem Statement

### 2.1 Detailed Problem

Crypto compliance today is a manual, fragmented, and error-prone process:

- **Volume mismatch**: A mid-size exchange processes 500K–5M transactions/day. Compliance teams scale linearly with volume because every flagged transaction requires human triage.
- **Regulatory pressure is real-time**: FinCEN, FATF Travel Rule, MiCA (EU), and OFAC require near-real-time monitoring with documented decisioning. Batch-overnight reviews no longer satisfy regulators.
- **Tooling is siloed**: Sanctions screening lives in Tool A, AML rule engines in Tool B, and SAR/STR narrative generation happens in Word documents. Stitching these together is the analyst's job.
- **Cost is brutal**: Analyst-hour cost per VASP is $200K–$1M/year for a 3–5 person team, plus $300K–$2M/year for vendor licenses (Chainalysis, TRM Labs, Elliptic).
- **Errors compound**: Missed sanctions hits trigger seven- and eight-figure fines (Binance: $4.3B in 2023; Bittrex: $24M in 2022). False positives erode customer trust and conversion.

### 2.2 Target User

| Persona | Pain Point | What They Need |
|---|---|---|
| Compliance Officer at a VASP | Drowning in alert queue; can't prove decisioning rigor | Triaged queue with reasoning attached |
| Head of Risk at an exchange | Vendor lock-in, slow integration, opaque scores | API-first, explainable, cheap to operate |
| Regulator / Auditor | Inconsistent narratives across SAR filings | Structured, reproducible reports |
| In-house engineer | Stitching 3+ vendors into a pipeline | Single multi-agent pipeline with stable contracts |

### 2.3 Current Limitations

- Existing tools (Chainalysis Reactor, TRM, Elliptic) are **research-grade**, not pipeline-grade. They are designed for an analyst clicking through a UI, not for a real-time decisioning service.
- Rule engines (e.g., custom Splunk SPL, ComplyAdvantage) are **brittle**: they don't reason about novel typologies (mixers, peel chains, sanctioned bridge usage).
- LLM-only solutions are **unauditable**: regulators reject "the model said so" as a basis for filing.
- None offer **per-decision token-level cost transparency**, which matters when a single SAR draft can cost $0.50–$2.00 in inference.

---

## 3. Architecture Design

### 3.1 Pipeline Diagram

```
                       ┌─────────────────────────────────────┐
                       │       Transaction Ingest API        │
                       │  POST /v1/transactions  (FastAPI)   │
                       └────────────────┬────────────────────┘
                                        │ TransactionEvent
                                        ▼
                       ┌─────────────────────────────────────┐
                       │   Orchestrator (async pipeline)     │
                       │   retry · timeout · circuit break   │
                       └────────────────┬────────────────────┘
                                        │
                       ┌────────────────┼────────────────────────────┐
                       │                │                            │
                       ▼                ▼                            ▼
            ┌──────────────────┐  ┌──────────────────┐    ┌──────────────────┐
            │  Transaction     │  │  Sanctions       │    │   AML Checker    │
            │  Classifier      │  │  Scanner         │    │  (deterministic) │
            │  (LLM, mimo)     │  │  (deterministic) │    │                  │
            │                  │  │                  │    │  Rules: structuring,│
            │  type, risk_tier │  │  OFAC SDN, EU,   │    │  velocity, peel, │
            │  rationale       │  │  UN, UK HMT      │    │  mixer exposure  │
            └────────┬─────────┘  └────────┬─────────┘    └────────┬─────────┘
                     │                     │                       │
                     └─────────────────────┼───────────────────────┘
                                           │  TransactionVerdict (merged)
                                           ▼
                              ┌──────────────────────────┐
                              │   Compliance Reporter    │
                              │   (LLM, mimo)            │
                              │                          │
                              │  SAR/STR narrative,      │
                              │  Travel Rule payload,    │
                              │  audit trail JSON        │
                              └────────────┬─────────────┘
                                           │
                                           ▼
                              ┌──────────────────────────┐
                              │  SQLite: verdicts,       │
                              │  reports, token_usage    │
                              └────────────┬─────────────┘
                                           │
                                           ▼
                              ┌──────────────────────────┐
                              │  CLI + Web Dashboard     │
                              │  Click+Rich · FastAPI SPA│
                              └──────────────────────────┘
```

### 3.2 Agent Roles

| Agent | Type | Responsibility | Latency Budget |
|---|---|---|---|
| Transaction Classifier | LLM | Classify tx by type (transfer, swap, bridge, DeFi, mixer-adjacent) and assign initial risk tier | 800ms |
| Sanctions Scanner | Deterministic | Address + counterparty match against OFAC SDN, EU consolidated, UN, UK HMT lists | 50ms |
| AML Checker | Deterministic | Apply structuring, velocity, peel-chain, mixer-exposure, and Travel Rule threshold rules | 100ms |
| Compliance Reporter | LLM | Generate SAR/STR-quality narrative, Travel Rule payload, and structured audit trail | 1500ms |

### 3.3 Data Flow

1. Client POSTs a `TransactionEvent` to `/v1/transactions`.
2. Orchestrator fans out to **Sanctions Scanner** and **AML Checker** in parallel (both deterministic, both fast). Classifier runs concurrently.
3. Once all three complete, results merge into a `TransactionVerdict`.
4. If `verdict.action == "report"` or `verdict.risk_tier >= HIGH`, the **Compliance Reporter** is invoked; otherwise it is skipped (cost optimization).
5. Final `ComplianceReport` is persisted to SQLite and returned to the caller.

### 3.4 Error Handling

- **Per-agent retry**: 3 attempts with exponential backoff (250ms, 1s, 4s). Retries only on transient errors (5xx, timeout, connection reset).
- **Circuit breaker**: Per-agent circuit opens after 10 consecutive failures over 60s. Opens for 30s, then half-open trial.
- **Timeouts**: 5s per LLM call, 1s per deterministic agent. Pipeline-level timeout 10s.
- **Graceful degradation**: If Classifier fails, fall back to a rule-based classifier (lower confidence, flagged in report). If Reporter fails, persist verdict + raw inputs and queue for async retry — never drop.
- **Idempotency**: All requests carry an `idempotency_key`. Duplicate keys return the cached verdict.
- **Dead-letter queue**: Failed Reporter calls land in `dlq_reports` table with full context; CLI command `chaincompliance dlq replay` re-runs them.

---

## 4. Agent Specifications

### 4.1 Transaction Classifier (LLM)

- **Purpose**: Assign a transaction `type` and preliminary `risk_tier` from on-chain context. Provides reasoning that downstream agents and human reviewers can audit.
- **Model**: `mimo-v2.5` (cost-optimized for high-volume classification)
- **Token estimate**: ~600 prompt + ~200 completion = **800 tokens/call**

```python
class TransactionEvent(BaseModel):
    tx_hash: str
    chain: Literal["ethereum", "bitcoin", "polygon", "arbitrum", "tron", "solana"]
    from_address: str
    to_address: str
    amount_usd: Decimal
    asset: str
    block_timestamp: datetime
    counterparty_labels: list[str] = []   # exchange, mixer, defi:uniswap, etc.
    metadata: dict[str, Any] = {}

class TransactionClassification(BaseModel):
    tx_hash: str
    tx_type: Literal["p2p_transfer", "exchange_deposit", "exchange_withdrawal",
                     "defi_swap", "bridge", "mixer_interaction", "nft_trade", "unknown"]
    risk_tier: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    confidence: float  # 0.0 - 1.0
    rationale: str     # 1-3 sentences, regulator-readable
    flags: list[str]   # ["mixer_proximity", "unhosted_wallet", "sanction_adjacent"]
```

**System prompt outline**:
> You are a blockchain transaction classifier for a regulated VASP. Given a transaction and its counterparty labels, assign a transaction type from the controlled vocabulary and a risk tier. Output strict JSON matching the TransactionClassification schema. Prefer LOW unless evidence supports otherwise. Cite specific evidence in `rationale` (max 3 sentences). Never speculate; if unsure, mark `unknown` with low confidence.

### 4.2 Sanctions Scanner (deterministic)

- **Purpose**: Match `from_address`, `to_address`, and any disclosed counterparty against sanctions lists. Zero false negatives is the goal.
- **Token estimate**: 0 tokens (deterministic)
- **Sources**: OFAC SDN (refreshed daily), EU consolidated list, UN consolidated, UK HMT, Canadian SEMA. Address lists are normalized to lowercase, indexed in a Bloom filter for O(1) negative lookup, then exact-match validated.

```python
class SanctionsHit(BaseModel):
    list_name: str            # "OFAC_SDN", "EU_CONSOLIDATED", ...
    matched_field: Literal["from_address", "to_address", "counterparty"]
    matched_value: str
    entity_name: str
    program: str              # "SDGT", "UKRAINE-EO13662", ...
    list_version: str         # ISO date of source list

class SanctionsResult(BaseModel):
    tx_hash: str
    hits: list[SanctionsHit]
    clean: bool
    scanned_at: datetime
    list_versions: dict[str, str]   # full provenance
```

### 4.3 AML Checker (deterministic)

- **Purpose**: Apply rule-based AML typologies. Each rule has a stable ID, a human-readable description, and a citation to the regulation it implements.
- **Token estimate**: 0 tokens (deterministic)

```python
class AMLRuleHit(BaseModel):
    rule_id: str              # "AML-STRUCT-001"
    rule_name: str            # "Structuring below CTR threshold"
    citation: str             # "31 CFR 1010.311"
    severity: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    evidence: dict[str, Any]  # {"window_24h_count": 9, "window_24h_total_usd": 9800}

class AMLResult(BaseModel):
    tx_hash: str
    rule_hits: list[AMLRuleHit]
    aggregate_severity: Literal["NONE", "LOW", "MEDIUM", "HIGH", "CRITICAL"]
    requires_sar: bool        # SAR filing trigger
    requires_ctr: bool        # CTR filing trigger ($10K+ rule)
```

**Rules implemented (v1)**:
- `AML-STRUCT-001`: Structuring (multiple sub-CTR transactions in 24h window)
- `AML-VEL-001`: Anomalous velocity (>5σ above counterparty's 30d baseline)
- `AML-PEEL-001`: Peel chain heuristic (long chain of small outputs from a single large input)
- `AML-MIX-001`: Mixer exposure (direct or 1-hop interaction with known mixer)
- `AML-TRAVEL-001`: Travel Rule threshold ($3K+ cross-VASP transfer requires originator/beneficiary info)
- `AML-DUST-001`: Dust attack pattern

### 4.4 Compliance Reporter (LLM)

- **Purpose**: Produce a regulator-grade narrative report when the verdict requires reporting (SAR, STR, Travel Rule). Output is structured and citation-rich.
- **Model**: `mimo-100t` (higher capability for nuanced narrative)
- **Token estimate**: ~1,500 prompt + ~800 completion = **2,300 tokens/call**
- **Invocation rate**: ~3% of transactions (only HIGH/CRITICAL or rule-triggered)

```python
class ComplianceReport(BaseModel):
    tx_hash: str
    report_type: Literal["SAR", "STR", "TRAVEL_RULE", "INTERNAL_AUDIT"]
    narrative: str                     # 200-500 word regulator-readable summary
    cited_evidence: list[CitedFact]    # each claim ties to source data
    recommended_action: Literal["FILE_SAR", "FILE_STR", "FREEZE", "MONITOR", "CLEAR"]
    classification: TransactionClassification
    sanctions: SanctionsResult
    aml: AMLResult
    generated_at: datetime
    model: str
    prompt_tokens: int
    completion_tokens: int

class CitedFact(BaseModel):
    claim: str
    source: Literal["classifier", "sanctions", "aml", "raw_event"]
    evidence_ref: str   # e.g. "aml.rule_hits[0]"
```

**System prompt outline**:
> You are drafting a compliance report for a financial regulator (FinCEN, FCA, BaFin, MAS, depending on jurisdiction). Use only the provided evidence. Cite every factual claim with an `evidence_ref` pointing at structured data. Use neutral, professional language. Recommend an action from the controlled vocabulary. Output strict JSON matching ComplianceReport. If evidence is insufficient for the report type requested, recommend `MONITOR` and explain why in the narrative.

---

## 5. Token Consumption Plan

### 5.1 Per-Agent Breakdown (per transaction)

| Agent | Calls/tx | Avg Tokens/Call | Tokens/tx |
|---|---|---|---|
| Transaction Classifier | 1.00 | 800 | 800 |
| Sanctions Scanner | 1.00 | 0 | 0 |
| AML Checker | 1.00 | 0 | 0 |
| Compliance Reporter | 0.03 (3% of tx) | 2,300 | 69 |
| **Total per tx** | | | **869 tokens** |

Plus pipeline overhead (orchestrator structured logs, no LLM calls): 0 tokens.

### 5.2 Volume Math to Hit 6M tokens/day

- Target throughput: **6,000,000 / 869 ≈ 6,900 transactions/day**
- This represents a small VASP or a sandbox/dev tier of a mid-size exchange.
- At a healthy mid-size VASP (500K tx/day) the same architecture would consume ~435M tokens/day — we deliberately scope v1 to a dev-tier ingest rate.

### 5.3 Daily / Weekly / Monthly Projections

| Window | Transactions | Tokens | Notes |
|---|---|---|---|
| Daily | 6,900 | 6.0M | Steady-state target |
| Weekly | 48,300 | 42.0M | Includes 5% weekend dip |
| Monthly | 207,000 | 180.0M | 30-day rolling |
| Quarterly | 621,000 | 540.0M | |

### 5.4 Scaling Strategy

| Scale Tier | Tx/day | Tokens/day | Architecture Change |
|---|---|---|---|
| Dev (v1) | 6.9K | 6M | Single SQLite, in-process orchestrator |
| Pilot | 100K | 87M | Postgres, Redis queue, 4 worker pool |
| Mid | 500K | 435M | Sharded Postgres, Kafka ingest, 16 workers, model routing (Haiku-tier for clearly LOW tx) |
| Enterprise | 5M | 4.3B | Multi-region, dedicated mimo throughput, cached classifier prompts (60%+ hit rate expected) |

**Cost levers** (applied in order as scale grows):
1. **Tier-based skip**: LOW-confidence classifier output already skips Reporter (current).
2. **Prompt caching**: Static system prompt + rule corpus cached → ~40% prompt-token reduction at scale.
3. **Model routing**: Use `mimo-v2.5` for classifier, `mimo-100t` only for Reporter. Already in v1.
4. **Batching**: Off-peak compliance reports batched at 16x for 25% throughput gain.
5. **Embedding shortcut**: At enterprise scale, classify via embedding-NN against a labeled corpus; LLM only fires on novel patterns (saves ~70% of classifier tokens).

---

## 6. Technical Stack

| Layer | Choice | Rationale |
|---|---|---|
| Language | Python 3.10+ | Pydantic v2, native async, ecosystem |
| LLM API | MiMo (OpenAI-compatible) at `https://platform.xiaomimimo.com/v1/chat/completions` | Project requirement; OpenAI SDK works unmodified |
| LLM Client | `openai.OpenAI` (sync) + `openai.AsyncOpenAI` (pipeline) with `httpx` retry | Battle-tested |
| Models | `mimo-v2.5` (classifier), `mimo-100t` (reporter) | Capability/cost split |
| Storage | SQLite (WAL mode) for v1; Postgres at pilot tier | Zero-ops for v1 |
| Schema | SQLAlchemy 2.0 + Alembic migrations | Type-safe |
| API | FastAPI + Uvicorn | Async, OpenAPI auto-gen |
| CLI | Click + Rich | Standard for ops tools |
| Web Dashboard | FastAPI + lightweight SPA (HTMX or Preact) | No heavyweight frontend |
| Validation | Pydantic v2 | Type contracts between agents |
| Tests | pytest + `pytest-asyncio` + `respx` (httpx mocking) | No network in CI |
| Sanctions data | Daily refresh job pulling OFAC SDN XML, EU CSV, UN XML | Cron + SQLite cache |
| Observability | structlog (JSON) + token-usage SQLite table | Auditability |
| Deploy (v1) | Single VM via Docker Compose | Simple |

---

## 7. Implementation Roadmap

### Phase 1 — MVP (Week 1–2)
- Pydantic models for all agent inputs/outputs
- Sanctions Scanner with OFAC SDN ingest
- AML Checker with 3 rules: STRUCT-001, MIX-001, TRAVEL-001
- Transaction Classifier wired to MiMo API
- SQLite schema + token-usage tracking
- pytest suite with mocked transports (no network)
- CLI: `chaincompliance check <tx_hash>` returns full verdict

**Exit criteria**: 1,000 sample transactions processed end-to-end with token tracking.

### Phase 2 — Pipeline Hardening (Week 3–4)
- Compliance Reporter (LLM) with citation enforcement
- Async orchestrator with retry, timeout, circuit breaker
- Idempotency layer
- Dead-letter queue + replay command
- FastAPI ingest endpoint `/v1/transactions`
- Web dashboard: queue view, verdict detail, token usage chart
- Daily sanctions list refresh job
- Add 3 more AML rules: VEL-001, PEEL-001, DUST-001

**Exit criteria**: Sustained 1 tx/sec for 24h with <0.1% pipeline errors.

### Phase 3 — Production Readiness (Week 5–6)
- Postgres migration path (Alembic)
- Prompt caching for static rule corpus
- Per-tenant API keys + rate limits
- Audit log export (JSONL, tamper-evident hash chain)
- Travel Rule payload generation (IVMS101 schema)
- Conformance test suite against published FinCEN typology examples
- Load test: 100 tx/sec sustained

**Exit criteria**: Pass external auditor's checklist on 50-tx sample.

### Phase 4 — Scale & Differentiate (Week 7+)
- Embedding-based classifier shortcut (cost reduction)
- Model routing layer (Haiku-tier for LOW-confidence classifier paths)
- Multi-region deploy
- Public sandbox + developer docs site
- SOC 2 Type I prep
- Customer pilot with 1–2 design-partner VASPs

**Exit criteria**: First paying pilot signed; 6M tokens/day sustained; SOC 2 audit kicked off.

---

## 8. Success Metrics

### 8.1 Token Targets

| Metric | Target |
|---|---|
| Daily token consumption | ≥ 6,000,000 |
| Token tracking accuracy | 100% (every call logged) |
| Cost per transaction | < $0.0015 at v1, < $0.0005 at enterprise |

### 8.2 Accuracy Benchmarks

| Metric | Target | How Measured |
|---|---|---|
| Sanctions false-negative rate | 0% | Replay against known-positive corpus (synthetic + published cases) |
| Sanctions false-positive rate | < 0.5% | Audit sample of clean tx flagged |
| Classifier accuracy | ≥ 92% on labeled set | 5K hand-labeled tx test set |
| Reporter citation completeness | 100% of factual claims cite evidence | Static check on output JSON |
| Reporter narrative usable without edits | ≥ 70% (analyst review) | Phase 3 measurement |

### 8.3 User / Operational Metrics

| Metric | Target |
|---|---|
| End-to-end p50 latency | < 1.5s |
| End-to-end p99 latency | < 5.0s |
| Pipeline error rate | < 0.1% |
| DLQ replay success rate | ≥ 99% |
| Dev onboarding time-to-first-verdict | < 10 minutes |

---

## 9. Risk Mitigation

### 9.1 Technical Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| LLM hallucinates a sanctions match | Med | Critical | Sanctions is deterministic-only; LLM never decides hits. Reporter only narrates; cannot create new SanctionsHit records. |
| Classifier confident-wrong on novel typology | Med | High | Confidence threshold gates Reporter invocation; low-confidence routes to human queue. |
| Stale sanctions list | Low | Critical | Daily refresh + freshness assertion in every verdict (`list_versions` field). Pipeline fails closed if list is >48h stale. |
| Rule-engine false positives drown analysts | High | Med | Per-rule severity tuning, suppression rules, weekly false-positive review job. |
| SQLite write contention | Med | Med | WAL mode, single-writer pattern, Postgres path ready. |

### 9.2 API Dependencies

| Dependency | Risk | Mitigation |
|---|---|---|
| MiMo API outage | Pipeline halts on LLM steps | Circuit breaker + DLQ; deterministic verdict still returned (Classifier degrades to rule-based fallback) |
| MiMo API latency spike | p99 latency breach | Per-call timeout, parallel deterministic agents return fast results regardless |
| MiMo API pricing or quota change | Cost / throughput impact | Token budget enforced per tenant; alert at 80% of daily quota |
| OFAC list endpoint change | Sanctions data stale | Pinned source URL + checksum; multi-source fallback (commercial feed as backup) |

### 9.3 Scaling Challenges

| Challenge | Mitigation |
|---|---|
| 100x throughput growth | Postgres + Redis queue path is pre-designed (Phase 3) |
| Per-tenant cost runaway | Per-tenant token quota + circuit-break at 120% of forecast |
| Classifier prompt bloat as rules grow | Static-prompt prompt-caching plus rule library externalized to retrieval |
| Audit retention | Tamper-evident JSONL export; 7-year retention satisfies most jurisdictions |

### 9.4 Regulatory / Trust Risks

- **"Black box" objection from regulators**: Every LLM output is structurally bounded (Pydantic), every claim cites evidence, every decision has a deterministic-result anchor. The LLM is a *narrator*, not a *decider*, for any regulator-facing output.
- **Jurisdictional drift**: Rule library is external config with citation; new jurisdictions added without code changes.

---

## 10. Grant Application Narrative

### 10.1 Why ChainCompliance Deserves MiMo Tokens

Compliance is one of the few domains where LLM cost is justifiable per-transaction: a single missed sanctions hit can cost a VASP $10M+ in fines, and an analyst's hour costs $80–$200. Replacing analyst minutes with sub-cent inference is a clear value exchange.

ChainCompliance is engineered to **consume tokens responsibly and visibly**:

- Every LLM call is logged to SQLite with `prompt_tokens`, `completion_tokens`, `agent`, `model`, and `tx_hash`. There is no hidden inference.
- Token consumption is bounded by transaction volume, not by chat length or agent loops. The pipeline is finite-step and predictable.
- The deterministic-first architecture means we **don't waste tokens** on transactions a rule could have decided. Reporter — the expensive agent — fires on ~3% of transactions.

This makes ChainCompliance a high-quality showcase for MiMo: a real-world, regulated, audit-required use case where token spend has direct ROI and full transparency.

### 10.2 Ecosystem Benefits

- **Reference architecture for regulated AI**: The hybrid deterministic + LLM pattern, with strict citation enforcement, is reusable across legal-tech, healthcare, and tax. We will publish the orchestrator + Pydantic contracts as an open-source library.
- **Compliance as a public good**: Once mature, the rule library and sanctions ingestion can be open-sourced as a reference implementation, lowering the cost of compliance for smaller VASPs that can't afford Chainalysis-tier vendors.
- **Token-tracking pattern**: Per-call SQLite tracking with per-agent attribution is a pattern most production agent systems lack. We'll document it.
- **Pipeline-grade test harness**: The `respx`-mocked test suite (no network) is a reusable pattern for any team building on OpenAI-compatible APIs.

### 10.3 Long-Term Vision

In 12–24 months, ChainCompliance becomes:

1. **The default open-source compliance pipeline** for VASPs who don't want vendor lock-in. Apache 2.0 licensed core, optional managed service for ops support.
2. **A multi-jurisdictional rule library** maintained by the community, with regulator-facing citations, similar to OpenSCAP for security compliance.
3. **A real-time risk graph**, where the Classifier's accumulated outputs build a labeled graph of on-chain entities — feeding back into both the Classifier and external researchers.
4. **The reference for "explainable AI in regulated workflows"**, cited as the pattern for FinCEN and FCA guidance on AI use in BSA/AML programs.

The MiMo grant accelerates Phases 2–4. With it, ChainCompliance reaches the first paying pilot in 6 weeks instead of 6 months, demonstrates sustained 6M tokens/day on real-world traffic, and proves that high-volume, high-trust, agent-driven workflows are commercially viable on MiMo infrastructure.

---

*Document version 1.0 — 2026-05-22*


---

## Frontend (React Web Application)

### Tech Stack
| Layer | Technology |
|-------|-----------|
| Framework | Next.js 14 (App Router) |
| Language | TypeScript |
| Styling | Tailwind CSS + shadcn/ui |
| State | Zustand |
| Data Fetching | TanStack Query (React Query) |
| Charts | Recharts + D3.js |
| WebSocket | native WebSocket for real-time feeds |
| Build | Vite (for dev), Next.js (production) |

### Pages
| # | Page |
|---|------|
| 1 | Compliance Dashboard |
| 2 | Transaction Scanner |
| 3 | Risk Assessment |
| 4 | Regulatory Alerts |
| 5 | Report Generator |

### Key Components
- `<ComplianceScore />`
- `<TransactionFlow />`
- `<JurisdictionMap />`
- `<RiskMatrix />`
- `<AuditTrail />`

### API Integration
The React frontend connects to the FastAPI backend:
- REST endpoints for CRUD operations and historical data
- WebSocket for real-time streaming (alerts, live metrics)
- Authentication via JWT tokens

### Design System
- Dark theme (primary: slate-900, accent: brand color per project)
- Responsive: mobile-first, works on tablet and desktop
- Accessible: WCAG 2.1 AA compliant
- Animations: Framer Motion for transitions

