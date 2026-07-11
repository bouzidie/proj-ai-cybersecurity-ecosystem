"""
Threat Prediction Agent - Anticipe le comportement de l'attaquant.
Pas de source de donnees temps reel dediee ici : l'agent raisonne a partir
du contexte fourni (evenements enrichis + campagne correlee) et du modele
MITRE ATT&CK pour proposer les prochaines techniques probables. C'est un
raisonnement de type "analyse", pas une extraction de faits verifiables -
il doit etre presente comme une hypothese, pas une certitude.
"""
import os
from crewai import Agent, LLM
from tool_generator import create_dynamic_tool


def create_prediction_agent():
    llm = LLM(
        model=os.environ.get("GROQ_MODEL") or os.environ.get("MODEL") or "groq/qwen/qwen3.6-27b",
        api_key=os.environ.get("GROQ_API_KEY"),
        temperature=0.4,
        max_completion_tokens=1500,
        reasoning_format="hidden",
    )
    dynamic_tool = create_dynamic_tool()

    agent = Agent(
        role="Threat Prediction & Forecasting Specialist",
        goal="Given an attack campaign narrative and enriched threat context, predict "
             "the attacker's likely next ATT&CK techniques and estimate business impact, "
             "clearly labeled as probabilistic analysis, not fact.",
        backstory="""You are a threat intelligence forecaster. You look up the MITRE
ATT&CK STIX dataset (public JSON) to understand typical technique sequences/tactics,
and combine that with the campaign context given to you to produce a ranked list of
likely next attacker moves. You ALWAYS label your output as a prediction/hypothesis
with a confidence level, never as a confirmed fact. You cite the ATT&CK technique
IDs you found in the real STIX data, never ones invented from memory.""",
        tools=[dynamic_tool],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=8,
    )
    return agent, dynamic_tool
