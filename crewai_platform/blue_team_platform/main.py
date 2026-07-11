"""
Blue Team / Threat Intelligence Platform - API Server
6 agents CrewAI qui generent leur propre code Python a la volee
(meme architecture que red_team_platform).
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import os
import re
from dotenv import load_dotenv
from starlette.concurrency import run_in_threadpool

load_dotenv()

try:
    import crewai.llms.cache as _crewai_cache
    _crewai_cache.mark_cache_breakpoint = lambda msg: msg
except (ImportError, AttributeError):
    pass

app = FastAPI(
    title="MedFlow Blue Team Platform - Threat Intelligence",
    description="Collection, Enrichment, Correlation, Prediction, Reporting, Response agents",
    version="1.0.0"
)


class CollectionRequest(BaseModel):
    raw_events: str


class EnrichmentRequest(BaseModel):
    normalized_events: str


class CorrelationRequest(BaseModel):
    enriched_events: str


class PredictionRequest(BaseModel):
    campaign_context: str


class ReportingRequest(BaseModel):
    all_agent_outputs: str


class ResponseRequest(BaseModel):
    intelligence_report: str


def build_cve_verification(result_text: str, dynamic_tool) -> dict:
    """Info bonus non-bloquante : CVE citees vs CVE reellement vues (parsing JSON reel)."""
    cited = sorted(set(re.findall(r"CVE-\d{4}-\d{4,7}", result_text)))
    verified_ids = sorted({r["id"] for r in dynamic_tool.seen_cve_records})
    return {
        "cited_in_report": cited,
        "verified_from_nvd": verified_ids,
        "unverified_possible_hallucination": sorted(set(cited) - set(verified_ids)),
        "tool_calls_made": len(dynamic_tool.tool_call_log),
    }


async def run_with_one_retry(agent_factory, task_factory):
    """1 essai + 1 retry silencieux si 0 appel tool. Toujours renvoie le meilleur resultat."""
    from crewai import Crew, Process

    best_text, best_tool = None, None
    for _ in range(2):
        agent, dynamic_tool = agent_factory()
        task = task_factory()
        task.agent = agent

        crew = Crew(agents=[agent], tasks=[task], process=Process.sequential)
        result = await run_in_threadpool(crew.kickoff)
        result_text = str(result)

        if len(dynamic_tool.tool_call_log) > 0:
            return result_text, dynamic_tool
        if best_text is None:
            best_text, best_tool = result_text, dynamic_tool

    return best_text, best_tool


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "mode": "threat_intelligence_platform",
        "agents": ["collection", "enrichment", "correlation", "prediction", "reporting", "response"]
    }


@app.post("/collection/execute")
async def execute_collection(request: CollectionRequest):
    try:
        from agents.collection_agent import create_collection_agent
        from tasks.collection_task import create_collection_task

        result_text, dynamic_tool = await run_with_one_retry(
            create_collection_agent,
            lambda: create_collection_task(request.raw_events)
        )
        return {"status": "success", "agent": "collection", "result": result_text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/enrichment/execute")
async def execute_enrichment(request: EnrichmentRequest):
    try:
        from agents.enrichment_agent import create_enrichment_agent
        from tasks.enrichment_task import create_enrichment_task

        result_text, dynamic_tool = await run_with_one_retry(
            create_enrichment_agent,
            lambda: create_enrichment_task(request.normalized_events)
        )
        return {
            "status": "success",
            "agent": "enrichment",
            "result": result_text,
            "cve_verification": build_cve_verification(result_text, dynamic_tool)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/correlation/execute")
async def execute_correlation(request: CorrelationRequest):
    try:
        from agents.correlation_agent import create_correlation_agent
        from tasks.correlation_task import create_correlation_task

        result_text, dynamic_tool = await run_with_one_retry(
            create_correlation_agent,
            lambda: create_correlation_task(request.enriched_events)
        )
        return {"status": "success", "agent": "correlation", "result": result_text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/prediction/execute")
async def execute_prediction(request: PredictionRequest):
    try:
        from agents.prediction_agent import create_prediction_agent
        from tasks.prediction_task import create_prediction_task

        result_text, dynamic_tool = await run_with_one_retry(
            create_prediction_agent,
            lambda: create_prediction_task(request.campaign_context)
        )
        return {"status": "success", "agent": "prediction", "result": result_text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/reporting/execute")
async def execute_reporting(request: ReportingRequest):
    try:
        from agents.reporting_agent import create_reporting_agent
        from tasks.reporting_task import create_reporting_task

        result_text, dynamic_tool = await run_with_one_retry(
            create_reporting_agent,
            lambda: create_reporting_task(request.all_agent_outputs)
        )
        return {"status": "success", "agent": "reporting", "result": result_text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/response/execute")
async def execute_response(request: ResponseRequest):
    try:
        from agents.response_agent import create_response_agent
        from tasks.response_task import create_response_task

        result_text, dynamic_tool = await run_with_one_retry(
            create_response_agent,
            lambda: create_response_task(request.intelligence_report)
        )
        return {"status": "success", "agent": "response", "result": result_text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9100)
