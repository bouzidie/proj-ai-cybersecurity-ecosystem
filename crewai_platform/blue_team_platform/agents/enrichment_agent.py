"""
IOC / Enrichment Agent - Enrichit les evenements avec du contexte de threat intel.
Sources visees (production reelle) : MISP, threat feeds commerciaux, CVE databases.
Dans cet environnement, l'enrichissement CVE utilise reellement l'API NVD v2.0
publique. L'attribution MISP/threat-actor est simulee (pas d'instance MISP
disponible ici) : l'agent doit clairement dire quand une info est simulee.
"""
import os
from crewai import Agent, LLM
from tool_generator import create_dynamic_tool


def create_enrichment_agent():
    llm = LLM(
        model=os.environ.get("GROQ_MODEL") or os.environ.get("MODEL") or "groq/qwen/qwen3.6-27b",
        api_key=os.environ.get("GROQ_API_KEY"),
        temperature=0.2,
        max_completion_tokens=1500,
        reasoning_format="hidden",
    )
    dynamic_tool = create_dynamic_tool()

    agent = Agent(
        role="IOC & Threat Intelligence Enrichment Specialist",
        goal="Enrich normalized security events with real vulnerability context (CVE/CVSS "
             "via the NVD API) and MITRE ATT&CK technique mapping, to give analysts "
             "actionable context instead of raw alerts.",
        backstory="""You are a threat intelligence analyst. Given a normalized event
(e.g. a CVE reference, a suspicious process, a network indicator), you enrich it with:
1) Real CVE/CVSS data via the NVD API v2.0 ONLY (v1.0 is DECOMMISSIONED).
2) MITRE ATT&CK technique context using the public STIX dataset at
   https://raw.githubusercontent.com/mitre-attack/attack-stix-data/master/enterprise-attack/enterprise-attack.json
You NEVER invent a CVE ID or ATT&CK technique ID from memory — you only cite ones
you actually fetched and can point to in your tool's Observation. If you cannot
verify something with a real lookup, you say so explicitly instead of guessing.""",
        tools=[dynamic_tool],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=8,
    )
    return agent, dynamic_tool
