"""Legal data loading, situation matching and retrieval (no AI needed)."""
import json
import re
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
PROVINCES = ["All", "Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan",
             "Islamabad Capital Territory", "Gilgit-Baltistan", "Azad Jammu and Kashmir"]


def _load(name):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def load_all():
    return {
        "laws": _load("laws.json"), "situations": _load("situations.json"),
        "categories": _load("categories.json"), "helplines": _load("helplines.json"),
        "myths": _load("myths.json"), "quizzes": _load("quizzes.json"),
    }


def tokenize(text):
    return re.findall(r"[\w\u0600-\u06FF]+", (text or "").lower())


def match_situations(query, situations, top_k=3):
    """Keyword scoring. Works for English, Roman Urdu and Urdu keywords."""
    if not query or not query.strip():
        return []
    q = query.lower()
    toks = set(tokenize(q))
    scored = []
    for s in situations:
        score = 0
        for kw in s["keywords"]:
            kw = kw.lower()
            if " " in kw:
                score += 2 if kw in q else 0
            elif kw in toks:
                score += 1
        if score:
            scored.append((score, s))
    scored.sort(key=lambda x: -x[0])
    return [s for _, s in scored[:top_k]]


def get_laws(situation, laws, province="All"):
    """Return (applicable_laws, notes). Federal law applies everywhere."""
    by_id = {l["id"]: l for l in laws}
    applicable, notes = [], []
    for lid in situation.get("law_ids", []):
        law = by_id.get(lid)
        if not law:
            continue
        if province == "All" or law["jurisdiction"] in ("Federal", province):
            applicable.append(law)
        else:
            notes.append(f"{law['law_name']} applies in {law['jurisdiction']} only. "
                         f"No verified record for {province} has been added yet.")
    if not applicable and not notes and not situation.get("law_ids"):
        notes.append("No verified legal provision has been added for this situation yet.")
    return applicable, notes


def status_label(status):
    return {"verified": "Verified", "partially_verified": "Partially verified",
            "needs_verification": "Needs verification"}.get(status, "Unverified")


def format_guide(situation, laws, helplines, province):
    """Plain-text rights guide used for Save/Share download."""
    apps, notes = get_laws(situation, laws, province)
    lines = [f"QANOON DOST - {situation['title']}", f"Jurisdiction selected: {province}", ""]
    if situation.get("limitation"):
        lines += ["LIMITATION: " + situation["limitation"], ""]
    lines.append("WHAT TO DO NOW")
    lines += [f"{i}. {s}" for i, s in enumerate(situation["steps"], 1)]
    lines += ["", "LEGAL BASIS"]
    for l in apps:
        lines.append(f"- {l['law_name']}, {l['section']} [{status_label(l['verification_status'])}] {l['source_url']}")
    lines += [f"- NOTE: {n}" for n in notes]
    hm = {h["id"]: h for h in helplines}
    hs = [hm[h] for h in situation.get("helpline_ids", []) if h in hm]
    if hs:
        lines += ["", "HELP"]
        lines += [f"- {h['name']}: {h['number']} ({h['type']}) [{status_label(h['verification_status'])}]" for h in hs]
    lines += ["", "Legal information only. Not a substitute for advice from a licensed lawyer."]
    return "\n".join(lines)
