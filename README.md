# EverAgent

Taskmaster agent for the All Things Agentic Hackathon.

When a new homebuyer hits the CRM, EverAgent qualifies them, scores the lead, writes notes back, and follows up again if nobody answers. A human only gets pinged when the lead is hot.

This is the project. The Devpost form waits until this runs.

## What you need

1. Python 3.10+
2. A free Gemini API key: [Google AI Studio](https://aistudio.google.com/app/apikey)

You do **not** need to finish Devpost, Cloud Run, or a video tonight.

## Run it locally (tonight)

```bash
cd everagent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp everagent/.env.example everagent/.env
# paste your GOOGLE_API_KEY into everagent/.env
```

From this `everagent/` folder (the parent of the inner `everagent` package):

```bash
adk web --port 8000
```

Open http://localhost:8000, pick **everagent**, paste the contents of `demo/hot-lead-maria.txt`, then answer as Maria.

Watch the agent call tools: `ingest_lead` → questions → `save_qualification` → `score_lead` → `write_crm` → `notify_human_agent`.

Lead records are saved to `data/leads.json`. That is a stand-in for Firestore until Cloud Run is deployed.

## Required stack (hackathon)

| Requirement | This project |
|---|---|
| Gemini 3.5+ | `gemini-3.5-flash` in `everagent/agent.py` |
| Google agent framework | Google ADK |
| Google Cloud service | Firestore + Cloud Run (next, not tonight) |

## After it talks

1. Request [$150 Google Cloud credits](https://forms.gle/riGhgDSHkHeMx8Ca6)
2. Create a GCP project, enable Firestore, set `USE_FIRESTORE=true`
3. Deploy to Cloud Run
4. Then fill Devpost (repo, README testing steps, architecture diagram, 4-minute video)

## Track

**The Taskmaster** — event in, workflow out, no babysitting.
