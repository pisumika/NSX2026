import os
import time
from datetime import datetime, timezone
import requests

TENANT = "KWQlJJ"
BASE = f"https://eventista-platform-api.1vote.vn/v2/tenants/{TENANT}/events"
EVENT_IDS = [
    "EVENT_hpAyd", "EVENT_600TH", "EVENT_UcEe5", "EVENT_VCm5L",
    "EVENT_3BGWZ", "EVENT_GiidH", "EVENT_t51M8", "EVENT_JDati",
    "EVENT_thzul", "EVENT_2n2dD", "EVENT_RHUxf", "EVENT_yr6aA",
    "EVENT_IVr00", "EVENT_zIe3d",
]

TOKEN = os.environ["VOTE_BEARER_TOKEN"].strip()
SB_URL = os.environ["SUPABASE_URL"].rstrip("/")
SB_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"].strip()

headers_api = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/json",
    "Origin": "https://giaithuongngoisaoxanh.1vote.vn",
    "Referer": "https://giaithuongngoisaoxanh.1vote.vn/",
    "x-accept-language": "vi",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
}

captured_at = datetime.now(timezone.utc).isoformat()
rows = []

for eid in EVENT_IDS:
    url = f"{BASE}/{eid}/vote-trends"
    r = requests.get(url, headers=headers_api, timeout=20)
    if r.status_code == 401:
        raise RuntimeError("VOTE_BEARER_TOKEN da het han hoac khong hop le (HTTP 401).")
    r.raise_for_status()
    items = r.json().get("data", {}).get("items", [])
    for it in items:
        rows.append({
            "captured_at": captured_at,
            "event_id": eid,
            "candidate_id": it["candidateId"],
            "name": it["name"],
            "represented_by": it.get("representedBy"),
            "rank": it.get("rank"),
            "total_votes": it.get("totalVotes", 0),
            "top1_gap": it.get("top1Gap"),
            "votes_last_24h": it.get("votesLast24h"),
        })
    time.sleep(0.35)

if rows:
    res = requests.post(
        f"{SB_URL}/rest/v1/vote_snapshots",
        headers={
            "apikey": SB_KEY,
            "Authorization": f"Bearer {SB_KEY}",
            "Content-Type": "application/json",
            "Prefer": "return=minimal",
        },
        json=rows,
        timeout=30,
    )
    res.raise_for_status()

print(f"[{captured_at}] Inserted {len(rows)} rows across {len(EVENT_IDS)} events.")
