"""Settings: paths, .env values, prompts and model prices."""
import json
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

DB_PATH = Path(os.getenv("DB_PATH", ROOT / "results.db"))
KNOWLEDGE_PATH = ROOT / "data" / "knowledge.md"
QUESTIONS_PATH = ROOT / "data" / "questions.jsonl"
PRICES = json.loads((ROOT / "models.json").read_text(encoding="utf-8"))

PROMPTS = {
    "basic": "Answer the question using the context.",
    "strict": (
        "Answer ONLY from the context. If the context does not contain the answer, "
        "reply exactly: The documents do not say. Keep the answer under 40 words."
    ),
}


def is_mock() -> bool:
    return os.getenv("MOCK", "0") == "1"


def judge_model() -> str:
    return os.getenv("JUDGE_MODEL", "gemini-3.8-flash")


def cost_usd(model: str, input_tokens: int, output_tokens: int):
    """Cost at paid-tier prices. Returns None if the model has no price listed."""
    price = PRICES.get(model)
    if price is None:
        return None
    return (input_tokens * price["input_per_million"]
            + output_tokens * price["output_per_million"]) / 1_000_000
