"""FastAPI backend. Start with: uvicorn app.main:app --reload"""
from fastapi import BackgroundTasks, FastAPI, HTTPException
from pydantic import BaseModel, Field

from . import config, db, runner

app = FastAPI(title="LLM Evaluation API")


class RunRequest(BaseModel):
    model: str = "gemini-3.8-flash"
    prompt: str = "strict"
    chunk_size: int = Field(120, ge=30, le=1000)
    top_k: int = Field(3, ge=1, le=10)
    limit: int = Field(10, ge=1, le=100)


@app.get("/options")
def options():
    return {"models": list(config.PRICES), "prompts": config.PROMPTS,
            "questions": len(runner.load_questions()), "mock": config.is_mock()}


@app.post("/runs")
def start_run(request: RunRequest, background: BackgroundTasks):
    if request.prompt not in config.PROMPTS:
        raise HTTPException(400, f"Unknown prompt: {request.prompt}")
    total = min(request.limit, len(runner.load_questions()))
    run_id = db.create_run(request.model, request.prompt, request.chunk_size,
                           request.top_k, total)
    background.add_task(runner.execute_run, run_id)
    return {"run_id": run_id}


@app.post("/runs/{run_id}/resume")
def resume_run(run_id: int, background: BackgroundTasks):
    run = db.get_run(run_id)
    if not run:
        raise HTTPException(404, "Run not found")
    if bool(run["mock"]) != config.is_mock() or run["judge_model"] != config.judge_model():
        raise HTTPException(409, "MOCK or JUDGE_MODEL changed. Start a new run instead.")
    db.set_status(run_id, "running")
    background.add_task(runner.execute_run, run_id)
    return {"run_id": run_id}


@app.get("/runs")
def runs():
    return db.list_runs()


@app.get("/runs/{run_id}/results")
def results(run_id: int):
    if not db.get_run(run_id):
        raise HTTPException(404, "Run not found")
    return db.get_results(run_id)
