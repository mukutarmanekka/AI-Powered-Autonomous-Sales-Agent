"""Zoho CRM plan snapshot transcribed from official Zoho India comparison pages.
Prices are INR per user/month; taxes may apply. Verify the source before quoting to a prospect.
"""
CATALOG_SOURCE = {
    "name": "Zoho CRM India official edition comparison",
    "url": "https://www.zoho.com/crm/complete-feature-list.html",
    "publisher_update_date": "not displayed on retrieved comparison page",
    "verified_at": "2026-12-14",
    "currency": "INR",
    "tax_note": "Local taxes (including GST) are additional.",
}

PRODUCTS = [
    {"id": "free", "name": "Free", "price_inr_annual": 0, "price_inr_monthly": 0, "billing": "Free for up to 3 users", "best_for": "Very small teams evaluating core CRM", "highlights": ["Lead, contact and deal tracking"], "source": CATALOG_SOURCE},
    {"id": "standard", "name": "Standard", "price_inr_annual": 800, "price_inr_monthly": 1300, "billing": "Per user/month", "best_for": "Teams needing core CRM and sales automation", "highlights": ["Sales forecasting", "Scoring rules", "Charts and KPIs", "Document library"], "source": CATALOG_SOURCE},
    {"id": "professional", "name": "Professional", "price_inr_annual": 1400, "price_inr_monthly": 2100, "billing": "Per user/month", "best_for": "Teams needing process and inventory capabilities", "highlights": ["Everything in Standard", "Process management / Blueprint", "Inventory management"], "source": CATALOG_SOURCE},
    {"id": "enterprise", "name": "Enterprise", "price_inr_annual": 2400, "price_inr_monthly": 3000, "billing": "Per user/month", "best_for": "Organisations needing advanced customisation and AI capabilities", "highlights": ["Everything in Professional", "Territory management", "Zia AI capabilities", "Custom modules and developer tools", "Sandbox"], "source": CATALOG_SOURCE},
    {"id": "ultimate", "name": "Ultimate", "price_inr_annual": 2600, "price_inr_monthly": 3200, "billing": "Per user/month", "best_for": "Organisations needing higher feature limits and advanced analytics", "highlights": ["Everything in Enterprise", "Enhanced feature limits", "Advanced CRM analytics"], "source": CATALOG_SOURCE},
]
