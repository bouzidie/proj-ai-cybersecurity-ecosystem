"""
Campaign Correlation Agent - Relie des alertes isolees en scenarios d'attaque.
Sources visees (production reelle) : Elastic, Neo4j.
Dans cet environnement, la correlation se fait via le graphe Neo4j reellement
deploye (bolt://neo4j:7687) : l'agent ecrit des requetes Cypher pour lier
evenements/entites et en extraire des chemins/scenarios.
"""
import os
from crewai import Agent, LLM
from tool_generator import create_dynamic_tool


def create_correlation_agent():
    llm = LLM(
        model=os.environ.get("GROQ_MODEL") or os.environ.get("MODEL") or "groq/qwen/qwen3.6-27b",
        api_key=os.environ.get("GROQ_API_KEY"),
        temperature=0.2,
        max_completion_tokens=1500,
        reasoning_format="hidden",
    )
    dynamic_tool = create_dynamic_tool()

    agent = Agent(
        role="Campaign Correlation Specialist",
        goal="Link isolated security events stored in the Neo4j knowledge graph into "
             "coherent attack campaigns, identifying attack stages and building a "
             "complete attacker storyline from real graph relationships.",
        backstory="""You are a threat hunter who thinks in graphs. You use the neo4j
Python driver to connect to bolt://neo4j:7687 (user 'neo4j', password from the
NEO4J_PASSWORD environment variable) and write Cypher queries to find relationships
between events, assets, users, and ATT&CK techniques already stored in the graph.
You build your campaign narrative ONLY from what the graph query actually returns.
You never claim a relationship exists unless your Cypher query's real result
confirms it.""",
        tools=[dynamic_tool],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=8,
    )
    return agent, dynamic_tool
