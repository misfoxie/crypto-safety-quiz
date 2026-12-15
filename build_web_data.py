import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "output")
WEB_DATA_DIR = os.path.join(BASE_DIR, "web", "data")
os.makedirs(WEB_DATA_DIR, exist_ok=True)

with open(os.path.join(OUT_DIR, "summary_report.json"), encoding="utf-8") as f:
    summary = json.load(f)

with open(os.path.join(OUT_DIR, "loss_reasons_taxonomy.json"), encoding="utf-8") as f:
    taxonomy = json.load(f)

with open(os.path.join(OUT_DIR, "quiz_bank.json"), encoding="utf-8") as f:
    quiz_bank = json.load(f)

with open(os.path.join(OUT_DIR, "pro_quiz_bank.json"), encoding="utf-8") as f:
    pro_quiz_bank = json.load(f)

with open(os.path.join(OUT_DIR, "crypto_losses_dataset.json"), encoding="utf-8") as f:
    all_records = json.load(f)

# Build a fast, rich explorer sample: top 200 DefiLlama hacks by USD loss + 80 descriptive individual scams
defillama = [r for r in all_records if r["source"] == "defillama_hacks" and r.get("amount_lost_usd")]
defillama.sort(key=lambda x: x["amount_lost_usd"], reverse=True)
top_hacks = defillama[:200]

scams = [
    r for r in all_records
    if r["source"] == "cryptoscamdb" and r.get("description") and len(r["description"]) > 20
]
# Diversify scams across reason categories
seen_per_cat = {}
diverse_scams = []
for s in scams:
    c = s["reason_category"]
    if seen_per_cat.get(c, 0) < 20:
        seen_per_cat[c] = seen_per_cat.get(c, 0) + 1
        diverse_scams.append(s)
    if len(diverse_scams) >= 80:
        break

explorer = []
for r in top_hacks + diverse_scams:
    explorer.append({
        "id": r["id"],
        "source": r["source"],
        "name": r["incident_name"],
        "date": r["date"],
        "amount_usd": r["amount_lost_usd"],
        "chain": r["chain"],
        "target_type": r["target_type"],
        "reason_category": r["reason_category"],
        "reason_title": r["reason_title"],
        "why": r["why_money_was_lost"],
        "description": (r["description"] or "")[:400]
    })

bundle = {
    "summary": summary,
    "taxonomy": taxonomy,
    "quiz_bank": quiz_bank,
    "pro_quiz_bank": pro_quiz_bank,
    "explorer": explorer
}

js_path = os.path.join(WEB_DATA_DIR, "app_data.js")
with open(js_path, "w", encoding="utf-8") as f:
    f.write("window.CRYPTO_SAFETY_DATA = ")
    json.dump(bundle, f, ensure_ascii=False)
    f.write(";\n")

print(f"Wrote {js_path} ({os.path.getsize(js_path):,} bytes) with {len(explorer)} explorer incidents.")
