import unittest
from unittest.mock import patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.db.session import Base
from app.models import Lead, ActionEvent
from app.agent.orchestrator import run_agent

class AgentReliabilityTests(unittest.TestCase):
    def test_provider_failure_returns_fallback_and_records_failure(self):
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(engine)
        Session = sessionmaker(bind=engine)
        db = Session()
        lead = Lead(name="Failure Test", email="failure@example.test")
        db.add(lead)
        db.commit()
        previous_key = settings.deepseek_api_key
        settings.deepseek_api_key = "test-key"
        try:
            with patch("app.agent.orchestrator.OpenAI", side_effect=RuntimeError("simulated provider outage")):
                reply, actions = run_agent([], "Tell me about CRM pricing", lead, db)
            self.assertIn("trouble reaching the AI service", reply)
            metrics = db.query(ActionEvent).filter(ActionEvent.action_type == "ai_interaction_metrics").first()
            self.assertIsNotNone(metrics)
            self.assertEqual(metrics.details["status"], "failed")
            self.assertEqual(metrics.details["model_calls"], 0)
        finally:
            settings.deepseek_api_key = previous_key
            db.close()
            engine.dispose()

if __name__ == "__main__":
    unittest.main()
