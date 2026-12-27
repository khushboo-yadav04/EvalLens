"""SQLite storage: one row per run, one row per question in a run."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT, model TEXT, prompt TEXT, chunk_size INTEGER, top_k INTEGER,
    mock INTEGER, total INTEGER, status TEXT, judge_model TEXT
);
CREATE TABLE IF NOT EXISTS results (
    run_id INTEGER, question_id INTEGER, question TEXT, expected TEXT, answer TEXT,
    correctness REAL, claims INTEGER, unsupported_claims INTEGER, retrieval_hit INTEGER,
    latency REAL, input_tokens INTEGER, output_tokens INTEGER, cost REAL,
    reason TEXT, error TEXT,
    PRIMARY KEY (run_id, question_id)
);
"""


@contextmanager
def connect():
    connection = sqlite3.connect(config.DB_PATH, timeout=30)
    connection.row_factory = sqlite3.Row
    try:
        connection.executescript(SCHEMA)
        with connection:
            yield connection
    finally:
        connection.close()


def create_run(model, prompt, chunk_size, top_k, total) -> int:
    with connect() as db:
        cursor = db.execute(
            "INSERT INTO runs (created_at, model, prompt, chunk_size, top_k, mock, total,"
            " status, judge_model) VALUES (?,?,?,?,?,?,?,?,?)",
            (datetime.now(timezone.utc).isoformat(timespec="seconds"), model, prompt,
             chunk_size, top_k, int(config.is_mock()), total, "running",
             config.judge_model()))
        return cursor.lastrowid


def save_result(row: dict):
    columns = ", ".join(row)
    marks = ", ".join("?" for _ in row)
    with connect() as db:
        db.execute(f"INSERT OR REPLACE INTO results ({columns}) VALUES ({marks})",
                   list(row.values()))


def set_status(run_id: int, status: str):
    with connect() as db:
        db.execute("UPDATE runs SET status=? WHERE id=?", (status, run_id))


def get_run(run_id: int):
    with connect() as db:
        row = db.execute("SELECT * FROM runs WHERE id=?", (run_id,)).fetchone()
        return dict(row) if row else None


def get_results(run_id: int) -> list[dict]:
    with connect() as db:
        rows = db.execute("SELECT * FROM results WHERE run_id=? ORDER BY question_id",
                          (run_id,))
        return [dict(r) for r in rows]


def list_runs() -> list[dict]:
    """Each run with its summary metrics. Errored questions are excluded from scores."""
    with connect() as db:
        runs = [dict(r) for r in db.execute("SELECT * FROM runs ORDER BY id DESC")]
    for run in runs:
        rows = get_results(run["id"])
        good = [r for r in rows if not r["error"]]
        run["scored"] = len(good)
        run["errors"] = len(rows) - len(good)
        run.update(summarise(good))
    return runs


def summarise(rows: list[dict]) -> dict:
    def mean(values):
        values = [v for v in values if v is not None]
        return sum(values) / len(values) if values else None

    latencies = sorted(r["latency"] for r in rows)
    claims = sum(r["claims"] for r in rows)
    costs = [r["cost"] for r in rows]
    return {
        "accuracy": mean(r["correctness"] for r in rows),
        "hallucination_rate": (sum(r["unsupported_claims"] for r in rows) / claims
                               if claims else None),
        "retrieval_hit_rate": mean(r["retrieval_hit"] for r in rows),
        "avg_latency": mean(latencies),
        # nearest-rank 95th percentile
        "p95_latency": (latencies[-(-95 * len(latencies) // 100) - 1]
                        if latencies else None),
        "total_cost": sum(costs) if costs and None not in costs else None,
    }
