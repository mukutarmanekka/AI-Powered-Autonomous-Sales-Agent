import unittest
from app.services.catalog import PRODUCTS, CATALOG_SOURCE

class CatalogTests(unittest.TestCase):
    def test_catalog_has_all_zoho_crm_editions(self):
        self.assertEqual([p["id"] for p in PRODUCTS], ["free", "standard", "professional", "enterprise", "ultimate"])

    def test_india_price_snapshot(self):
        standard = next(p for p in PRODUCTS if p["id"] == "standard")
        self.assertEqual(standard["price_inr_annual"], 800)
        self.assertEqual(standard["price_inr_monthly"], 1300)
        self.assertIn("zoho.com", CATALOG_SOURCE["url"])

if __name__ == "__main__":
    unittest.main()
