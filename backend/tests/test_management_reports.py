import unittest
from datetime import datetime, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db.session import Base
from app.models import Lead, ActionEvent
from app.services.management_reports import build_management_report, persist_daily_report
from app.services.analytics import build_sales_summary

class ManagementReportTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
        self.db = self.Session()
        self.lead = Lead(name="Report Test", email="report@example.test", company="Report Co", status="lost", score=40)
        self.db.add(self.lead)
        self.db.flush()
        self.db.add(ActionEvent(lead_id=self.lead.id, action_type="ai_interaction_metrics", details={"status":"success","latency_ms":1200,"prompt_tokens":1000,"completion_tokens":200,"total_tokens":1200,"estimated_cost_usd":0.00027}))
        self.db.add(ActionEvent(lead_id=self.lead.id, action_type="conversation_turn", details={"intents":["pricing"],"objections":["price"],"product_interest":["Professional"]}))
        self.db.add(ActionEvent(lead_id=self.lead.id, action_type="lost_sale_recorded", details={"reason":"Budget exceeded"}))
        self.db.commit()

    def tearDown(self):
        self.db.close()
        self.engine.dispose()

    def test_report_contains_ai_metrics_and_management_insights(self):
        report = build_management_report(self.db)
        self.assertEqual(report["ai_performance"]["interactions"], 1)
        self.assertEqual(report["ai_performance"]["successful_interactions"], 1)
        self.assertEqual(report["business_summary"]["customer_intents"][0]["intent"], "pricing")
        self.assertEqual(report["business_summary"]["objections"][0]["objection"], "price")
        self.assertEqual(report["business_summary"]["product_demand"][0]["product"], "Professional")
        self.assertEqual(report["business_summary"]["lost_sales"]["count"], 1)

    def test_daily_report_is_persisted_and_upserted(self):
        first = persist_daily_report(self.db)
        second = persist_daily_report(self.db)
        self.assertEqual(first["id"], second["id"])

if __name__ == "__main__":
    unittest.main()
