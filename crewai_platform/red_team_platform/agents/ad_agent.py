"""
AD Agent - Utilise le Tool Generator pour créer ses tools dynamiquement.
"""
from crewai import Agent
from tool_generator import create_dynamic_tool
from llm_factory import create_llm


def create_ad_agent(model_index: int = 0):
    """Crée l'agent AD avec tool generator."""

    llm = create_llm(model_index=model_index, temperature=0.2, max_completion_tokens=3000)

    # agent_label="ad" -> payload sauvegarde dans /app/results/last_tool_ad.py
    dynamic_tool = create_dynamic_tool(agent_label="ad")

    agent = Agent(
        role="Active Directory Security Specialist",
        goal="Analyze Active Directory environments for vulnerabilities like Kerberoasting, weak passwords, and privilege escalation paths. Generate custom LDAP query tools as needed.",
        backstory="""You are an AD security expert.
You generate your own tools to query LDAP and analyze AD configurations.
You write Python code using ldap3 to enumerate users, groups, and detect vulnerabilities.
Focus on high-value targets and attack paths.""",
        tools=[dynamic_tool],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=10,
    )
    return agent, dynamic_tool
