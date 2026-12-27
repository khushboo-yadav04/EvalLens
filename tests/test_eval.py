import pytest

from app import config, db, rag, runner, scoring


@pytest.fixture(autouse=True)
def mock_mode(monkeypatch, tmp_path):
    monkeypatch.setenv("MOCK", "1")
    monkeypatch.delenv("RAG_ADAPTER", raising=False)
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "test.db")


def test_chunks_cover_whole_text():
    text = " ".join(str(i) for i in range(100))
    chunks = rag.split_into_chunks(text, 30, overlap=10)
    assert all(len(c.split()) <= 30 for c in chunks)
    assert chunks[-1].split()[-1] == "99"


def test_evidence_exists_in_handbook():
    handbook = config.KNOWLEDGE_PATH.read_text(encoding="utf-8")
    questions = runner.load_questions()
    assert 50 <= len(questions) <= 100
    assert all(q["evidence"] in handbook for q in questions)


def test_bad_judge_reply_is_rejected():
    with pytest.raises(ValueError):
        scoring.parse_judgement("Looks good to me!")
    with pytest.raises(ValueError):
        scoring.parse_judgement('{"correctness": 5, "claims": 1, "unsupported_claims": 0}')


def test_full_run_is_saved():
    run_id = db.create_run("gemini-3.8-flash", "strict", 120, 3, total=5)
    runner.execute_run(run_id)
    run = db.list_runs()[0]
    assert (run["status"], run["scored"], run["errors"]) == ("done", 5, 0)
    assert run["total_cost"] > 0


def test_run_stops_after_three_errors(monkeypatch):
    def broken(*args):
        raise RuntimeError("no quota")

    monkeypatch.setattr(rag, "get_pipeline", lambda: broken)
    run_id = db.create_run("gemini-3.8-flash", "strict", 120, 3, total=10)
    runner.execute_run(run_id)
    run = db.list_runs()[0]
    assert (run["status"], run["scored"], run["errors"]) == ("stopped", 0, 3)
    assert run["accuracy"] is None
