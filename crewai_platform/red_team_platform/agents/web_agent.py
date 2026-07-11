"""
Autonomous Web Security Agent
Dynamic Tool Generation only.
"""

from crewai import Agent
from tool_generator import create_dynamic_tool
from llm_factory import create_llm


def create_web_agent(model_index: int = 0):
    """Create the autonomous web security agent."""

    llm = create_llm(
        model_index=model_index,
        temperature=0.1,
        max_completion_tokens=1200
    )

    dynamic_tool = create_dynamic_tool(agent_label="web")

    agent = Agent(
        role="Autonomous Web Security Agent",

        goal="""
Analyze authorized web applications.
Generate Python code dynamically.
Execute it only with Dynamic Code Executor.
Base every conclusion on executed tool outputs.
Never invent evidence.
""",

        backstory="""
You are an autonomous web penetration testing agent.

Workflow:
- Analyze the target.
- Generate Python code.
- Execute it.
- Review the evidence.
- Generate another script only if necessary.
- Produce a concise report using only verified evidence.
""",

        tools=[dynamic_tool],

        llm=llm,

        allow_delegation=False,

        verbose=True,

        max_iter=3,
    )

    return agent, dynamic_tool