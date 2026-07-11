"""
Autonomous Nmap Reconnaissance Task
"""

from crewai import Task


def create_nmap_task(target: str, ports: str = "1-1024") -> Task:

    return Task(
        description=f"""
You are performing an authorized network security assessment.

TARGET:
{target}

PORTS:
{ports}


IMPORTANT TARGET RULE:

The target hostname provided above is the ONLY target.

Your generated Python code MUST use exactly:

{target}

NEVER replace it with:
- localhost
- 127.0.0.1
- another hostname
- another IP address


MISSION:

Use Dynamic Code Executor.

You must dynamically generate Python code to:

1. Run nmap against the provided target.
2. Detect open ports.
3. Detect services and versions.
4. If services are discovered, query the NVD API v2.0:
https://services.nvd.nist.gov/rest/json/cves/2.0


WORKFLOW:

Step 1:
Generate Python code for nmap scan.

Step 2:
Analyze the nmap output.

Step 3:
If a product/version is detected, generate another Python script
to search related CVEs.


RULES:

- Do not use predefined scanners.
- Do not invent scan results.
- Do not invent services.
- Do not invent versions.
- Do not invent CVEs.
- All findings must come from Dynamic Code Executor outputs.

Before Final Answer you MUST execute the Dynamic Code Executor.

A Final Answer without tool execution is invalid.


FINAL REPORT:

TARGET:
OPEN PORTS:
SERVICES:
VERSIONS:
CVES:
RISK LEVEL:
RECOMMENDATIONS:
""",

        expected_output=
        "Network security report based only on Dynamic Code Executor evidence."
    )