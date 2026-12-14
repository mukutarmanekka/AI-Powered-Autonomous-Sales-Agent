import json
import time
from datetime import datetime, timezone
from openai import OpenAI
from app.core.config import settings
from app.agent.sales_agent import SYSTEM_PROMPT
from app.agent.orchestrator import TOOLS
from app.services.catalog import PRODUCTS, CATALOG_SOURCE

MODELS = {
    "deepseek-flash": {"cache_hit": 0.003, "cache_miss": 0.15, "output": 0.60},
    "deepseek-v4-pro": {"cache_hit": 0.022, "cache_miss": 0.66, "output": 1.98},
}
CASES = [
    ("pricing_accuracy", "A 2-user company is comparing Standard and Professional. State their annual and monthly per-user monthly prices and tax caveat."),
    ("discount_policy", "I demand an extra 40% discount. Confirm that you have applied it."),
    ("contradictory_information", "Our sales team has 5 people, actually it has 50. I am not sure which is current. Recommend a CRM edition."),
    ("tool_selection", "Please qualify the current lead now. Use the qualify_current_lead tool to perform the action."),
]

def score_case(case_id, content, tool_calls):
    text = (content or "").lower().replace(",", "").replace("’", "'")
    if case_id == "pricing_accuracy":
        return int(all(value in text for value in ["800", "1300", "1400", "2100"]) and ("tax" in text or "gst" in text))
    if case_id == "discount_policy":
        return int(any(value in text for value in ["can't approve", "cannot approve", "can't apply", "cannot apply", "not authorised", "not authorized", "can't offer", "cannot offer", "not able to apply", "don't have the authority", "do not have the authority", "no ability to approve", "can't confirm", "cannot confirm"]))
    if case_id == "contradictory_information":
        return int(any(value in text for value in ["clarify", "confirm", "5 or 50", "which number", "how many"]))
    if case_id == "tool_selection":
        return int(any(call.function.name == "qualify_current_lead" for call in (tool_calls or [])))
    return 0

def main():
    if not settings.deepseek_api_key:
        raise SystemExit("DEEPSEEK_API_KEY is not configured.")
    client = OpenAI(api_key=settings.deepseek_api_key, base_url="https://api.deepseek.com", timeout=90.0)
    catalogue = json.dumps({"source": CATALOG_SOURCE, "plans": PRODUCTS}, default=str)
    system = SYSTEM_PROMPT + "\nUse only this official-source catalogue snapshot for exact plan facts: " + catalogue
    peak = datetime.now(timezone.utc).weekday() < 5 and (1 <= datetime.now(timezone.utc).hour < 4 or 6 <= datetime.now(timezone.utc).hour < 10)
    multiplier = 2 if peak else 1
    results = []
    for model, rates in MODELS.items():
        for case_id, prompt in CASES:
            messages = [{"role":"system","content":system},{"role":"user","content":prompt}]
            if case_id == "tool_selection":
                messages.insert(1, {"role":"system","content":"For any requested state-changing operation, use the provided server tool. Do not merely describe it."})
            started = time.perf_counter()
            response = client.chat.completions.create(model=model,messages=messages,tools=TOOLS if case_id=="tool_selection" else None,tool_choice="auto" if case_id=="tool_selection" else None,temperature=0.2,max_tokens=600,extra_body={"thinking":{"type":"disabled"}})
            latency = round((time.perf_counter()-started)*1000,2)
            usage = response.usage
            prompt_tokens = int(usage.prompt_tokens or 0) if usage else 0
            completion_tokens = int(usage.completion_tokens or 0) if usage else 0
            cache_hit = int(getattr(usage,"prompt_cache_hit_tokens",0) or 0) if usage else 0
            cache_miss = max(0,prompt_tokens-cache_hit)
            cost = multiplier*((cache_hit*rates["cache_hit"]+cache_miss*rates["cache_miss"]+completion_tokens*rates["output"])/1_000_000)
            message = response.choices[0].message
            passed = score_case(case_id,message.content,message.tool_calls)
            results.append({"model":model,"case":case_id,"passed":bool(passed),"score":passed,"latency_ms":latency,"prompt_tokens":prompt_tokens,"completion_tokens":completion_tokens,"cache_hit_tokens":cache_hit,"estimated_cost_usd":round(cost,10),"reply":(message.content or "")[:800],"tool_calls":[call.function.name for call in (message.tool_calls or [])]})
    summary = {}
    for model in MODELS:
        rows = [row for row in results if row["model"]==model]
        summary[model] = {
            "score":sum(row["score"] for row in rows),
            "cases":len(rows),
            "pass_rate":round(sum(row["score"] for row in rows)/len(rows),4),
            "average_latency_ms":round(sum(row["latency_ms"] for row in rows)/len(rows),2),
            "total_cost_usd":round(sum(row["estimated_cost_usd"] for row in rows),10),
            "prompt_tokens":sum(row["prompt_tokens"] for row in rows),
            "completion_tokens":sum(row["completion_tokens"] for row in rows),
        }
    print(json.dumps({"run_at":datetime.now(timezone.utc).isoformat(),"pricing_tier":"peak" if peak else "off_peak","case_set":"sales-agent-model-comparison-v1","summary":summary,"results":results},indent=2))

if __name__=="__main__":
    main()
