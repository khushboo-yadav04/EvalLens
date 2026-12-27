# EvalLens – LLM Evaluation Dashboard

**See how good your AI's answers really are.**

EvalLens is an LLM evaluation dashboard designed to test and measure the performance of AI-powered applications, especially Retrieval-Augmented Generation (RAG) systems. It evaluates AI-generated responses based on accuracy, hallucination, response time, and cost.

The goal is to help developers understand how reliable their AI applications are and compare different models, prompts, and configurations.

## Key Features

- **Answer Accuracy:** Evaluate whether AI-generated answers are correct and relevant.
- **Hallucination Detection:** Identify responses containing unsupported or incorrect information.
- **Response Time:** Measure the time taken by AI models to generate answers.
- **Cost Tracking:** Monitor the estimated cost of model usage.
- **Model Comparison:** Compare different LLMs based on evaluation results.
- **Prompt Comparison:** Analyze how different prompts affect response quality.
- **Evaluation Dashboard:** View evaluation metrics and results in one place.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| FastAPI | Backend API |
| Ragas | RAG evaluation |
| SQLite | Database |
| Streamlit | Dashboard UI |

## How It Works

1. Provide a dataset containing questions and expected answers.
2. Run the questions through an AI/RAG application.
3. Collect generated responses and performance metrics.
4. Evaluate the responses using evaluation metrics.
5. Compare results across models and configurations.
6. Analyze the results through the dashboard.

## Project Structure

```text
EvalLens/
│
├── app/
│   ├── main.py
│   ├── evaluator.py
│   ├── metrics.py
│   └── database.py
│
├── data/
│   └── sample_questions.json
│
├── dashboard/
│   └── app.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

*Project structure may evolve during development.*

## Installation and Setup

**1. Clone the repository**

```bash
git clone https://github.com/khushboo-yadav04/EvalLens.git
```

**2. Navigate to the project directory**

```bash
cd EvalLens
```

**3. Create a virtual environment**

```bash
python -m venv .venv
```

**4. Activate the environment**

Windows:

```bash
.venv\Scripts\activate
```

**5. Install dependencies**

```bash
pip install -r requirements.txt
```

**6. Run the application**

Run the backend and dashboard using the commands configured in the project.

## Project Goals

- Build a practical LLM evaluation system.
- Understand RAG evaluation techniques.
- Improve AI response reliability.
- Compare LLM performance using measurable metrics.
- Gain hands-on experience with AI evaluation frameworks and backend development.

## Future Enhancements

- Support for multiple LLM providers.
- Automated evaluation of large question datasets.
- Interactive performance comparison charts.
- Evaluation history and downloadable reports.
- Integration with existing RAG applications.

## Author

**Khushboo Yadav**

B.Tech Computer Science and Engineering

- GitHub: [khushboo-yadav04](https://github.com/khushboo-yadav04)
- LinkedIn: [Khushboo Yadav](https://linkedin.com/in/khushbooyadav01/)

---

*EvalLens – Because AI answers should be evaluated, not just generated.*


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
