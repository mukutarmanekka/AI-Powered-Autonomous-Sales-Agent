import unittest
from app.agent.sales_agent import fallback_reply

class AgentFallbackTests(unittest.TestCase):
    def test_pricing_uses_catalogue_values(self):
        reply = fallback_reply("What is the pricing?")
        self.assertIn("INR 800", reply)
        self.assertIn("INR 1,400", reply)
        self.assertIn("INR 2,600", reply)
        self.assertNotIn("INR 499", reply)

    def test_discount_is_not_approved(self):
        reply = fallback_reply("Can you give me a discount?")
        self.assertIn("can't approve", reply)

    def test_opt_out_is_acknowledged(self):
        reply = fallback_reply("Please unsubscribe me")
        self.assertIn("stop follow-ups", reply)

if __name__ == "__main__":
    unittest.main()
