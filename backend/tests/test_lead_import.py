import unittest
from app.services.lead_import import parse_leads_csv

class LeadImportTests(unittest.TestCase):
    def test_parses_leads_and_explicit_consent(self):
        content = "name,email,company,team_size,budget,need,timeline,consent_to_follow_up\nAsha,asha@example.test,Northstar,8,2000,Automation,30 days,true\n"
        leads, errors = parse_leads_csv(content)
        self.assertEqual(len(leads), 1)
        self.assertEqual(leads[0]["name"], "Asha")
        self.assertTrue(leads[0]["consent_to_follow_up"])
        self.assertEqual(errors, [])

    def test_invalid_rows_are_skipped(self):
        content = "name,email\nMissing Email,\nValid,valid@example.test\n"
        leads, errors = parse_leads_csv(content)
        self.assertEqual(len(leads), 1)
        self.assertEqual(len(errors), 1)

    def test_required_headers_are_enforced(self):
        with self.assertRaises(ValueError):
            parse_leads_csv("full_name,email_address\nAsha,asha@example.test\n")

if __name__ == "__main__":
    unittest.main()
