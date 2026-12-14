import csv
import io

MAX_IMPORT_ROWS = 500

def parse_leads_csv(content: str):
    reader = csv.DictReader(io.StringIO(content))
    if not reader.fieldnames:
        raise ValueError("CSV must include a header row.")
    headers = {name.strip().lower() for name in reader.fieldnames if name}
    if not {"name", "email"}.issubset(headers):
        raise ValueError("CSV must contain name and email columns.")
    leads = []
    errors = []
    for row_number, raw in enumerate(reader, start=2):
        if len(leads) + len(errors) >= MAX_IMPORT_ROWS:
            errors.append(f"Import stopped at {MAX_IMPORT_ROWS} rows.")
            break
        row = {(key or "").strip().lower(): (value or "").strip() for key, value in raw.items()}
        name = row.get("name", "")
        email = row.get("email", "")
        if not name or not email or "@" not in email:
            errors.append(f"Row {row_number}: valid name and email are required.")
            continue
        consent = row.get("consent_to_follow_up", "").lower() in {"true", "yes", "1"}
        leads.append({
            "name": name[:160],
            "email": email[:255],
            "company": row.get("company", "")[:160],
            "team_size": row.get("team_size", "")[:40],
            "budget": row.get("budget", "")[:80],
            "need": row.get("need", ""),
            "timeline": row.get("timeline", "")[:80],
            "consent_to_follow_up": consent,
        })
    return leads, errors
