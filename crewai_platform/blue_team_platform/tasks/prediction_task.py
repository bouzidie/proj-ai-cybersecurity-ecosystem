"""
Prediction Task.
"""
from crewai import Task


def create_prediction_task(campaign_context: str) -> Task:
    return Task(
        description=f"""
Given this attack campaign context:
{campaign_context}

Look up the MITRE ATT&CK STIX dataset (public JSON) using the Dynamic Code
Executor to find techniques related to the tactics already observed.

CRITICAL - KEEP OUTPUT SMALL (token budget is very limited):
Do NOT print full technique descriptions or citations. Print ONLY a compact
list of {{"technique_id": "T....", "name": ...}} objects, at most 5 techniques,
no other fields. A full raw dump will fail due to token limits.

Produce a ranked list of likely next ATT&CK techniques with a confidence
level (low/medium/high) for each, and an estimated business impact if the
attack progresses. LABEL THIS CLEARLY AS A PREDICTION/HYPOTHESIS, not a
confirmed fact. Only cite ATT&CK technique IDs you actually found in a real
Observation from your tool.
""",
        expected_output="A ranked, confidence-labeled prediction of next attacker moves with estimated business impact.",
    )