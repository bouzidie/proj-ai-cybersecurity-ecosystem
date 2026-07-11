"""
Enrichment Task.
"""
from crewai import Task


def create_enrichment_task(normalized_events: str) -> Task:
    return Task(
        description=f"""
Enrich these normalized events with real threat intelligence context:
{normalized_events}

For any CVE reference, look it up using the NVD API v2.0 ONLY
(https://services.nvd.nist.gov/rest/json/cves/2.0). For any suspicious
technique/behavior described, look up matching MITRE ATT&CK techniques in
the public STIX dataset (https://raw.githubusercontent.com/mitre-attack/attack-stix-data/master/enterprise-attack/enterprise-attack.json)
using the Dynamic Code Executor (requests + json).

CRITICAL - KEEP OUTPUT SMALL (token budget is very limited):
Do NOT print the full raw API response. Extract and print ONLY these compact
fields as a small JSON object, nothing else:
- For CVE: {{"cve_id": ..., "cvss_score": ..., "summary": "<first 150 chars only>"}}
- For ATT&CK: {{"technique_id": "<external_id like T1059>", "name": ...}}
  (skip the long description and citations entirely — id and name are enough)
Print at most 3 CVEs and 3 ATT&CK techniques total. Truncate any text field
to 150 characters. This is mandatory: a full raw dump will fail due to token
limits.

CRITICAL ANTI-HALLUCINATION RULE: only cite a CVE ID or ATT&CK technique ID
(e.g. T1059) if it appears literally in a real Observation from your own
executed code. Never cite one from memory. If nothing is found, say so plainly.

You MUST execute code via the tool before writing your Final Answer.
""",
        expected_output="Enriched events with verified CVE/CVSS and ATT&CK technique context (compact, IDs and short summaries only), clearly marked as verified or not found.",
    )