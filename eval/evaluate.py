"""Evaluate the RAG pipeline with RAGAS — the differentiator vs. typical demos.

Usage:
    python -m eval.evaluate

Edit QUESTIONS to match the filings you've ingested. This produces faithfulness,
answer relevancy, and context precision scores you can screenshot for your README.
"""
from datasets import Dataset
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy, context_precision

from src.retrieve import get_query_engine

# Replace with questions relevant to YOUR ingested filings.
QUESTIONS = [
    "What are the key risk factors mentioned?",
    "How did the company describe its revenue growth?",
    "What is the company's capital adequacy or liquidity position?",
]


def build_dataset():
    engine = get_query_engine()
    rows = {"question": [], "answer": [], "contexts": []}
    for q in QUESTIONS:
        resp = engine.query(q)
        rows["question"].append(q)
        rows["answer"].append(str(resp))
        rows["contexts"].append([n.get_content() for n in resp.source_nodes])
    return Dataset.from_dict(rows)


def main():
    ds = build_dataset()
    # context_precision/answer_relevancy need a judge LLM + embeddings;
    # RAGAS uses the configured defaults. faithfulness works fully grounded.
    result = evaluate(
        ds, metrics=[faithfulness, answer_relevancy, context_precision]
    )
    print("\n=== RAGAS SCORES ===")
    print(result)


if __name__ == "__main__":
    main()
