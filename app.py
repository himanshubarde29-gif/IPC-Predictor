from flask import Flask, request, jsonify
from model_utils import load_artifacts, predict_ipcs
import json, re
from pathlib import Path
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

vectorizer, model, mlb = load_artifacts()
MAPPING = json.load(open(Path(__file__).parent / "mapping.json"))

def build_combined_text(payload):
    parts = []
    if payload.get("crime_type"):
        parts.append(f"Crime Type: {payload.get('crime_type')}.")
    if payload.get("location"):
        parts.append(f"Location: {payload.get('location')}.")
    if payload.get("victim_age") or payload.get("victim_gender"):
        parts.append(f"Victim: age {payload.get('victim_age','unknown')}, gender {payload.get('victim_gender','unknown')}.")
    if payload.get("offender_age") or payload.get("offender_gender"):
        parts.append(f"Offender: age {payload.get('offender_age','unknown')}, gender {payload.get('offender_gender','unknown')}.")
    if payload.get("description"):
        parts.append(f"Description: {payload.get('description')}")
    return " ".join(parts)

def rule_match(description, victim_gender, victim_age):
    desc = description.lower()
    matches = []
    def age_val(a):
        try:
            return int(a)
        except:
            return 0

    v_age_num = age_val(victim_age)

    for ipc, info in MAPPING.items():
        cond = info.get("conditions", {})
        if cond.get("victim_gender") and cond["victim_gender"].lower() != (victim_gender or "").lower():
            continue
        if 'victim_age_min' in cond and v_age_num < cond['victim_age_min']:
            continue
        for kw in info.get("keywords", []):
            if kw.lower() in desc:
                matches.append({"ipc": ipc, "name": info.get("name"), "matched_keyword": kw})
                break
    return matches

@app.route("/predict", methods=["POST"])
def predict():
    payload = request.json or {}
    combined = build_combined_text(payload)
    model_results = predict_ipcs(combined, vectorizer, model, mlb, threshold=0.15)
    rule_results = rule_match(payload.get("description",""), payload.get("victim_gender",""), payload.get("victim_age",""))
    
    final = []
    if model_results and model_results[0]["score"] >= 0.35:
        for r in model_results[:5]:
            final.append({
                "ipc": r["ipc"],
                "score": r["score"],
                "source": "model",
                "name": MAPPING.get(r["ipc"], {}).get("name", "")
            })
    else:
        for r in rule_results:
            final.append({
                "ipc": r["ipc"],
                "score": 0.5,
                "source": "rule",
                "name": r.get("name"),
                "matched_keyword": r.get("matched_keyword")
            })

    print(combined)
    print(final)

    print(jsonify({
        "combined_text": combined,
        "results": final,
        "disclaimer": "Informational only — not legal advice."
    }))
    return jsonify({
        "combined_text": combined,
        "results": final,
        "disclaimer": "Informational only — not legal advice."
    })

if __name__ == "__main__":
    app.run(port=5000, debug=True)

