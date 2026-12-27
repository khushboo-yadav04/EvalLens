"""Runs every question through the pipeline and stores the scores."""
import json

from . import config, db, rag, scoring


def load_questions(path=None) -> list[dict]:
    lines = (path or config.QUESTIONS_PATH).read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def execute_run(run_id: int, limit: int | None = None):
    """Run or resume a run. Questions that already have a score are skipped."""
    run = db.get_run(run_id)
    questions = load_questions()[: limit or run["total"]]
    done = {r["question_id"] for r in db.get_results(run_id) if not r["error"]}
    db.set_status(run_id, "running")
    failures_in_a_row = 0
    try:
        pipeline = rag.get_pipeline()
        for item in questions:
            if item["id"] in done:
                continue
            row = {"run_id": run_id, "question_id": item["id"],
                   "question": item["question"], "expected": item["expected"]}
            try:
                out = pipeline(item["question"], run["prompt"], run["model"],
                               run["chunk_size"], run["top_k"])
                row["answer"] = out["answer"]
                score = scoring.judge(item["question"], item["expected"],
                                      out["answer"], out["contexts"])
                row.update(score)
                row.update(
                    retrieval_hit=scoring.retrieval_hit(item["evidence"], out["contexts"]),
                    latency=out["latency"], input_tokens=out["input_tokens"],
                    output_tokens=out["output_tokens"],
                    cost=config.cost_usd(run["model"], out["input_tokens"],
                                         out["output_tokens"]),
                    error=None)
                failures_in_a_row = 0
            except Exception as error:  # keep going; record what failed
                row["error"] = f"{type(error).__name__}: {error}"[:500]
                failures_in_a_row += 1
            db.save_result(row)
            if failures_in_a_row >= 3:  # bad key or daily limit reached: stop early
                db.set_status(run_id, "stopped")
                return
        results = db.get_results(run_id)
        complete = len(results) == run["total"] and not any(r["error"] for r in results)
        db.set_status(run_id, "done" if complete else "incomplete")
    except Exception:
        db.set_status(run_id, "stopped")
        raise
