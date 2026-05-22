import pytest, json, httpx, respx
from chaincompliance.agents.sanctions_checker import SanctionsChecker
from chaincompliance.agents.aml_analyzer import AMLAnalyzer
from chaincompliance.agents.regulatory_classifier import RegulatoryClassifier
from chaincompliance.token_tracker import TokenTracker
from chaincompliance.models import Transaction

MOCK_SANCTIONS = {"choices":[{"message":{"content":json.dumps({"checks":[{"check_type":"sanctions","result":"pass","details":"No match","jurisdiction":"US","confidence":0.95}]})}}],"usage":{"prompt_tokens":500,"completion_tokens":100}}
MOCK_AML = {"choices":[{"message":{"content":json.dumps({"checks":[{"check_type":"aml","result":"review","details":"Structuring pattern","jurisdiction":"GLOBAL","confidence":0.7}]})}}],"usage":{"prompt_tokens":600,"completion_tokens":120}}
MOCK_REG = {"choices":[{"message":{"content":json.dumps({"checks":[{"check_type":"travel_rule","result":"fail","details":"Exceeds threshold","jurisdiction":"EU","confidence":0.9}],"jurisdictions_affected":["US","EU"]})}}],"usage":{"prompt_tokens":700,"completion_tokens":150}}

@pytest.fixture
def tracker(db_path):
    return TokenTracker("test", db_path)
@pytest.fixture
def sample_tx():
    return Transaction(tx_hash="0xtest", from_addr="0xA", to_addr="0xB", value_usd=50000)

@pytest.mark.asyncio
class TestSanctionsChecker:
    @respx.mock
    async def test_check(self, tracker, sample_tx):
        respx.post("https://api.xiaomimimo.com/v1/chat/completions").mock(return_value=httpx.Response(200, json=MOCK_SANCTIONS))
        agent = SanctionsChecker(tracker=tracker)
        checks = await agent.check(sample_tx)
        await agent.close()
        assert len(checks) == 1
        assert checks[0].result == "pass"

@pytest.mark.asyncio
class TestAMLAnalyzer:
    @respx.mock
    async def test_analyze(self, tracker, sample_tx):
        respx.post("https://api.xiaomimimo.com/v1/chat/completions").mock(return_value=httpx.Response(200, json=MOCK_AML))
        agent = AMLAnalyzer(tracker=tracker)
        checks = await agent.analyze([sample_tx])
        await agent.close()
        assert len(checks) == 1
        assert checks[0].check_type == "aml"

@pytest.mark.asyncio
class TestRegulatoryClassifier:
    @respx.mock
    async def test_classify(self, tracker, sample_tx):
        respx.post("https://api.xiaomimimo.com/v1/chat/completions").mock(return_value=httpx.Response(200, json=MOCK_REG))
        agent = RegulatoryClassifier(tracker=tracker)
        checks, jurisdictions = await agent.classify(sample_tx)
        await agent.close()
        assert len(checks) == 1
        assert "US" in jurisdictions
