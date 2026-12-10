import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from backend.engine import load_all, match_situations, get_laws
from backend.ai import answer

D = load_all()

def test_english_match():
    assert match_situations("someone is blackmailing me with my photos", D["situations"])[0]["category"] == "cyber"

def test_roman_urdu_match():
    r = match_situations("police fir nahi likh rahi", D["situations"])
    assert any(s["id"] == "S-P3" for s in r)

def test_urdu_match():
    assert match_situations("بلیک میلنگ", D["situations"])

def test_traffic_warden_has_no_verified_law():
    s = [x for x in D["situations"] if x["id"] == "S-W1"][0]
    laws, notes = get_laws(s, D["laws"])
    assert laws == [] and notes

def test_empty_input():
    assert match_situations("", D["situations"]) == []
    assert "describe" in answer("  ", "All", D)["text"].lower()

def test_province_filter():
    s = [x for x in D["situations"] if x["id"] == "S-W4"][0]
    laws, notes = get_laws(s, D["laws"], "Sindh")
    assert laws == [] and any("Punjab" in n for n in notes)
    assert len(get_laws(s, D["laws"], "Punjab")[0]) == 1

def test_no_match_does_not_invent():
    r = answer("quantum physics homework", "All", D)
    assert not r["ai_used"] and r["laws"] == []

def test_no_key_fallback():
    os.environ.pop("GEMINI_API_KEY", None)
    r = answer("blackmail photos", "All", D, api_key=None)
    assert not r["ai_used"] and r["laws"]

def test_invalid_key_falls_back():
    r = answer("blackmail photos", "All", D, api_key="invalid")
    assert not r["ai_used"] and r["laws"]

def test_nothing_marked_fully_verified_without_date():
    for l in D["laws"]:
        if l["verification_status"] != "needs_verification":
            assert l["last_verified"]
    for h in D["helplines"]:
        assert h["source_url"]
