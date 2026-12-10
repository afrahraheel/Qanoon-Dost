"""Gemini-powered, retrieval-grounded assistant with a safe fallback."""
import os
from backend.engine import match_situations, get_laws, status_label

NO_MATCH = ("I could not match this to any situation in the verified database yet, "
            "so I cannot give a legal answer. Please try different words, or consult a lawyer.")

SYSTEM = """You are Qanoon Dost, a legal-awareness assistant for Pakistan.
RULES:
- Use ONLY the LEGAL CONTEXT given. Never add laws, sections, penalties, or phone numbers from memory.
- If the context does not answer the question, say the position needs verification.
- Cite law IDs in square brackets like [CONST-10].
- Mention each provision's verification status. If it says needs_verification, say so plainly.
- Separate: (1) what the law says, (2) practical safety advice (label it as not a legal right).
- Reply in the user's language (English, Urdu or Roman Urdu). Use simple words and short steps.
- End by saying this is legal information, not legal advice."""


def build_context(laws):
    parts = []
    for l in laws:
        parts.append(
            f"[{l['id']}] {l['law_name']} | {l['section']} | Jurisdiction: {l['jurisdiction']} | "
            f"Status: {l['verification_status']}\nSummary: {l['simplified_explanation']}\n"
            f"Rights: {'; '.join(l['rights'])}\nRemedies: {'; '.join(l['remedies'])}\nSource: {l['source_url']}")
    return "\n\n".join(parts)


def retrieve(question, data, province):
    sits = match_situations(question, data["situations"])
    laws, notes, seen = [], [], set()
    for s in sits:
        apps, n = get_laws(s, data["laws"], province)
        notes += n
        for l in apps:
            if l["id"] not in seen:
                seen.add(l["id"])
                laws.append(l)
    return sits, laws, notes


def fallback_text(sits, laws, notes):
    out = ["AI is unavailable, so here is the matched information from the database:\n"]
    for s in sits:
        out.append(f"**{s['title']}**")
        if s.get("limitation"):
            out.append(f"Limitation: {s['limitation']}")
        out += [f"{i}. {st}" for i, st in enumerate(s["steps"], 1)]
    out += [f"- {l['law_name']}, {l['section']} ({status_label(l['verification_status'])})" for l in laws]
    out += [f"- {n}" for n in notes]
    return "\n".join(out)


def answer(question, province, data, api_key=None):
    if not question or not question.strip():
        return {"text": "Please describe your situation first.", "laws": [], "sits": [], "ai_used": False}
    sits, laws, notes = retrieve(question, data, province)
    if not sits:
        return {"text": NO_MATCH, "laws": [], "sits": [], "ai_used": False}
    if not laws:  # matched, but nothing verified to ground an AI answer on
        return {"text": fallback_text(sits, laws, notes), "laws": [], "sits": sits, "ai_used": False}
    api_key = api_key or os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {"text": fallback_text(sits, laws, notes), "laws": laws, "sits": sits, "ai_used": False}
    try:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=api_key)
        prompt = (f"Province: {province}\n\nLEGAL CONTEXT:\n{build_context(laws)}\n\n"
                  f"USER QUESTION:\n{question}")
        resp = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"), contents=prompt,
            config=types.GenerateContentConfig(system_instruction=SYSTEM, temperature=0.2))
        return {"text": resp.text, "laws": laws, "sits": sits, "ai_used": True}
    except Exception as e:  # invalid key, quota, network
        msg = f"AI error ({type(e).__name__}). Showing database information instead.\n\n"
        return {"text": msg + fallback_text(sits, laws, notes), "laws": laws, "sits": sits, "ai_used": False}
