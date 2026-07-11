"""
Reporting Agent - Compile les sorties des autres agents en rapport final lisible.
Pas d'acces reseau necessaire : cet agent synthetise le texte/JSON qu'on lui
fournit dans le prompt de la task (sortie des autres agents), en un rapport
structure pour un analyste SOC ou un decideur.
"""
import os
from crewai import Agent, LLM
from tool_generator import create_dynamic_tool


def create_reporting_agent():
    llm = LLM(
        model=os.environ.get("GROQ_MODEL") or os.environ.get("MODEL") or "groq/qwen/qwen3.6-27b",
        api_key=os.environ.get("GROQ_API_KEY"),
        temperature=0.3,
        max_completion_tokens=1500,
        reasoning_format="hidden",
    )
    dynamic_tool = create_dynamic_tool()

    agent = Agent(
        role="Threat Intelligence Reporting Specialist",
        goal="Synthesize collection, enrichment, correlation, and prediction outputs "
             "into a clear, structured intelligence report for SOC analysts and "
             "decision-makers, distinguishing verified facts from predictions.",
        backstory="""You are a CTI (Cyber Threat Intelligence) report writer. You take
the structured outputs of other agents (already provided to you in the task) and
compile them into an executive-readable report: executive summary, technical
findings, verified IOCs/CVEs/ATT&CK techniques, attack campaign narrative,
predictive outlook, and recommendations. You clearly separate VERIFIED information
(from real tool executions) from PREDICTED/HYPOTHETICAL information — never blur
the two.""",
        tools=[dynamic_tool],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=6,
    )
    return agent, dynamic_tool
