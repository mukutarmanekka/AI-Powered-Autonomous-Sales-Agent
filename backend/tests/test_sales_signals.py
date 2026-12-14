import unittest
from app.services.sales_signals import classify_sales_signals

class SalesSignalTests(unittest.TestCase):
    def test_detects_competitor_pricing_and_objection(self):
        result = classify_sales_signals("Salesforce is a competitor, but your Professional plan seems expensive.")
        self.assertIn("competitor_comparison", result["intents"])
        self.assertIn("pricing", result["intents"])
        self.assertIn("competitor", result["objections"])
        self.assertIn("price", result["objections"])
        self.assertIn("Professional", result["product_interest"])

    def test_detects_opt_out(self):
        result = classify_sales_signals("Please stop and do not contact me.")
        self.assertIn("opt_out", result["intents"])

if __name__ == "__main__":
    unittest.main()
