import json
import os
import random
from datetime import datetime
from zoneinfo import ZoneInfo
import urllib.request

TZ = ZoneInfo("Europe/Warsaw")
TODAY = datetime.now(TZ).strftime("%Y-%m-%d")

TOPIC = os.environ["NTFY_TOPIC"]
BASE_URL = os.environ.get("NTFY_SERVER", "https://ntfy.sh").rstrip("/")
APP_URL = os.environ.get("APP_URL", "").strip()
NOTIFY_IMAGE_URL = os.environ.get("NOTIFY_IMAGE_URL", "").strip()

with open("smurfs.json", "r", encoding="utf-8") as f:
    smurfs = json.load(f)

with open("state.json", "r", encoding="utf-8") as f:
    state = json.load(f)

if state.get("last_sent_date") == TODAY:
    raise SystemExit(0)

all_ids = [s["id"] for s in smurfs]
used = set(state.get("used_ids", []))
remaining = [i for i in all_ids if i not in used]

if not remaining:
    used = set()
    remaining = list(all_ids)

chosen_id = random.choice(remaining)
chosen = next(s for s in smurfs if s["id"] == chosen_id)

headers = {
    "Title": chosen["name"],
    "Tags": "sparkles",
}
if APP_URL:
    sep = "&" if "?" in APP_URL else "?"
    headers["Click"] = f"{APP_URL}{sep}id={chosen_id}"

attach_url = NOTIFY_IMAGE_URL or chosen.get("image_url", "")
if attach_url:
    headers["Attach"] = attach_url

req = urllib.request.Request(
    f"{BASE_URL}/{TOPIC}",
    data=chosen["description"].encode("utf-8"),
    headers=headers,
    method="POST",
)
with urllib.request.urlopen(req, timeout=20) as resp:
    if resp.status not in (200, 204):
        raise RuntimeError(f"ntfy error: {resp.status}")

used.add(chosen_id)
state["used_ids"] = sorted(used)
state["last_sent_date"] = TODAY
state["last_id"] = chosen_id

with open("state.json", "w", encoding="utf-8") as f:
    json.dump(state, f, ensure_ascii=False, indent=2)
    f.write("\n")
