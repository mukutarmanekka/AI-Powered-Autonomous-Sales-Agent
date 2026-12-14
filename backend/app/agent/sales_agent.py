from openai import OpenAI
from app.core.config import settings
from app.services.catalog import PRODUCTS, CATALOG_SOURCE

SYSTEM_PROMPT = """You are SalesPilot, an honest B2B sales assistant for a Zoho CRM reference workflow.
Use only the supplied official-source catalogue snapshot for product facts and prices. State whether
a price is annual-billing or monthly-billing, and mention taxes are additional. Do not invent discounts,
availability, certifications, integrations, bookings, or completed actions. Ask concise discovery
questions to understand company, team size, budget, business need and timeline. Never infer missing
facts. For unauthorised discounts, explain you cannot approve one and offer a human review.
If information conflicts, ask for clarification. Respect opt-outs. Do not claim an action succeeded
unless a verified backend action confirms it. Be transparent that you are an AI assistant.
The product source snapshot may need re-verification before live commercial use.
"""

def fallback_reply(message: str) -> str:
    text = message.lower()
    if any(x in text for x in ["stop", "unsubscribe", "don't contact", "do not contact"]):
        return "I understand. I'll record that you do not want further contact and stop follow-ups."
    if "discount" in text or "cheaper" in text:
        return "I can't approve an unauthorised discount. I can explain Zoho CRM's listed editions or arrange for a sales representative to review your requirements."
    if any(x in text for x in ["price", "pricing", "cost"]):
        lines = ["Zoho CRM India listed pricing (per user/month):"]
        for plan in PRODUCTS:
            if plan["id"] == "free":
                lines.append("Free: up to 3 users.")
            else:
                lines.append(f'{plan["name"]}: INR {plan["price_inr_annual"]:,} with annual billing or INR {plan["price_inr_monthly"]:,} month-to-month.')
        lines.append("Local taxes such as GST are additional. These figures come from the official comparison snapshot and should be rechecked before a live quote.")
        return " ".join(lines)
    if any(x in text for x in ["competitor", "compare", "alternative"]):
        return "I can compare options against your requirements, but I won't make unsupported claims about another provider. Which CRM capabilities matter most to your team?"
    if any(x in text for x in ["zoho", "plan", "edition", "features"]):
        return "Zoho CRM has Free, Standard, Professional, Enterprise and Ultimate editions. What team size and capabilities are you looking for? I can narrow down the options using the official plan catalogue."
    return "Thanks for sharing that. To recommend the right option, could you tell me about your company, team size, budget, the workflow you're trying to improve, and your expected timeline?"

def generate_reply(history: list[dict[str, str]], user_message: str) -> str:
    if not settings.openai_api_key:
        return fallback_reply(user_message)
    try:
        client = OpenAI(api_key=settings.openai_api_key)
        catalogue_context = {"source": CATALOG_SOURCE, "plans": PRODUCTS}
        messages = [{"role": "system", "content": SYSTEM_PROMPT + "\nVerified product catalogue snapshot:\n" + str(catalogue_context)}]
        messages.extend(history[-12:])
        messages.append({"role": "user", "content": user_message})
        result = client.chat.completions.create(model=settings.openai_model, messages=messages, temperature=0.2)
        return result.choices[0].message.content or fallback_reply(user_message)
    except Exception:
        return "I'm having trouble reaching the AI service right now. I can still share the locally stored Zoho CRM plan information or arrange a human sales review."
