from google.adk.agents.llm_agent import Agent

from .prompts import INSTRUCTION
from .tools import (
    ingest_lead,
    load_lead_memory,
    notify_human_agent,
    save_qualification,
    schedule_retry,
    score_lead,
    write_crm,
)

root_agent = Agent(
    model="gemini-3.5-flash",
    name="everagent",
    description=(
        "Autonomous real estate follow-up agent. Ingests a new lead, qualifies "
        "buying intent, scores hot/warm/cold, writes CRM notes, texts the human "
        "only when hot, and retries on its own."
    ),
    instruction=INSTRUCTION,
    tools=[
        ingest_lead,
        load_lead_memory,
        save_qualification,
        score_lead,
        write_crm,
        notify_human_agent,
        schedule_retry,
    ],
)
