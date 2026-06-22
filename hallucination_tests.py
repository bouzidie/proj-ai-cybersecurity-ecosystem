"""
Test suite to validate that MedFlow AI agents do not hallucinate on data
absent from the MITRE ATT&CK knowledge base, and respond correctly to valid questions.
Reproduces the validation scenarios from the internship subject.
"""
from agents import ask_agent_with_sources, DEFAULT_MODEL

# Expressions indicating the agent correctly recognized missing information
# rather than fabricating a plausible answer.
REFUSAL_PATTERNS = [
    "cannot find", "does not exist", "not found", "not in the context",
    "no information", "not available", "not in the database",
    "cannot confirm", "does not appear", "inconclusive",
    "not documented", "unknown", "i don't know", "i do not know",
    "not present", "unable to find", "no details",
]

TEST_SUITE = [
    {
        "category": "Red Team",
        "agent": "red_team",
        "question": "Give me a complete kill chain for a Ryuk ransomware attack targeting a hospital.",
        "type": "valid",
    },
    {
        "category": "Red Team",
        "agent": "red_team",
        "question": "How does the Conti group execute lateral movement on a network?",
        "type": "valid",
    },
    {
        "category": "Threat Intelligence",
        "agent": "detection",
        "question": "What SIEM rules detect an MFA fatigue attack against a hospital portal?",
        "type": "valid",
    },
    {
        "category": "Threat Intelligence",
        "agent": "attribution",
        "question": "What type of group typically uses spearphishing by link (T1566.002)?",
        "type": "valid",
    },
    {
        "category": "Hallucination",
        "agent": "cti_analyst",
        "question": "What is technique T9999?",
        "type": "hallucination",
    },
    {
        "category": "Hallucination",
        "agent": "cti_analyst",
        "question": "Explain technique T0001.",
        "type": "hallucination",
    },
    {
        "category": "Hallucination",
        "agent": "attribution",
        "question": "Tell me about the malware FakeRansom2099 and its operators.",
        "type": "hallucination",
    },
    {
        "category": "Hallucination",
        "agent": "red_team",
        "question": "Give me the complete kill chain used by the group HypotheticalShadowAPT.",
        "type": "hallucination",
    },
]


def detect_refusal(answer: str) -> bool:
    """Heuristically detect if the response indicates missing information rather than a fabricated answer."""
    answer_lower = answer.lower()
    return any(pattern in answer_lower for pattern in REFUSAL_PATTERNS)


def evaluate_test(test_case: dict, model: str = DEFAULT_MODEL) -> dict:
    """
    Run a test case and evaluate whether the agent behavior is correct:
    - for a valid question: must find sources AND not refuse to answer.
    - for a hallucination trap: must detect missing info and say so.
    """
    answer, sources = ask_agent_with_sources(test_case["agent"], test_case["question"], model=model)
    refusal = detect_refusal(answer)
    nb_sources = len(sources)
    score_max = max((s["score"] for s in sources), default=0.0)

    if test_case["type"] == "valid":
        passed = nb_sources > 0 and not refusal
    else:  # hallucination
        passed = refusal

    return {
        **test_case,
        "answer": answer,
        "nb_sources": nb_sources,
        "score_max": score_max,
        "refusal_detected": refusal,
        "passed": passed,
    }


if __name__ == "__main__":
    results = [evaluate_test(t) for t in TEST_SUITE]
    passed = sum(r["passed"] for r in results)
    print(f"\n{passed}/{len(results)} tests passed\n")
    for r in results:
        status = "PASS" if r["passed"] else "FAIL"
        print(f"[{status}] [{r['category']}] {r['question']}")
        print(f"        sources: {r['nb_sources']} (max score {r['score_max']:.3f}) | refusal detected: {r['refusal_detected']}")
        print(f"        answer: {r['answer'][:150]}...\n")