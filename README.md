# EverAgent

Taskmaster agent for the All Things Agentic Hackathon.

When a new homebuyer hits the CRM, EverAgent qualifies them, scores the lead, writes notes back, and follows up again if nobody answers. A human only gets pinged when the lead is hot.

**Live demo:** https://everagent-245495198618.us-central1.run.app

## Test the live site

1. Open the URL above. Pick **everagent**.
2. Paste:

```
NEW_LEAD
first_name: Maria
last_name: Chen
phone: +17035559876
email: maria@example.com
city: Arlington
bedrooms: 2
bathrooms: 2
price: $485,000
```

3. Answer as Maria: okay to talk → actively looking to buy → about 3 months, relocating → no agent → needs a loan, not pre-approved → renting, lease ends in October.
4. Watch the tools: `ingest_lead` → questions → `save_qualification` → `score_lead` → `write_crm` → `notify_human_agent`.
5. Expected result: score **hot**, CRM note written, human SMS sent. Warm/cold leads do not text the human.

A window-shopping path should score **warm** and skip the SMS.

## Required stack (hackathon)

| Requirement | This project |
|---|---|
| Gemini 3.5+ | `gemini-3.5-flash` in `everagent/agent.py` (Vertex, global) |
| Google agent framework | Google ADK |
| Google Cloud service | Cloud Run + Firestore |

Architecture diagram: `docs/everagent-architecture.png`

## Run it locally

1. Python 3.10+
2. A Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey) (local only)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp everagent/.env.example everagent/.env
# paste GOOGLE_API_KEY into everagent/.env
# leave USE_FIRESTORE=false for local JSON storage

adk web --port 8000
```

Open http://localhost:8000 and follow the same Maria steps. Local leads are saved to `data/leads.json`. On Cloud Run they are saved to Firestore.

## Track

**The Taskmaster** — event in, workflow out, no babysitting.
