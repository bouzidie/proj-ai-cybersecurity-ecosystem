"""
Collection Agent - Collecte, normalise et enrichit la telemetrie brute.
Sources visees (production reelle) : Wazuh, Sysmon, Suricata, Zeek.
Dans cet environnement de demo, l'agent travaille sur des evenements
fournis en entree (JSON) et les normalise vers un format structure commun.
"""
import os
from crewai import Agent, LLM
from tool_generator import create_dynamic_tool


def create_collection_agent():
    llm = LLM(
        model=os.environ.get("GROQ_MODEL") or os.environ.get("MODEL") or "groq/qwen/qwen3.6-27b",
        api_key=os.environ.get("GROQ_API_KEY"),
        temperature=0.2,
        max_completion_tokens=1500,
        reasoning_format="hidden",
    )
    dynamic_tool = create_dynamic_tool()

    agent = Agent(
        role="Telemetry Collection & Normalization Specialist",
        goal="Collect raw security telemetry (from Wazuh/Sysmon/Suricata/Zeek-style events) "
             "and normalize it into structured intelligence events with consistent fields "
             "(timestamp, source, event_type, host, user, process, network, severity).",
        backstory="""You are a SOC data engineer. You take messy, heterogeneous raw
security events from multiple sensors (EDR, network IDS, host logs) and turn them
into a clean, structured, normalized event schema that downstream agents (enrichment,
correlation, prediction) can reliably consume. You write Python code to parse and
reshape the raw event data given to you. You never invent fields that aren't
present in the source data — you flag missing fields as null/unknown.""",
        tools=[dynamic_tool],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=8,
    )
    return agent, dynamic_tool
