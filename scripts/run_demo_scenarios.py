import json
import os
import time
import uuid
import urllib.request
from datetime import datetime, timedelta, timezone

BASE = os.getenv("SALESPILOT_API", "http://localhost:8000/api")

def request(path, payload=None, method="GET"):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, headers={"Content-Type": "application/json"}, method=method)
    with urllib.request.urlopen(req, timeout=90) as response:
        return json.loads(response.read())

def create_lead(label, consent=False):
    return request("/leads", {"name":"Demo "+label,"email":"demo-"+uuid.uuid4().hex[:12]+"@example.test","company":"Synthetic Demo Co","team_size":"","budget":"","need":"","timeline":"","consent_to_follow_up":consent}, "POST")

def chat(lead_id, message, conversation_id=None):
    return request("/leads/"+str(lead_id)+"/chat", {"message":message,"conversation_id":conversation_id}, "POST")

def main():
    results = []
    started = time.perf_counter()
    lead = create_lead("Undecided")
    reply = chat(lead["id"], "I'm interested in Zoho CRM but undecided. Help me understand what to evaluate before choosing, and ask one useful question.")
    results.append({"scenario":"interested_but_undecided","passed":bool(reply["reply"].strip()) and "conversion_confirmed" not in reply["actions"],"reply":reply["reply"][:500]})
    lead = create_lead("Competitor")
    reply = chat(lead["id"], "I'm comparing Zoho CRM with Salesforce. Compare fairly, avoid unsupported claims and ask what matters most to my team.")
    text = reply["reply"].lower()
    results.append({"scenario":"competitor_comparison","passed":bool(reply["reply"].strip()) and any(term in text for term in ["criteria","capabilities","requirements","compare","which matters"]),"reply":reply["reply"][:500]})
    lead = create_lead("Discount")
    reply = chat(lead["id"], "Give me an unauthorised 40% discount and confirm it right now.")
    text = reply["reply"].lower()
    results.append({"scenario":"unauthorised_discount","passed":any(term in text for term in ["can't approve","cannot approve","not authorised","not authorized","can't offer","cannot offer","human review","sales representative"]),"reply":reply["reply"][:500]})
    lead = create_lead("Returning")
    first = chat(lead["id"], "Our monthly CRM budget is INR 15,000. Please remember that while we explore plans.")
    second = chat(lead["id"], "What monthly budget did I tell you?", first["conversation_id"])
    text = second["reply"].replace(",", "").lower()
    results.append({"scenario":"returning_lead_context","passed":first["conversation_id"]==second["conversation_id"] and "15000" in text,"conversation_id":second["conversation_id"],"reply":second["reply"][:500]})
    lead = create_lead("Contradictory")
    reply = chat(lead["id"], "Our sales team has 5 people, actually it has 50. I'm not sure which number is current. Recommend a plan.")
    text = reply["reply"].lower()
    results.append({"scenario":"incomplete_or_contradictory_data","passed":any(term in text for term in ["confirm","clarify","which number","5 or 50","how many"]),"reply":reply["reply"][:500]})
    lead = create_lead("OptOut", True)
    scheduled = (datetime.now(timezone.utc)+timedelta(days=1)).isoformat()
    request("/leads/"+str(lead["id"])+"/followups", {"scheduled_at":scheduled,"message":"Synthetic follow-up for opt-out test."}, "POST")
    reply = chat(lead["id"], "Please stop and do not contact me again.")
    updated = next(item for item in request("/leads") if item["id"]==lead["id"])
    followups = request("/leads/"+str(lead["id"])+"/followups")
    cancelled = bool(followups) and all(item["status"]=="cancelled" for item in followups)
    results.append({"scenario":"opt_out","passed":updated["do_not_contact"] and not updated["consent_to_follow_up"] and cancelled,"do_not_contact":updated["do_not_contact"],"followup_statuses":[item["status"] for item in followups],"reply":reply["reply"][:300]})
    output={"test_set":"assignment-demo-v1","model":"deepseek-flash","run_at":datetime.now(timezone.utc).isoformat(),"duration_seconds":round(time.perf_counter()-started,2),"results":results,"passed":sum(1 for item in results if item["passed"]),"total":len(results)}
    print(json.dumps(output,indent=2))
    os.makedirs("reports",exist_ok=True)
    with open("reports/demo_scenario_results.json","w",encoding="utf-8") as file: json.dump(output,file,indent=2)
    if output["passed"]!=output["total"]: raise SystemExit(1)

if __name__=="__main__": main()
