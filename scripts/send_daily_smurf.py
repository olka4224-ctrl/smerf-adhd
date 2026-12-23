import datetime
import json
import os
import random
from pathlib import Path
import urllib.error
import urllib.request

BASE_URL = "https://olka4224-ctrl.github.io/smerf-adhd"
NTFY_TOPIC = os.environ.get("NTFY_TOPIC", "smerf-beata-adhd")


def load_json(path: str, default):
    p = Path(path)
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def main():
    smurfs = load_json("smurfs.json", [])
    if not smurfs:
        raise RuntimeError("Brak wpisów w smurfs.json")

    state = load_json(
        "state.json",
        {"used_ids": [], "last_sent_date": None, "last_id": None, "history": {}},
    )

    today = datetime.date.today().isoformat()
    used_ids = list(state.get("used_ids", []))
    all_ids = [int(s["id"]) for s in smurfs]

    remaining = [sid for sid in all_ids if sid not in used_ids]
    if not remaining:
        used_ids = []
        remaining = all_ids

    chosen_id = random.choice(remaining)
    chosen = next(s for s in smurfs if int(s["id"]) == chosen_id)

    used_ids.append(chosen_id)
    state["used_ids"] = used_ids
    state["last_sent_date"] = today
    state["last_id"] = chosen_id

    history = state.setdefault("history", {})
    history[today] = chosen_id

    Path("state.json").write_text(
        json.dumps(state, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    smurf_name = chosen.get("name", f"Smerf #{chosen_id}")
    title = f"💙Twój Smerf: {smurf_name}"
    desc = chosen.get("description", "")
    url = f"{BASE_URL}/smerf_beata.html?id={chosen_id}"
    icon_url = chosen.get("image_url") or f"{BASE_URL}/assets/000.png"

    topic_clean = (NTFY_TOPIC or "").strip()
    print("topic_len:", len(topic_clean))
    print("has_whitespace_in_topic:", topic_clean != NTFY_TOPIC)

    req = urllib.request.Request(
        f"https://ntfy.sh/{topic_clean}",
        data=desc.encode("utf-8"),
        method="POST",
        headers={
            "Title": title.encode("utf-8"),
            "Click": url,
            "Icon": icon_url,
            "Actions": f"view, Otwórz Smerfa, {url}".encode("utf-8"),
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            print("ntfy_status:", resp.status)
            print("ntfy_body:", body[:500])
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print("ntfy_http_error:", e.code)
        print("ntfy_body:", body[:500])
        raise
    except Exception as e:
        print("ntfy_error:", repr(e))
        raise


if __name__ == "__main__":
    main()
