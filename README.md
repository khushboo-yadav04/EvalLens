# LLM Evaluation Dashboard

Tests a RAG app on a fixed set of questions and compares models, prompts and chunk sizes.

## What it measures

| Metric | How |
|---|---|
| Accuracy | An LLM judge compares each answer with the expected answer (0 to 1) |
| Hallucination rate | Unsupported claims divided by all claims, as counted by the judge |
| Retrieval hit rate | Whether the sentence holding the answer was retrieved (no LLM needed) |
| Speed | Average and 95th percentile time of the answer call |
| Cost | Token counts multiplied by the prices in `models.json` |

## Stack

Python, FastAPI, SQLite, Streamlit, scikit-learn (TF-IDF retrieval), any OpenAI-compatible LLM API.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
uvicorn app.main:app --reload    # terminal 1
streamlit run dashboard.py       # terminal 2
```

## Test data

`data/make_data.py` builds a fictional handbook and 50 questions, 10 of which have no answer
in the handbook, to check whether the system invents one.

## Test your own RAG app

Create `my_adapter.py` and set `RAG_ADAPTER=my_adapter:answer_question` in `.env`:

```python
def answer_question(question, prompt, model, chunk_size, top_k):
    # call your own retrieval and LLM here
    return {"answer": "...", "contexts": ["retrieved text"], "latency": 1.2,
            "input_tokens": 500, "output_tokens": 40}
```

Then replace `data/questions.jsonl` with questions about your own documents.

## Limitations

- The judge is an LLM and can be wrong. Spot-check its scores by hand.
- One run per setting is a small sample, so small differences may be noise.
- The sample handbook is short and simple.
- Cost covers the answer call only, not the judge.

## Results

Add your own results table and a screenshot here after real runs.
