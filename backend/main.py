import logging
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agents import query_agent, reasoning_agent, retrieval_agent, verdict_agent
from vector_store.build_index import build_index_if_missing


load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("patentcopilot")

app = FastAPI(title="PatentCopilot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    invention: str


class AgentStep(BaseModel):
    step: int
    name: str
    status: str
    message: str


class HealthResponse(BaseModel):
    status: str
    service: str


def _default_agent_steps() -> List[Dict[str, Any]]:
    return [
        {
            "step": 1,
            "name": "Query Agent",
            "status": "completed",
            "message": "Extracted key technical concepts and domain.",
        },
        {
            "step": 2,
            "name": "Retrieval Agent",
            "status": "completed",
            "message": "Searched local patent vector index and found top matches.",
        },
        {
            "step": 3,
            "name": "Reasoning Agent",
            "status": "completed",
            "message": "Compared invention against similar patents.",
        },
        {
            "step": 4,
            "name": "Verdict Agent",
            "status": "completed",
            "message": "Generated risk score and confidence.",
        },
    ]


@app.on_event("startup")
def startup_event() -> None:
    vector_dir = Path(__file__).resolve().parent / "vector_store"
    logger.info("PatentCopilot startup: ensuring FAISS index exists in %s", vector_dir)
    build_index_if_missing()


@app.get("/health", response_model=HealthResponse)
def health_check() -> Dict[str, str]:
    return {"status": "ok", "service": "PatentCopilot API"}


@app.post("/analyze")
async def analyze(request: AnalyzeRequest) -> Dict[str, Any]:
    invention = (request.invention or "").strip()
    if not invention:
        raise HTTPException(status_code=400, detail="Invention description is required.")

    logger.info("Analyze request received: %s", invention[:100])
    steps = _default_agent_steps()

    try:
        query = query_agent(invention)
        patents = retrieval_agent(query, top_k=5)
        reasoning = reasoning_agent(invention, patents, query=query)
        verdict = verdict_agent(reasoning, patents)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Analyze flow failed: %s", exc)
        raise HTTPException(status_code=500, detail="Could not analyze invention. Please try again.")

    return {
        "query": query,
        "agent_steps": steps,
        "similar_patents": patents,
        "analysis": verdict,
    }
