from chaincompliance.agents.transaction_scanner import TransactionScanner

class TestScanner:
    def setup_method(self):
        self.scanner = TransactionScanner()
    def test_scan_transaction(self):
        tx = self.scanner.scan_transaction("0xabc123")
        assert tx.tx_hash == "0xabc123"
        assert tx.value_usd > 0
    def test_scan_wallet(self):
        txs = self.scanner.scan_wallet("0x1234")
        assert len(txs) == 20
    def test_check_sanctions_clean(self):
        assert not self.scanner.check_sanctions("0x1234")
    def test_check_sanctions_hit(self):
        assert self.scanner.check_sanctions("0xdead000000000000000000000000000000000001")
