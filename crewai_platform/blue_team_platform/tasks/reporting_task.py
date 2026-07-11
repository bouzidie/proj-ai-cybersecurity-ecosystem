"""
Reporting Task.
"""
from crewai import Task


def create_reporting_task(all_agent_outputs: str) -> Task:
    return Task(
        description=f"""
Compile the following outputs from the Collection, Enrichment, Correlation,
and Prediction agents into a single, clear intelligence report:

{all_agent_outputs}

Structure: Executive Summary, Verified Findings (CVEs, ATT&CK techniques,
graph-confirmed relationships), Attack Campaign Narrative, Predictive Outlook
(clearly labeled as hypothesis), Recommendations.

Clearly separate VERIFIED information from PREDICTED information throughout.
Do not add any new fact that wasn't in the provided outputs.
""",
        expected_output="A structured, executive-readable threat intelligence report.",
    )
