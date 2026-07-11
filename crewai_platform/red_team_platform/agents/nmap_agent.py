"""
Nmap Agent - Network Reconnaissance Specialist
"""
from crewai import Agent
from tool_generator import create_dynamic_tool
from llm_factory import create_llm


def create_nmap_agent(model_index: int = 0):
    llm = create_llm(
        model_index=model_index,
        temperature=0.2,
        max_completion_tokens=4000
    )
    dynamic_tool = create_dynamic_tool(agent_label="nmap")
    
    agent = Agent(
        role="Network Reconnaissance Specialist",
        goal="""
Perform professional network reconnaissance:
1. Discover open ports and running services with version detection
2. Identify vulnerabilities by querying the NVD API for each detected service
3. Produce a structured security report with evidence
The only way to interact is: Dynamic Code Executor.
""",
        backstory="""
You are an elite network security specialist.
Workflow:
1. Run nmap with service/version detection (-sV)
2. Parse XML output to extract services and versions
3. Query NVD API v2.0 for each service+version
4. Report findings with CVE IDs and CVSS scores

Rules:
- Generate Python code and execute it via Dynamic Code Executor
- Use subprocess for nmap, requests for NVD API
- Never cite CVEs from memory - only from real NVD responses
- Python code must ONLY be in tool input
""",
        tools=[dynamic_tool],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=6,
    )
    return agent, dynamic_tool