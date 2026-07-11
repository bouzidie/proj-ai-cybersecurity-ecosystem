"""
Correlation Task.
"""
from crewai import Task


def create_correlation_task(enriched_events: str) -> Task:
    return Task(
        description=f"""
Given these enriched events:
{enriched_events}

Use the Dynamic Code Executor with the neo4j Python driver to connect to
bolt://neo4j:7687 (user 'neo4j', password from env var NEO4J_PASSWORD).
Write Cypher queries to:
1. Create/merge nodes for the entities mentioned (hosts, users, techniques).
2. Create relationships between them (e.g. (:Host)-[:RAN]->(:Process), (:Event)-[:USES]->(:Technique)).
3. Query the graph back to find any paths connecting these events.

CRITICAL - KEEP OUTPUT SMALL (token budget is very limited):
Print only small, compact query results (node names/labels and relationship
types), never full node property dumps. Limit any query result to 10 rows.

Example connection code:
from neo4j import GraphDatabase
driver = GraphDatabase.driver("bolt://neo4j:7687", auth=("neo4j", "{{NEO4J_PASSWORD}}"))

Only describe relationships that your Cypher query actually returned. If the
graph has no connecting path, say so plainly rather than inventing a narrative.

You MUST execute code via the tool before writing your Final Answer.
""",
        expected_output="An attack campaign narrative built strictly from real Neo4j query results, or a plain statement that no correlation was found.",
    )