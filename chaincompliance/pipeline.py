from __future__ import annotations
import asyncio, uuid, json
from .agents.transaction_scanner import TransactionScanner
from .agents.sanctions_checker import SanctionsChecker
from .agents.aml_analyzer import AMLAnalyzer
from .agents.regulatory_classifier import RegulatoryClassifier
from .agents.report_generator import ReportGenerator
from .token_tracker import TokenTracker
from .models import ComplianceReport
from .db import get_db

class CompliancePipeline:
    def __init__(self, db_path: str | None = None):
        self.run_id = uuid.uuid4().hex[:16]
        self.db_path = db_path
        self.tracker = TokenTracker(self.run_id, db_path)

    async def check_transaction(self, tx_hash: str) -> ComplianceReport:
        scanner = TransactionScanner()
        tx = scanner.scan_transaction(tx_hash)

        # Parallel LLM checks
        sanctions = SanctionsChecker(tracker=self.tracker)
        aml = AMLAnalyzer(tracker=self.tracker)
        reg = RegulatoryClassifier(tracker=self.tracker)
        try:
            results = await asyncio.gather(
                sanctions.check(tx),
                aml.analyze([tx]),
                reg.classify(tx),
                return_exceptions=True,
            )
            all_checks = []
            jurisdictions = []
            for r in results:
                if isinstance(r, tuple): all_checks.extend(r[0]); jurisdictions.extend(r[1])
                elif isinstance(r, list): all_checks.extend(r)
        finally:
            await sanctions.close(); await aml.close(); await reg.close()

        # Generate report
        reporter = ReportGenerator(tracker=self.tracker)
        try:
            report_data = await reporter.generate(tx_hash, all_checks, jurisdictions)
        except Exception:
            report_data = {"summary": "Error", "risk_level": "clean", "flags": []}
        finally:
            await reporter.close()

        report = ComplianceReport(
            run_id=self.run_id, target=tx_hash, target_type="transaction",
            risk_level=report_data.get("risk_level", "clean"),
            checks=all_checks, flags=report_data.get("flags", []),
            summary=report_data.get("summary", ""),
            jurisdictions_affected=jurisdictions,
        )
        self._persist(report)
        return report

    async def check_wallet(self, address: str) -> ComplianceReport:
        scanner = TransactionScanner()
        txs = scanner.scan_wallet(address)
        aml = AMLAnalyzer(tracker=self.tracker)
        reg = RegulatoryClassifier(tracker=self.tracker)
        try:
            aml_checks, (reg_checks, jurisdictions) = await asyncio.gather(
                aml.analyze(txs), reg.classify(txs[0]) if txs else ([], []),
                return_exceptions=True,
            )
            if isinstance(aml_checks, Exception): aml_checks = []
            if isinstance(reg_checks, Exception): reg_checks, jurisdictions = [], []
        finally:
            await aml.close(); await reg.close()
        all_checks = (aml_checks if isinstance(aml_checks, list) else []) + (reg_checks if isinstance(reg_checks, list) else [])
        reporter = ReportGenerator(tracker=self.tracker)
        try:
            report_data = await reporter.generate(address, all_checks, jurisdictions if isinstance(jurisdictions, list) else [])
        except Exception:
            report_data = {"summary": "Error", "risk_level": "clean", "flags": []}
        finally:
            await reporter.close()
        report = ComplianceReport(run_id=self.run_id, target=address, target_type="wallet",
            risk_level=report_data.get("risk_level", "clean"), checks=all_checks,
            flags=report_data.get("flags", []), summary=report_data.get("summary", ""))
        self._persist(report)
        return report

    def _persist(self, report: ComplianceReport):
        conn = get_db(self.db_path)
        conn.execute("INSERT OR REPLACE INTO reports (run_id,target,target_type,risk_level,summary) VALUES (?,?,?,?,?)",
            (report.run_id, report.target, report.target_type, report.risk_level, report.summary))
        conn.commit()
