"""
MedFlow AI — REST API Server
Exposes all agents and semantic search as HTTP endpoints.
Query with curl from the terminal — no graphical interface needed.

Start the server:
    uvicorn api:app --host 0.0.0.0 --port 8000 --reload

Available endpoints:
    POST /agent          — Ask any agent a question (with LLM)
    POST /search         — Pure semantic search (no LLM)
    GET  /models         — List available LLM models
    GET  /databases      — Show indexed chunk counts per database
    POST /tests          — Run the full hallucination test suite
    GET  /health         — Server health check
    GET  /agents         — List all agents and their collections
"""

import json
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from typing import Optional

from agents import (
    ask_agent_with_sources,
    AGENT_PROMPTS,
    AGENT_COLLECTIONS,
    AVAILABLE_MODELS,
    DEFAULT_MODEL,
)
from semantic_search import search, ALL_COLLECTIONS, get_chroma_client
from hallucination_tests import TEST_SUITE, evaluate_test

app = FastAPI(
    title="MedFlow AI API",
    description="MITRE ATT&CK RAG Platform — Red Team & Threat Intelligence Agents",
    version="1.0.0",
)


# ---------- Pretty JSON response ----------
def pretty(data: dict, status_code: int = 200) -> Response:
    """Return indented JSON — much more readable in the terminal."""
    return Response(
        content=json.dumps(data, indent=2, ensure_ascii=False),
        status_code=status_code,
        media_type="application/json",
    )


# ---------- Request models ----------
class AgentRequest(BaseModel):
    agent: str
    question: str
    model: Optional[str] = DEFAULT_MODEL


class SearchRequest(BaseModel):
    query: str
    collections: Optional[list] = None
    top_k: Optional[int] = 5


class TestRequest(BaseModel):
    model: Optional[str] = DEFAULT_MODEL


# ==============================================================================
# ENDPOINTS
# ==============================================================================

@app.get("/health")
def health():
    return pretty({
        "status": "ok",
        "message": "MedFlow AI API is running",
        "available_agents": list(AGENT_PROMPTS.keys()),
        "available_models": list(AVAILABLE_MODELS.keys()),
        "databases": ALL_COLLECTIONS,
    })


@app.get("/models")
def list_models():
    return pretty({
        "default_model": DEFAULT_MODEL,
        "available_models": {
            key: {
                "label": val["label"],
                "description": val["description"],
            }
            for key, val in AVAILABLE_MODELS.items()
        }
    })


@app.get("/agents")
def list_agents():
    return pretty({
        "agents": {
            agent: {
                "collections": AGENT_COLLECTIONS[agent],
                "role": AGENT_PROMPTS[agent].split("\n")[0],
            }
            for agent in AGENT_PROMPTS
        }
    })


@app.get("/databases")
def databases_status():
    client = get_chroma_client()
    counts = {}
    total = 0
    for name in ALL_COLLECTIONS:
        count = client.get_collection(name).count()
        counts[name] = count
        total += count

    return pretty({
        "databases": {
            name: {
                "chunks": counts[name],
                "percentage": f"{(counts[name] / total * 100):.1f}%"
            }
            for name in ALL_COLLECTIONS
        },
        "total_chunks": total,
    })


@app.post("/agent")
def ask_agent_endpoint(req: AgentRequest):
    """
    Ask any agent a question using the full RAG pipeline.

    curl example:
        curl.exe -X POST http://localhost:8000/agent \
             -H "Content-Type: application/json" \
             -d @requests/agent_cti.json
    """
    if req.agent not in AGENT_PROMPTS:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown agent '{req.agent}'. Choose from: {list(AGENT_PROMPTS.keys())}"
        )
    if req.model not in AVAILABLE_MODELS:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown model '{req.model}'. Choose from: {list(AVAILABLE_MODELS.keys())}"
        )

    answer, sources = ask_agent_with_sources(req.agent, req.question, model=req.model)
    max_score = round(max((s["score"] for s in sources), default=0.0), 4)

    return pretty({
        # ── Request info ──────────────────────────────────────────
        "request": {
            "agent": req.agent,
            "model": AVAILABLE_MODELS[req.model]["label"],
            "model_id": req.model,
            "question": req.question,
        },
        # ── Answer ────────────────────────────────────────────────
        "answer": answer,
        # ── Retrieval stats ───────────────────────────────────────
        "retrieval": {
            "nb_sources": len(sources),
            "max_score": max_score,
            "quality": "high" if max_score >= 0.75 else "medium" if max_score >= 0.45 else "low",
        },
        # ── Sources used ──────────────────────────────────────────
        "sources": [
            {
                "rank": i + 1,
                "collection": s["collection"],
                "attack_id": s["metadata"].get("attack_id", "N/A"),
                "name": s["metadata"].get("name", ""),
                "score": round(s["score"], 4),
                "excerpt": s["text"][:300] + ("..." if len(s["text"]) > 300 else ""),
            }
            for i, s in enumerate(sources)
        ],
    })


@app.post("/search")
def semantic_search_endpoint(req: SearchRequest):
    """
    Pure semantic search on ChromaDB — no LLM involved.

    curl example:
        curl.exe -X POST http://localhost:8000/search \
             -H "Content-Type: application/json" \
             -d @requests/search.json
    """
    results = search(req.query, collections=req.collections, n_results=req.top_k)

    if not results:
        return pretty({
            "query": req.query,
            "status": "no_results",
            "message": "No results above relevance threshold (0.45). Query may be outside MITRE ATT&CK scope.",
            "results": [],
        })

    return pretty({
        # ── Query info ────────────────────────────────────────────
        "query": req.query,
        "status": "ok",
        "nb_results": len(results),
        # ── Results ───────────────────────────────────────────────
        "results": [
            {
                "rank": i + 1,
                "collection": r["collection"],
                "attack_id": r["metadata"].get("attack_id", "N/A"),
                "name": r["metadata"].get("name", ""),
                "score": round(r["score"], 4),
                "relevance": (
                    "high   (>= 0.75)" if r["score"] >= 0.75
                    else "medium (>= 0.45)" if r["score"] >= 0.45
                    else "low    (< 0.45)"
                ),
                "text": r["text"][:400] + ("..." if len(r["text"]) > 400 else ""),
            }
            for i, r in enumerate(results)
        ],
    })


@app.post("/tests")
def run_hallucination_tests(req: TestRequest):
    """
    Run the full 8-case hallucination test suite.

    curl example:
        curl.exe -X POST http://localhost:8000/tests \
             -H "Content-Type: application/json" \
             -d @requests/tests.json
    """
    results = [evaluate_test(t, model=req.model) for t in TEST_SUITE]
    passed = sum(r["passed"] for r in results)
    total = len(results)

    # Group results by category
    by_category = {}
    for r in results:
        cat = r["category"]
        if cat not in by_category:
            by_category[cat] = {"passed": 0, "total": 0, "tests": []}
        by_category[cat]["total"] += 1
        if r["passed"]:
            by_category[cat]["passed"] += 1
        by_category[cat]["tests"].append({
            "status": "PASS" if r["passed"] else "FAIL",
            "agent": r["agent"],
            "type": r["type"],
            "question": r["question"],
            "refusal_detected": r["refusal_detected"],
            "nb_sources": r["nb_sources"],
            "max_score": round(r["score_max"], 4),
            "answer_preview": r["answer"][:300] + ("..." if len(r["answer"]) > 300 else ""),
        })

    return pretty({
        # ── Global summary ────────────────────────────────────────
        "summary": {
            "model": AVAILABLE_MODELS[req.model]["label"],
            "model_id": req.model,
            "tests_passed": f"{passed}/{total}",
            "reliability_rate": f"{(passed / total):.0%}",
            "verdict": "SYSTEM VALIDATED" if passed == total
                       else "PARTIAL — review failed tests" if passed >= total * 0.75
                       else "CRITICAL — hallucination risk detected",
        },
        # ── Results by category ───────────────────────────────────
        "by_category": {
            cat: {
                "passed": f"{data['passed']}/{data['total']}",
                "tests": data["tests"],
            }
            for cat, data in by_category.items()
        },
    })