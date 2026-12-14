import unittest
from types import SimpleNamespace
from app.services.qualification import qualify_lead

class QualificationTests(unittest.TestCase):
    def lead(self, **overrides):
        values = {"id": 7, "company": "Northstar", "team_size": "8", "budget": "1500", "need": "Workflow automation", "timeline": "This month", "do_not_contact": False}
        values.update(overrides)
        return SimpleNamespace(**values)

    def test_complete_discovery_is_qualified(self):
        result = qualify_lead(self.lead())
        self.assertEqual(result["score"], 100)
        self.assertEqual(result["status"], "qualified")
        self.assertEqual(result["missing_information"], [])

    def test_partial_discovery_is_nurturing(self):
        result = qualify_lead(self.lead(team_size="", budget="", timeline=""))
        self.assertEqual(result["score"], 40)
        self.assertEqual(result["status"], "nurturing")
        self.assertEqual(len(result["missing_information"]), 3)

    def test_empty_discovery_is_new(self):
        result = qualify_lead(self.lead(company="", team_size="", budget="", need="", timeline=""))
        self.assertEqual(result["score"], 0)
        self.assertEqual(result["status"], "new")

    def test_opt_out_overrides_score(self):
        result = qualify_lead(self.lead(do_not_contact=True))
        self.assertEqual(result["score"], 100)
        self.assertEqual(result["status"], "do_not_contact")
        self.assertIn("Do not contact", result["recommendation"])

if __name__ == "__main__":
    unittest.main()
