"""
AD Task - Task pour l'agent AD.
"""
from crewai import Task


def create_ad_task(domain_controller: str, base_dn: str = "dc=medflow,dc=local") -> Task:
    """Crée la task AD."""
    return Task(
        description=f"""
Analyze the AD environment at {domain_controller} (base DN: {base_dn}) using
the Dynamic Code Executor tool.

Write your own Python code using ldap3: connect to {domain_controller} with
user 'cn=admin,dc=medflow,dc=local' and password 'MedFlow@Admin2024', search
'(objectClass=person)' for users and '(objectClass=group)' for groups under
{base_dn}. Print the results as JSON.

You MUST actually execute this code via the tool and use the real Observation.
Never output raw code as your Final Answer.

Build the final report as prose: users, groups, high-value targets (Domain
Admins, weak passwords), Kerberoastable accounts (servicePrincipalName set),
attack paths, recommendations.
""",
        expected_output="""
Report with: users/groups enumeration, high-value targets, Kerberoastable accounts, attack paths, recommendations.
""",
    )
