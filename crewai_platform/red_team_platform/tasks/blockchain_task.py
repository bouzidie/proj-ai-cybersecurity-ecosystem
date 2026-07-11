"""
Blockchain Task - Task pour l'agent Blockchain.
"""
from crewai import Task
from typing import Optional


def create_blockchain_task(
    contract_code: Optional[str] = None,
    contract_file: str = "MedFlowInsurance.sol",
    contract_name: str = "MedFlowInsurance"
) -> Task:
    """Crée la task Blockchain."""

    if contract_code:
        instruction = f"Analyze this Solidity code:\n```solidity\n{contract_code}\n```\nWrite it to a temp file first (e.g. /tmp/{contract_name}.sol) before running slither on it."
        file_to_scan = f"/tmp/{contract_name}.sol"
    else:
        instruction = f"Analyze the smart contract file: {contract_file}"
        file_to_scan = contract_file

    return Task(
        description=f"""
{instruction}

Use the Dynamic Code Executor tool: write Python code that runs slither via
subprocess on "{file_to_scan}" with --json - output, parse the JSON, extract
vulnerabilities (check, impact, confidence, description).

You MUST actually execute this code via the tool and use the real Observation.
Never output raw code as your Final Answer.

Build the final report as prose: vulnerability summary, attack scenarios,
business impact, recommendations.
""",
        expected_output="""
Report with: vulnerability summary, attack scenarios, business impact, recommendations.
""",
    )
