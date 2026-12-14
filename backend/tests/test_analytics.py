import unittest
from datetime import datetime, timedelta, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db.session import Base
from app.models import Lead, FollowUp, DemoBooking, HumanEscalation, ActionEvent
from app.services.analytics import build_sales_summary

class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
        self.db = self.Session()
        lead = Lead(name="Analytics Test", email="analytics@example.test", company="Test Co", status="qualified", score=100, consent_to_follow_up=True)
        self.db.add(lead)
        self.db.flush()
        self.db.add(FollowUp(lead_id=lead.id, scheduled_at=datetime.now(timezone.utc)+timedelta(days=1), message="Follow-up", status="scheduled"))
        self.db.add(DemoBooking(lead_id=lead.id, requested_for=datetime.now(timezone.utc)+timedelta(days=2), status="requested"))
        self.db.add(HumanEscalation(lead_id=lead.id, reason="Test escalation", status="open"))
        self.db.add(ActionEvent(lead_id=lead.id, action_type="conversion_confirmed", status="completed", details={"source":"human_confirmed"}))
        self.db.commit()

    def tearDown(self):
        self.db.close()
        self.engine.dispose()

    def test_summary_counts_persisted_records(self):
        result = build_sales_summary(self.db)
        self.assertEqual(result["metrics"]["total_leads"], 1)
        self.assertEqual(result["metrics"]["qualified_leads"], 1)
        self.assertEqual(result["metrics"]["demo_requests"], 1)
        self.assertEqual(result["metrics"]["followups_scheduled"], 1)
        self.assertEqual(result["metrics"]["open_escalations"], 1)
        self.assertEqual(result["metrics"]["verified_conversions"], 1)
        self.assertEqual(len(result["daily_leads"]), 7)

if __name__ == "__main__":
    unittest.main()
