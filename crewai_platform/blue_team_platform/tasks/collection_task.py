"""
Collection Task.
"""
from crewai import Task


def create_collection_task(raw_events: str) -> Task:
    return Task(
        description=f"""
Normalize the following raw security telemetry into structured intelligence events.

RAW EVENTS (as provided, may be JSON, log lines, or free text):
{raw_events}

Use the Dynamic Code Executor to parse/reshape this data with Python (json, re).
Produce a list of normalized events, each with fields: timestamp, source,
event_type, host, user, process, network, severity — use null/"unknown" for
any field not present in the raw data. Do not invent values.

You MUST execute code via the tool to do the actual parsing before writing
your Final Answer. Never output raw code as your Final Answer.
""",
        expected_output="A JSON-like list of normalized, structured intelligence events.",
    )
