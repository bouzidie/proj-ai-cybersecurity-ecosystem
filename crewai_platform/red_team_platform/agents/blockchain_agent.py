"""
Blockchain Agent - Utilise le Tool Generator pour créer ses tools dynamiquement.
"""
from crewai import Agent
from tool_generator import create_dynamic_tool
from llm_factory import create_llm


def create_blockchain_agent(model_index: int = 0):
    """Crée l'agent Blockchain avec tool generator."""

    llm = create_llm(model_index=model_index, temperature=0.2, max_completion_tokens=3000)

    # agent_label="blockchain" -> payload sauvegarde dans /app/results/last_tool_blockchain.py
    dynamic_tool = create_dynamic_tool(agent_label="blockchain")

    agent = Agent(
        role="Blockchain Security Specialist",
        goal="Audit smart contracts for vulnerabilities like reentrancy, access control issues, and logic flaws. Generate custom analysis tools as needed.",
        backstory="""You are a blockchain security expert.
You generate your own tools to analyze Solidity smart contracts.
You write Python code to execute Slither and analyze the results.
Focus on critical vulnerabilities and attack scenarios.""",
        tools=[dynamic_tool],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=10,
    )
    return agent, dynamic_tool
