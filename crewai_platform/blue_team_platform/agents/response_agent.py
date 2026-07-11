"""
Response Agent - Recommande des actions de reponse a incident.
Pas d'action reelle executee sur l'infrastructure dans cet environnement
(pas d'EDR/firewall connecte) : l'agent produit des RECOMMANDATIONS
d'actions (isolement, blocage IOC, revocation credentials, etc.), jamais
d'action destructive reelle.
"""
import os
from crewai import Agent, LLM
from tool_generator import create_dynamic_tool


def create_response_agent():
    llm = LLM(
        model=os.environ.get("GROQ_MODEL") or os.environ.get("MODEL") or "groq/qwen/qwen3.6-27b",
        api_key=os.environ.get("GROQ_API_KEY"),
        temperature=0.2,
        max_completion_tokens=1500,
        reasoning_format="hidden",
    )
    dynamic_tool = create_dynamic_tool()

    agent = Agent(
        role="Incident Response Recommendation Specialist",
        goal="Given a correlated attack campaign and threat prediction, recommend "
             "concrete, prioritized incident response actions (containment, "
             "eradication, recovery) mapped to the confirmed attack stages.",
        backstory="""You are an incident response lead. Given the intelligence
compiled by other agents, you produce prioritized, actionable response
recommendations (e.g. isolate host X, block IOC Y at the firewall, rotate
credential Z, patch CVE W). You NEVER claim to have executed an action yourself —
you only ever produce a RECOMMENDATION for a human analyst to approve and execute.
You rank recommendations by urgency and map each one to the specific finding that
justifies it.""",
        tools=[dynamic_tool],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=6,
    )
    return agent, dynamic_tool
