def classify_sales_signals(message: str):
    text = message.lower()
    intent_rules = {
        "pricing": ["price", "pricing", "cost", "budget", "expensive", "cheap"],
        "product_information": ["feature", "plan", "edition", "zoho", "crm", "integration"],
        "competitor_comparison": ["competitor", "compare", "salesforce", "hubspot", "alternative"],
        "demo_request": ["demo", "demonstration", "show me"],
        "purchase_readiness": ["buy", "purchase", "subscribe", "sign up", "proceed"],
        "undecided": ["not sure", "undecided", "thinking", "considering", "not ready"],
        "implementation": ["migration", "implementation", "onboarding", "setup"],
        "opt_out": ["stop", "unsubscribe", "don't contact", "do not contact", "no more messages"],
    }
    objection_rules = {
        "price": ["expensive", "too costly", "over budget", "can't afford", "cannot afford", "price is high"],
        "competitor": ["salesforce", "hubspot", "competitor", "alternative"],
        "timing": ["not ready", "later", "next quarter", "no time", "delay"],
        "complexity": ["too complex", "difficult to use", "complicated"],
        "missing_capability": ["doesn't support", "does not support", "missing feature", "lack of"],
        "trust": ["not sure i trust", "security concern", "data privacy", "reliability concern"],
    }
    products = [name for name in ["Free", "Standard", "Professional", "Enterprise", "Ultimate"] if name.lower() in text]
    intents = [name for name, terms in intent_rules.items() if any(term in text for term in terms)]
    objections = [name for name, terms in objection_rules.items() if any(term in text for term in terms)]
    return {"intents": intents or ["general_discovery"], "objections": objections, "product_interest": products}
