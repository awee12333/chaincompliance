import pytest, json, httpx, respx
from chaincompliance.pipeline import CompliancePipeline

MOCK_RESP = {"choices":[{"message":{"content":json.dumps({"checks":[{"check_type":"sanctions","result":"pass","details":"Clean","jurisdiction":"US","confidence":0.9}],"jurisdictions_affected":["US"],"summary":"Clean transaction","risk_level":"clean","flags":[],"recommended_actions":[]})}}],"usage":{"prompt_tokens":500,"completion_tokens":100}}

@pytest.mark.asyncio
class TestPipeline:
    @respx.mock
    async def test_check_transaction(self, db_path):
        respx.post("https://api.xiaomimimo.com/v1/chat/completions").mock(return_value=httpx.Response(200, json=MOCK_RESP))
        pipeline = CompliancePipeline(db_path=db_path)
        report = await pipeline.check_transaction("0xtest123")
        assert report.target == "0xtest123"
        assert report.target_type == "transaction"
