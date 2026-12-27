"""Streamlit dashboard. Start with: streamlit run dashboard.py"""
import os

import altair as alt
import pandas as pd
import requests
import streamlit as st

API = os.getenv("API_URL", "http://127.0.0.1:8000")


def call(method, path, **kwargs):
    try:
        response = requests.request(method, API + path, timeout=30, **kwargs)
        response.raise_for_status()
    except requests.RequestException as error:
        st.error(f"API error: {error}. Is the backend running?")
        st.stop()
    return response.json()


st.set_page_config(page_title="EvalLens: LLM Evaluation Dashboard", page_icon="📊", layout="wide")
st.markdown("""
<style>
.hero {padding: 1.6rem 2rem; border-radius: 18px; margin-bottom: 1rem;
       background: linear-gradient(120deg, #4F46E5, #9333EA 55%, #DB2777);}
.hero h1 {color: white; margin: 0; padding: 0; font-size: 2.1rem;}
.hero p {color: #EDE9FE; margin: .3rem 0 0;}
[data-testid="stMetric"] {background: #1A1F35; border: 1px solid #2E3559;
       border-radius: 16px; padding: 1rem 1.2rem;}
</style>
<div class="hero"><h1>📊 EvalLens: LLM Evaluation Dashboard</h1>
<p>Compare prompts, models and chunk sizes on accuracy, hallucination, speed and cost</p></div>
""", unsafe_allow_html=True)


def show(value, pattern):
    return "n/a" if pd.isna(value) else pattern.format(value)


options = call("GET", "/options")
if options["mock"]:
    st.warning("Mock mode is on: scores are fake. Set MOCK=0 in .env for real results.")

with st.sidebar:
    st.header("New run")
    model = st.selectbox("Model", options["models"])
    prompt = st.selectbox("Prompt", list(options["prompts"]), index=1)
    st.caption(options["prompts"][prompt])
    chunk_size = st.select_slider("Chunk size (words)", [40, 80, 120, 200, 400], value=120)
    top_k = st.slider("Chunks retrieved", 1, 5, 3)
    limit = st.slider("Number of questions", 1, options["questions"], 10)
    st.caption(f"About {limit * 2} API calls")
    if st.button("Start run", type="primary"):
        run_id = call("POST", "/runs", json={
            "model": model, "prompt": prompt, "chunk_size": chunk_size,
            "top_k": top_k, "limit": limit})["run_id"]
        st.success(f"Run {run_id} started. Press Refresh to see progress.")

st.button("Refresh")
runs = call("GET", "/runs")
if not runs:
    st.info("No runs yet. Start one from the sidebar.")
    st.stop()

table = pd.DataFrame(runs)
if not options["mock"]:
    table = table[table["mock"] == 0]
if table.empty:
    st.info("No real runs yet. Start one from the sidebar.")
    st.stop()

latest = table.iloc[0]
st.subheader(f"Latest run: #{latest['id']}")
st.caption(f"{latest['model']} · {latest['prompt']} prompt · {latest['chunk_size']} words · "
           f"{latest['scored']} of {latest['total']} scored · {latest['status']}")
cards = st.columns(4)
cards[0].metric("🎯 Accuracy", show(latest["accuracy"], "{:.0%}"))
cards[1].metric("⚠️ Hallucination", show(latest["hallucination_rate"], "{:.0%}"))
cards[2].metric("⚡ Avg latency", show(latest["avg_latency"], "{:.2f} s"))
cards[3].metric("💰 Cost", show(latest["total_cost"], "${:.4f}"))

compare, chart_tab = st.tabs(["📋 Compare runs", "📈 Charts"])
with compare:
    columns = ["id", "model", "prompt", "chunk_size", "top_k", "status", "scored", "total",
               "errors", "accuracy", "hallucination_rate", "retrieval_hit_rate",
               "avg_latency", "p95_latency", "total_cost"]
    bar = st.column_config.ProgressColumn
    st.dataframe(table[columns], hide_index=True, column_config={
        "accuracy": bar("accuracy", min_value=0, max_value=1, format="%.2f"),
        "hallucination_rate": bar("hallucination", min_value=0, max_value=1, format="%.2f"),
        "retrieval_hit_rate": bar("retrieval hit", min_value=0, max_value=1, format="%.2f"),
    })
    st.caption("Latency is in seconds. Cost is in USD at paid-tier prices. "
               "Compare runs only when they scored the same number of questions.")
with chart_tab:
    metric = st.selectbox("Metric", ["accuracy", "hallucination_rate", "retrieval_hit_rate",
                                     "avg_latency", "total_cost"],
                          format_func=lambda m: m.replace("_", " ").capitalize())
    chart = table.dropna(subset=[metric]).copy()
    if chart.empty:
        st.info("No values for this metric yet.")
    else:
        chart["run"] = chart.apply(
            lambda r: f"#{r['id']} {r['prompt']}, {r['chunk_size']} words", axis=1)
        st.altair_chart(
            alt.Chart(chart).mark_bar(cornerRadiusEnd=8, color="#8B5CF6").encode(
                x=alt.X(f"{metric}:Q", title=metric.replace("_", " ")),
                y=alt.Y("run:N", title=None, sort=None),
                tooltip=["run", "model", metric],
            ).properties(height=alt.Step(42)),
            width="stretch")

st.subheader("Question details")
run_id = st.selectbox("Run", table["id"].tolist())
if st.button("Resume this run"):
    call("POST", f"/runs/{run_id}/resume")
    st.success("Resumed.")
details = pd.DataFrame(call("GET", f"/runs/{run_id}/results"))
if details.empty:
    st.info("No results yet.")
else:
    if st.checkbox("Show only problems"):
        details = details[details["error"].notna() | (details["correctness"] < 0.7)
                          | (details["unsupported_claims"] > 0)]
    st.dataframe(details.drop(columns=["run_id"]), hide_index=True)
    st.download_button("Download CSV", details.to_csv(index=False), f"run_{run_id}.csv")
