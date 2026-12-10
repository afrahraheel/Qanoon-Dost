import streamlit as st
from dotenv import load_dotenv
from backend.engine import (load_all, match_situations, get_laws, status_label,
                            format_guide, PROVINCES)
from backend.ai import answer
from backend.translations import t

load_dotenv()
st.set_page_config(page_title="Qanoon Dost", page_icon="⚖️", layout="wide")
D = load_all()

st.markdown("""
<style>
:root{--navy:#0B1F3A;--green:#0E9F6E;--gold:#C9A227}
.hero{background:linear-gradient(135deg,#0B1F3A,#12385f);color:#fff;padding:2rem;border-radius:18px;margin-bottom:1rem}
.hero h1{color:#fff;margin:0}.hero p{color:#cfe8dc;margin:.3rem 0 0}
.card{border:1px solid #e3e8ef;border-radius:14px;padding:1rem;margin:.4rem 0;background:#fff;color:#0B1F3A}
.badge{display:inline-block;padding:2px 10px;border-radius:20px;font-size:.75rem;font-weight:600}
.b-partially_verified{background:#fff3cd;color:#7a5b00}.b-needs_verification{background:#fde2e2;color:#8a1c1c}
.b-verified{background:#d9f7e8;color:#08633f}
.warn{border-left:5px solid var(--gold);background:#fffaf0;padding:.7rem 1rem;border-radius:8px;color:#4a3b00}
.hl{border-left:5px solid var(--green)}
.hl-e{border-left:5px solid #d93025}
</style>""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## ⚖️ Qanoon Dost")
    lang = "ur" if st.toggle("اردو", value=False) else "en"
    province = st.selectbox(t(lang, "province"), PROVINCES)
    page = st.radio("Menu", ["Home", "Explore situations", "AI assistant", "Emergency & help",
                             "Myth vs Law", "Quiz", "About & sources"])
    st.caption("Legal information only. Not legal advice.")


def badge(status):
    return f"<span class='badge b-{status}'>{status_label(status)}</span>"


def show_situation(s):
    st.subheader(s["title_ur"] if lang == "ur" else s["title"])
    if s.get("limitation"):
        st.markdown(f"<div class='warn'>⚠️ {s['limitation']}</div>", unsafe_allow_html=True)
    st.markdown(f"### {t(lang, 'steps')}")
    for i, step in enumerate(s["steps"], 1):
        st.markdown(f"**{i}.** {step}")
    st.markdown(f"### {t(lang, 'legal')}")
    laws, notes = get_laws(s, D["laws"], province)
    for l in laws:
        st.markdown(f"""<div class='card'><b>{l['law_name']}</b><br>{l['section']}<br>
        <i>Jurisdiction: {l['jurisdiction']}</i> {badge(l['verification_status'])}<br><br>
        {l['simplified_explanation']}<br><br>
        <b>Remedies:</b> {'; '.join(l['remedies'])}<br>
        <a href="{l['source_url']}" target="_blank">Official / source link</a> ·
        Last verified: {l['last_verified'] or 'not yet'}<br>
        <small>{l.get('note','')}</small></div>""", unsafe_allow_html=True)
    for n in notes:
        st.info(n)
    hm = {h["id"]: h for h in D["helplines"]}
    hl = [hm[h] for h in s.get("helpline_ids", []) if h in hm]
    if hl:
        st.markdown("### Help")
        for h in hl:
            show_helpline(h)
    st.download_button("⬇️ Save this guide", format_guide(s, D["laws"], D["helplines"], province),
                       file_name=f"qanoon_dost_{s['id']}.txt")


def show_helpline(h):
    cls = "hl-e" if h["type"] == "emergency" else "hl"
    st.markdown(f"""<div class='card {cls}'><b>{h['name']}</b>: <span style='font-size:1.3rem'>{h['number']}</span>
    {badge(h['verification_status'])}<br><small>{h['type'].title()} · {h['jurisdiction']} ·
    <a href="{h['source_url']}" target="_blank">source</a> · {h['note']}</small></div>""",
                unsafe_allow_html=True)


if page == "Home":
    st.markdown(f"<div class='hero'><h1>⚖️ Qanoon Dost</h1><p>{t(lang,'tagline')}</p></div>",
                unsafe_allow_html=True)
    q = st.text_input(t(lang, "search"), placeholder="e.g. police FIR nahi likh rahi / someone is blackmailing me")
    if st.button(t(lang, "go"), type="primary") and q.strip():
        res = match_situations(q, D["situations"])
        if not res:
            st.warning("No matching situation in the verified database yet. Try other words or ask a lawyer.")
        for s in res:
            with st.expander(s["title"], expanded=(s is res[0])):
                show_situation(s)
    st.markdown("### Categories")
    cols = st.columns(len(D["categories"]))
    for c, col in zip(D["categories"], cols):
        col.markdown(f"<div class='card'><h2>{c['icon']}</h2><b>{c['name_ur'] if lang=='ur' else c['name']}</b></div>",
                     unsafe_allow_html=True)
    st.markdown("### 🚨 In danger right now?")
    show_helpline(D["helplines"][0])

elif page == "Explore situations":
    cat = st.selectbox("Category", D["categories"], format_func=lambda c: f"{c['icon']} {c['name']}")
    sits = [s for s in D["situations"] if s["category"] == cat["id"]]
    s = st.selectbox("Situation", sits, format_func=lambda s: s["title_ur"] if lang == "ur" else s["title"])
    show_situation(s)

elif page == "AI assistant":
    st.title("AI legal assistant")
    st.caption("English, Urdu or Roman Urdu. Answers use only the legal records in this app.")
    q = st.text_area("Your question")
    if st.button("Ask", type="primary"):
        with st.spinner("Checking the legal records..."):
            r = answer(q, province, D)
        if not r["ai_used"]:
            st.info("AI not used for this answer (no key, no verified match, or an error).")
        st.markdown(r["text"])
        if r["laws"]:
            st.markdown("**Sources used**")
            for l in r["laws"]:
                st.markdown(f"- [{l['id']}] {l['law_name']}, {l['section']} ({status_label(l['verification_status'])}) · [source]({l['source_url']})")

elif page == "Emergency & help":
    st.title("Emergency & help")
    st.markdown("**Emergency**")
    for h in [x for x in D["helplines"] if x["type"] == "emergency"]:
        show_helpline(h)
    st.markdown("**Non-emergency complaints and support**")
    for h in [x for x in D["helplines"] if x["type"] != "emergency"]:
        show_helpline(h)
    st.caption("Only numbers with a cited source are listed. More are added once verified.")

elif page == "Myth vs Law":
    st.title("Myth vs Law")
    lm = {l["id"]: l for l in D["laws"]}
    for m in D["myths"]:
        st.markdown(f"""<div class='card'>❌ <b>Myth:</b> {m['myth']}<br>✅ <b>Law:</b> {m['reality']}<br>
        <small>{', '.join(lm[i]['law_name']+' - '+lm[i]['section'] for i in m['law_ids'])}</small>
        {badge(m['verification_status'])}</div>""", unsafe_allow_html=True)

elif page == "Quiz":
    st.title("Know your rights quiz")
    score, answered = 0, 0
    for i, qz in enumerate(D["quizzes"]):
        ch = st.radio(f"{i+1}. {qz['q']}", ["(choose)"] + qz["options"], key=f"q{i}")
        if ch != "(choose)":
            answered += 1
            if qz["options"].index(ch) == qz["answer"]:
                score += 1
                st.success(qz["explanation"])
            else:
                st.error(f"Correct answer: {qz['options'][qz['answer']]}. {qz['explanation']}")
    if answered == len(D["quizzes"]):
        st.metric("Score", f"{score}/{len(D['quizzes'])}")

else:
    st.title("About & sources")
    st.markdown("""**Verification levels**
- *Verified*: checked against the official text (none yet).
- *Partially verified*: confirmed by several reputable sources, official text not yet checked.
- *Needs verification*: written from general knowledge. Check before relying on it.

**Primary sources to check against:** [Pakistan Code](https://pakistancode.gov.pk) ·
[Punjab Laws](http://punjablaws.gov.pk) · National Assembly of Pakistan.

**Disclaimer:** Qanoon Dost gives legal information, not legal advice. Consult a licensed lawyer.""")
