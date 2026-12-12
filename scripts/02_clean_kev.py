import json
import re
from pathlib import Path

IN_FILE = Path("data/raw/kev.json")
OUT_FILE = Path("data/processed/kev_clean.json")

CVE_PATTERN = re.compile(r"^CVE-\d{4}-\d{4,}$")


def clean_text(value):
    """Turn None into '' and collapse extra spaces and newlines."""
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


def clean_record(rec):
    cve_id = clean_text(rec.get("cveID")).upper()
    if not CVE_PATTERN.match(cve_id):
        return None  # skip records with an invalid CVE ID

    clean = {
        "cve_id": cve_id,
        "vendor": clean_text(rec.get("vendorProject")),
        "product": clean_text(rec.get("product")),
        "name": clean_text(rec.get("vulnerabilityName")),
        "date_added": clean_text(rec.get("dateAdded")),
        "due_date": clean_text(rec.get("dueDate")),
        "description": clean_text(rec.get("shortDescription")),
        "required_action": clean_text(rec.get("requiredAction")),
        "ransomware_use": clean_text(rec.get("knownRansomwareCampaignUse")),
        "notes": clean_text(rec.get("notes")),
        "cwes": rec.get("cwes") or [],
    }

    # One readable paragraph per record. Tomorrow you'll embed THIS text.
    clean["text"] = (
    f"{clean['cve_id']}: {clean['name']}. "
    f"Vendor: {clean['vendor']}. Product: {clean['product']}. "
    f"{clean['description']} "
    f"Added to CISA KEV on {clean['date_added']}. "
    f"Known ransomware use: {clean['ransomware_use']}."
)
    return clean


def main():
    raw = json.loads(IN_FILE.read_text(encoding="utf-8"))
    seen = set()
    cleaned = []
    skipped = 0

    for rec in raw["vulnerabilities"]:
        item = clean_record(rec)
        if item is None or item["cve_id"] in seen:  # drop invalid or duplicate
            skipped += 1
            continue
        seen.add(item["cve_id"])
        cleaned.append(item)

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(cleaned, indent=2), encoding="utf-8")

    print(f"Raw records: {len(raw['vulnerabilities'])}")
    print(f"Clean records: {len(cleaned)}")
    print(f"Skipped: {skipped}")
    print("Sample text:\n", cleaned[0]["text"])


if __name__ == "__main__":
    main()