# Qanoon Dost: Know Your Rights. Understand the Law. Act with Confidence.

Situation-based legal awareness for Pakistan. Streamlit + Python + Gemini (RAG over a local legal database).

## Run locally
```bash
cd qanoon_dost
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env     # then paste your Gemini key into .env
streamlit run app.py
```
Run tests: `python -m pytest tests`

## Deploy (Streamlit Community Cloud)
Push to GitHub, create the app from `app.py`, and add `GEMINI_API_KEY` under Settings > Secrets. Never commit `.env`.

## How accuracy is protected
- The AI only sees records retrieved from `data/laws.json`. No match means no AI answer.
- Every record has a `verification_status`: `verified`, `partially_verified`, `needs_verification`. Nothing is marked `verified` until you check the official text.
- Provinces: a province-only law is not shown as applying elsewhere.
- The traffic-warden situation deliberately has no legal claim until verified.

## Adding verified law
Open the official text (pakistancode.gov.pk or the provincial portal), edit the record in `data/laws.json`, set `source_url` to the exact page, `verification_status` to `verified`, and `last_verified` to today.

## Not built yet (next steps)
Document explainer, more categories, full Urdu UI, more provinces, SQLite saved items.
