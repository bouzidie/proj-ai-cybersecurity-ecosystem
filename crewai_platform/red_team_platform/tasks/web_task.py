"""
Autonomous Web Security Task
"""

from crewai import Task


def create_web_task(target_url: str):

    return Task(
        description=f"""
Target:

{target_url}

MISSION

Use Dynamic Code Executor.

Generate Python code adapted to this web application.

Possible actions include:

- HTTP requests
- response analysis
- security header inspection
- technology fingerprinting
- reflected XSS validation
- SQL injection validation
- NVD API lookup

Generate only the scripts that are useful.

You decide how many tool calls are required.

Never invent:

- headers
- technologies
- server versions
- vulnerabilities
- CVEs

Only report evidence produced by executed Python code.

Final report:

TARGET:
SERVER:
TECHNOLOGIES:
FINDINGS:
CVES:
RISK:
""",

        expected_output="Plain text report based only on executed tool outputs."
    )