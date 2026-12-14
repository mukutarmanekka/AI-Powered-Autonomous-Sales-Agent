from openai import OpenAI
from app.core.config import settings
from app.services.catalog import PRODUCTS

SYSTEM_PROMPT = """You are SalesPilot, a helpful and honest B2B SaaS sales assistant. Use only the supplied product catalogue for product facts and prices. Never invent discounts, availability, certifications, integrations, bookings, or completed actions. Ask concise contextual questions to understand customer needs, team size, budget and timeline. For unauthorised discounts, explain you cannot approve one and offer a human review. If information conflicts, ask for clarification. Respect opt-outs. Do not claim an action succeeded unless a verified backend action confirms it. Be transparent that you are an AI assistant."""

def fallback_reply(message: str) -> str:
    text = message.lower()
    if any(x in text for x in ["stop", "unsubscribe", "don't contact", "do not contact"]):
        return "I understand. I'll record that you do not want further contact and stop follow-ups."
    if "discount" in text or "cheaper" in text:
        return "I can't approve an unauthorised discount. I can explain the available plans or arrange for a sales representative to review your requirements."
    if any(x in text for x in ["price", "pricing", "cost"]):
        return "Our listed plans are Starter at INR 499, Professional at INR 1,499, and Business at INR 3,999 per user/month. Enterprise pricing is custom. What team size and capabilities are you looking for?"
    if any(x in text for x in ["competitor", "compare", "alternative"]):
        return "I can help compare requirements, but I won't make unsupported claims about another provider. Which features matter most to your team?"
    return "Thanks for sharing that. To recommend the right option, could you tell me about your team size, the workflow you're trying to improve, and your expected timeline?"

def generate_reply(history: list[dict[str, str]], user_message: str) -> str:
    if not settings.openai_api_key:
        return fallback_reply(user_message)
    try:
        client = OpenAI(api_key=settings.openai_api_key)
        messages = [{"role": "system", "content": SYSTEM_PROMPT + "\nProduct catalogue:\n" + str(PRODUCTS)}]
        messages.extend(history[-12:])
        messages.append({"role": "user", "content": user_message})
        result = client.chat.completions.create(model=settings.openai_model, messages=messages, temperature=0.3)
        return result.choices[0].message.content or fallback_reply(user_message)
    except Exception:
        return "I'm having trouble reaching the AI service right now. I can still help with basic product information, or arrange a human sales representative to follow up."
