"""
Response Task.
"""
from crewai import Task


def create_response_task(intelligence_report: str) -> Task:
    return Task(
        description=f"""
Given this intelligence report:
{intelligence_report}

Produce a prioritized list of incident response RECOMMENDATIONS (not actions
you execute yourself — you have no access to production systems). For each
recommendation, state: the action, the priority (critical/high/medium/low),
and which specific finding justifies it. Cover containment, eradication, and
recovery phases where relevant.
""",
        expected_output="A prioritized list of incident response recommendations mapped to specific findings.",
    )
