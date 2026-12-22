import datetime
import json
import os
import random
from pathlib import Path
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

    # 2 linijki przed zapisem state.json:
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



    req = urllib.request.Request(
        f"https://ntfy.sh/{NTFY_TOPIC}",
        data=desc.encode("utf-8"),
        method="POST",
        headers={
            "Title": title.encode("utf-8"),
            "Click": url,
            "Icon": icon_url,
            "Actions": f"view, Otwórz Smerfa, {url}".encode("utf-8"),

        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        resp.read()


if __name__ == "__main__":
    main()
