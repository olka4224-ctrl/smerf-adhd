import json
from pathlib import Path

BASE_URL = "https://olka4224-ctrl.github.io/smerf-adhd/assets"

SEED = {
    1: (
        "Smerf Hiperfokus",
        "Zaczęłaś od jednej zakładki, a teraz masz otwarte 47 kart i zero kawy.",
        "Skoro już wiesz o całym internecie, to weź łyk kawy i zamknij chociaż jedną kartę — reszta poczeka.",
    ),
    2: (
        "Smerf Zagubiona Karta",
        "W poradni wszystko gotowe, tylko karta dostępu znowu leży pod stosem pism.",
        "W końcu ją znajdziesz, prawda? No właśnie — więc cycki do góry i do przodu!",
    ),
}

smurfs = []
for i in range(1, 91):
    if i in SEED:
        name, desc, remember = SEED[i]
    else:
        name = f"Smerf #{i:03d}"
        desc = "Do uzupełnienia."
        remember = "Jeden mały krok wystarczy — cycki do góry i do przodu!"

    smurfs.append(
        {
            "id": i,
            "name": name,
            "description": desc,
            "remember": remember,
            "image_url": f"{BASE_URL}/{i:03d}.png",
        }
    )

Path("smurfs.json").write_text(
    json.dumps(smurfs, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8",
)
print("Wygenerowano smurfs.json (90 wpisów).")
