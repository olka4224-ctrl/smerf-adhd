import datetime
import json
import os
import random
from pathlib import Path
import urllib.error
import urllib.request

BASE_URL = "https://olka4224-ctrl.github.io/smerf-adhd"
BARK_KEYS = os.environ.get("BARK_KEYS", "")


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

    keys = [k.strip() for k in BARK_KEYS.split(",") if k.strip()]
    if not keys:
        raise RuntimeError("Brak kluczy w BARK_KEYS")

    title = "💙Jakim Smerfem dziś jesteś?"
    smurf_name = chosen.get("name") or f"Smerf #{chosen_id}"
    desc = f"{smurf_name} • Kliknij aby zobaczyć dzisiejszego Smerfa!"
    url = f"{BASE_URL}/smerf_beata.html?id={chosen_id}&from=push"
    icon_url = f"{BASE_URL}/assets/ikon.png"
    smurf_image_url = chosen.get("image_url") or f"{BASE_URL}/assets/{chosen_id:03d}.png"

    for key in keys:
        payload = json.dumps(
            {
                "device_key": key,
                "title": title,
                "body": desc,
                "url": url,
                "icon": icon_url,
                "image": smurf_image_url,
                "sound": "typewriters",
                "level": "timeSensitive",
            },
            ensure_ascii=False,
        ).encode("utf-8")

        req = urllib.request.Request(
            "https://api.day.app/push",
            data=payload,
            method="POST",
            headers={"Content-Type": "application/json; charset=utf-8"},
        )

        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                resp_body = resp.read().decode("utf-8", errors="replace")
                print(f"bark_key={key[:4]}... status={resp.status} body={resp_body[:500]}")
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            print(f"bark_http_error key={key[:4]}... code={e.code} body={err_body[:500]}")
            raise
        except Exception as e:
            print(f"bark_error key={key[:4]}... err={repr(e)}")
            raise


if __name__ == "__main__":
    main()
