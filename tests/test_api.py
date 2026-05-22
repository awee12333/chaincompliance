from fastapi.testclient import TestClient
from chaincompliance.api.app import app

class TestAPI:
    def setup_method(self):
        self.client = TestClient(app)
    def test_status(self):
        assert self.client.get("/api/status").status_code == 200
    def test_reports(self):
        assert self.client.get("/api/reports").status_code == 200
