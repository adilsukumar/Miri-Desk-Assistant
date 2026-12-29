"""Refresh the offline capital index manually. Never send user text."""

import json
from datetime import UTC, datetime
from pathlib import Path
from urllib.request import urlopen

if __name__ == "__main__":
    with urlopen("https://api.worldbank.org/v2/country?format=json&per_page=400", timeout=18) as response:
        meta, rows = json.load(response)
    assert meta["pages"] == 1 and len(rows) == meta["total"]
    data = {
        row["id"]: [row["name"], row["capitalCity"].strip()]
        for row in rows
        if row["region"]["value"] != "Aggregates" and row["capitalCity"].strip()
    }
    assert len(data) >= 175 and data["IND"][1] == "New Delhi" and data["AUS"][1] == "Canberra"
    print(len(data), data["CAN"], data["JPN"])
    Path(__file__).with_name("capitals.json").write_text(
        json.dumps(
            {"retrieved": datetime.now(UTC).date().isoformat(), "entries": data},
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf8",
    )
