import unittest
from datetime import datetime, timedelta, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db.session import Base
from app.models import Lead, FollowUp, DemoBooking, HumanEscalation
from app.agent.orchestrator import execute_tool

class AgentToolTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
        self.db = self.Session()
        self.lead = Lead(name="Test Prospect", email="test@example.test", company="Example", team_size="5", budget="1000", need="CRM", timeline="30 days", consent_to_follow_up=True)
        self.db.add(self.lead)
        self.db.commit()
        self.db.refresh(self.lead)

    def tearDown(self):
        self.db.close()
        self.engine.dispose()

    def future(self):
        return (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()

    def test_schedule_followup_requires_consent_and_persists(self):
        result = execute_tool("schedule_in_app_followup", {"scheduled_at": self.future(), "message": "Check in"}, self.lead, self.db)
        self.assertTrue(result["ok"])
        self.assertEqual(self.db.query(FollowUp).count(), 1)
        self.assertFalse(result["external_message_sent"])

    def test_schedule_followup_blocked_without_consent(self):
        self.lead.consent_to_follow_up = False
        self.db.commit()
        with self.assertRaises(ValueError):
            execute_tool("schedule_in_app_followup", {"scheduled_at": self.future(), "message": "Check in"}, self.lead, self.db)

    def test_demo_is_request_not_confirmed_booking(self):
        result = execute_tool("request_demo", {"requested_for": self.future(), "notes": "Test"}, self.lead, self.db)
        self.assertEqual(result["status"], "requested")
        self.assertTrue(result["human_confirmation_required"])
        self.assertEqual(self.db.query(DemoBooking).count(), 1)

    def test_escalation_is_persisted(self):
        result = execute_tool("escalate_to_human", {"reason": "Needs enterprise quote", "priority": "high"}, self.lead, self.db)
        self.assertEqual(result["status"], "open")
        self.assertEqual(self.db.query(HumanEscalation).count(), 1)

    def test_opt_out_cancels_scheduled_followups(self):
        self.db.add(FollowUp(lead_id=self.lead.id, scheduled_at=datetime.now(timezone.utc) + timedelta(days=1), message="Follow up", status="scheduled"))
        self.db.commit()
        result = execute_tool("record_opt_out", {}, self.lead, self.db)
        self.assertTrue(result["do_not_contact"])
        self.assertEqual(result["cancelled_followups"], 1)
        self.assertEqual(self.db.query(FollowUp).first().status, "cancelled")

if __name__ == "__main__":
    unittest.main()
