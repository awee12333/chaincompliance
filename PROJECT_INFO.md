# ChainCompliance

## Domain
Compliance

## Description
Automated regulatory compliance checking for blockchain transactions

## Multi-Agent Architecture
- Agent 1: Transaction Classifier
- Agent 2: AML Checker
- Agent 3: Sanctions Scanner
- Agent 4: Compliance Reporter

## Target Token Consumption
~6M/day

## MiMo API Integration
- Model: mimo-v2.5 (or mimo-100t)
- Endpoint: OpenAI-compatible (https://platform.xiaomimimo.com/v1/chat/completions)
- Pattern: Multi-agent pipeline with token tracking

## Key Patterns (from successful repos)
1. Deterministic + LLM hybrid (verified facts → LLM reasoning)
2. Pydantic models for type safety
3. SQLite token tracking
4. CLI + Web dashboard
5. Async pipeline with retry logic
6. Comprehensive test suite
7. Proof bundle (screenshots, reports)
