"""A small RAG pipeline: split the document, find the best chunks, ask the LLM.

To test your own app (for example a resume analyzer), write a function with the same
signature as answer_question and set RAG_ADAPTER=module:function in .env.
"""
import importlib
import os

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from . import config, llm


def split_into_chunks(text: str, chunk_size: int, overlap: int = 20) -> list[str]:
    """Split text into chunks of chunk_size words; neighbours share `overlap` words."""
    words = text.split()
    step = max(chunk_size - overlap, 1)
    chunks = []
    for start in range(0, len(words), step):
        chunks.append(" ".join(words[start:start + chunk_size]))
        if start + chunk_size >= len(words):
            break
    return chunks


def retrieve(question: str, chunks: list[str], top_k: int) -> list[str]:
    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform(chunks + [question])
    scores = cosine_similarity(matrix[-1], matrix[:-1])[0]
    best = scores.argsort()[::-1][:top_k]
    return [chunks[i] for i in best]


def answer_question(question: str, prompt: str, model: str, chunk_size: int, top_k: int) -> dict:
    text = config.KNOWLEDGE_PATH.read_text(encoding="utf-8")
    contexts = retrieve(question, split_into_chunks(text, chunk_size), top_k)

    if config.is_mock():
        fake = contexts[0].split(". ")[0]
        return {"answer": fake, "contexts": contexts, "latency": 0.01,
                "input_tokens": len(" ".join(contexts).split()),
                "output_tokens": len(fake.split())}

    user = "Context:\n" + "\n---\n".join(contexts) + f"\n\nQuestion: {question}"
    reply = llm.chat(model, config.PROMPTS[prompt], user)
    return {"answer": reply["text"], "contexts": contexts, "latency": reply["latency"],
            "input_tokens": reply["input_tokens"], "output_tokens": reply["output_tokens"]}


def get_pipeline():
    """The function under test: your adapter if set, otherwise the built-in one."""
    adapter = os.getenv("RAG_ADAPTER")
    if not adapter:
        return answer_question
    module_name, function_name = adapter.split(":")
    return getattr(importlib.import_module(module_name), function_name)
