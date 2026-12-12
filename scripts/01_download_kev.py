import json
import urllib.request
from pathlib import Path

URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
OUT_FILE = Path("data/raw/kev.json")


def download():
    # timeout stops the script from hanging forever if the server is slow
    with urllib.request.urlopen(URL, timeout=30) as response:
        raw = response.read()

    data = json.loads(raw)  # turn the JSON text into Python dicts and lists

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data


if __name__ == "__main__":
    data = download()
    print("Top-level keys:", list(data.keys()))
    print("Number of records:", len(data["vulnerabilities"]))
    print("First record:")
    print(json.dumps(data["vulnerabilities"][0], indent=2))