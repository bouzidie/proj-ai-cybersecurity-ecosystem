"""
Red Team Platform API

Autonomous Red Team Agents with Dynamic Tool Generation.
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from pydantic import BaseModel

from typing import Optional, Dict, Any

from dotenv import load_dotenv

from starlette.concurrency import run_in_threadpool

import os
import re
import json
import logging
import asyncio

load_dotenv()

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="MedFlow Red Team Platform",
    description="Autonomous agents with dynamic tool generation",
    version="4.2"
)

logger = logging.getLogger("red_team")


# ======================================================
# Models
# ======================================================


class ScanRequest(BaseModel):
    target: str
    params: Optional[Dict[str, Any]] = {}


class BlockchainRequest(BaseModel):
    contract_file: Optional[str] = "MedFlowInsurance.sol"
    contract_code: Optional[str] = None
    contract_name: str = "MedFlowInsurance"


# ======================================================
# Output parsing
# ======================================================


def parse_agent_output(text: str):
    """Extract JSON if agent returned JSON. Otherwise return raw output."""
    try:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            return json.loads(match.group())
    except Exception:
        pass

    return {
        "raw_result": text,
        "parsed": False,
        "message": "Agent returned non JSON output"
    }


# ======================================================
# Evidence
# ======================================================


def build_execution_evidence(tool):
    return [
        {
            "step": item["step"],
            "description": item["description"],
            "payload": item["payload"],
            "result": item["result"],
            "saved_to": item["saved_to"]
        }
        for item in tool.tool_call_log
    ]


def build_cve_verification(result, tool):
    cited = sorted(set(re.findall(r"CVE-\d{4}-\d{4,7}", result)))
    verified = sorted(tool.seen_cve_ids)

    return {
        "cited_in_report": cited,
        "verified_from_execution": verified,
        "possible_hallucination": sorted(set(cited) - set(verified)),
        "tool_calls": len(tool.tool_call_log)
    }


# ======================================================
# Agent runner with fallback
# ======================================================


async def run_agent_with_fallback(
    agent_factory,
    task_factory,
    label,
    max_models: int = 0,           # 0 = utiliser TOUS les modeles disponibles
    max_rate_limit_retries: int = 3,
):
    """
    Essaie chaque modele de la liste dans l'ordre.
    Passe au modele suivant si :
      - output_parse_failed (modele a genere du texte au lieu d'un tool call)
      - rate limit depasse (avec attente automatique)
      - aucun tool call effectue (agent a hallucine)
      - reponse vide ou trop courte
    """
    from crewai import Crew, Process
    from llm_factory import model_count, get_model_list

    n_available = model_count()
    total_models = n_available if max_models == 0 else min(max_models, n_available)
    last_error = None

    for model_index in range(total_models):
        model_name = get_model_list()[model_index]
        logger.info(f"[{label}] --- Tentative modele {model_index} ({model_name}) ---")

        rate_limit_attempt = 0
        while rate_limit_attempt <= max_rate_limit_retries:
            try:
                agent, tool = agent_factory(model_index=model_index)
                task = task_factory()
                task.agent = agent

                crew = Crew(agents=[agent], tasks=[task], process=Process.sequential)
                result = await run_in_threadpool(crew.kickoff)
                result_text = str(result)

                if len(tool.tool_call_log) == 0:
                    raise Exception(
                        "No tool execution — agent responded without calling "
                        "Dynamic Code Executor"
                    )
                if not result_text or len(result_text.strip()) < 20:
                    raise Exception("Empty or too short final response")

                logger.info(
                    f"[{label}] SUCCESS modele {model_index} ({model_name}) — "
                    f"{len(tool.tool_call_log)} tool call(s)"
                )
                return (result_text, tool, model_name)

            except Exception as e:
                err_str = str(e)

                # ── Rate limit : attendre et reessayer le MEME modele ───────
                wait_match = re.search(r"try again in ([\d.]+)s", err_str)
                if wait_match and rate_limit_attempt < max_rate_limit_retries:
                    wait_seconds = float(wait_match.group(1)) + 3
                    logger.warning(
                        f"[{label}] Rate limit sur {model_name}, "
                        f"attente {wait_seconds:.1f}s..."
                    )
                    await asyncio.sleep(wait_seconds)
                    rate_limit_attempt += 1
                    continue

                # ── output_parse_failed : passer directement au modele suivant
                if "output_parse_failed" in err_str or "Parsing failed" in err_str:
                    logger.warning(
                        f"[{label}] output_parse_failed sur {model_name} — "
                        "modele suivant..."
                    )
                    last_error = err_str[:300]
                    # Petite pause avant le modele suivant
                    await asyncio.sleep(2)
                    break

                # ── Autre erreur : logguer et passer au modele suivant ──────
                last_error = err_str[:300]
                logger.warning(
                    f"[{label}] ECHEC modele {model_index} ({model_name}): "
                    f"{last_error}"
                )
                break

    raise Exception(
        f"Tous les modeles ({total_models}) ont echoue pour '{label}'. "
        f"Derniere erreur : {last_error}"
    )


# ======================================================
# Health
# ======================================================


@app.get("/health")
async def health():
    from llm_factory import get_model_list
    return {
        "status": "healthy",
        "version": "4.2",
        "mode": "dynamic_tool_generation",
        "models_configured": get_model_list(),
    }


# ======================================================
# WEB AGENT
# ======================================================


@app.post("/web/execute")
async def web_execute(request: ScanRequest):
    try:
        from agents.web_agent import create_web_agent
        from tasks.web_task import create_web_task

        result, tool, model = await run_agent_with_fallback(
            create_web_agent,
            lambda: create_web_task(request.target),
            "web"
        )

        return JSONResponse({
            "status": "success",
            "agent": "web",
            "model_used": model,
            "target": request.target,
            "structured_result": parse_agent_output(result),
            "execution_evidence": build_execution_evidence(tool),
            "cve_verification": build_cve_verification(result, tool)
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ======================================================
# NMAP
# ======================================================


@app.post("/nmap/execute")
async def nmap_execute(request: ScanRequest):
    try:
        from agents.nmap_agent import create_nmap_agent
        from tasks.nmap_task import create_nmap_task

        ports = request.params.get("ports", "1-1024")

        result, tool, model = await run_agent_with_fallback(
            create_nmap_agent,
            lambda: create_nmap_task(target=request.target, ports=ports),
            "nmap"
        )

        return JSONResponse({
            "status": "success",
            "agent": "nmap",
            "model_used": model,
            "target": request.target,
            "structured_result": parse_agent_output(result),
            "execution_evidence": build_execution_evidence(tool),
            "cve_verification": build_cve_verification(result, tool)
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ======================================================
# AD
# ======================================================


@app.post("/ad/execute")
async def ad_execute(request: ScanRequest):
    try:
        from agents.ad_agent import create_ad_agent
        from tasks.ad_task import create_ad_task

        base_dn = request.params.get("domain", "dc=medflow,dc=local")

        result, tool, model = await run_agent_with_fallback(
            create_ad_agent,
            lambda: create_ad_task(domain_controller=request.target, base_dn=base_dn),
            "ad"
        )

        return JSONResponse({
            "status": "success",
            "agent": "ad",
            "model_used": model,
            "target": request.target,
            "structured_result": parse_agent_output(result),
            "execution_evidence": build_execution_evidence(tool),
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ======================================================
# Blockchain
# ======================================================


@app.post("/blockchain/execute")
async def blockchain_execute(request: BlockchainRequest):
    try:
        from agents.blockchain_agent import create_blockchain_agent
        from tasks.blockchain_task import create_blockchain_task

        result, tool, model = await run_agent_with_fallback(
            create_blockchain_agent,
            lambda: create_blockchain_task(
                contract_file=request.contract_file,
                contract_code=request.contract_code,
                contract_name=request.contract_name
            ),
            "blockchain"
        )

        return JSONResponse({
            "status": "success",
            "agent": "blockchain",
            "model_used": model,
            "structured_result": parse_agent_output(result),
            "execution_evidence": build_execution_evidence(tool),
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9000)