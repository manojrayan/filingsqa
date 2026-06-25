# APPROACH.md — Design Rationale & Methodology

This is the authoritative knowledge base for FilingsQA. Keep it current as the
design evolves; code changes should be reflected here.

## 1. Problem
Investors need answers grounded in primary sources (filings), not LLM recall.
Hallucinated financials are dangerous. FilingsQA enforces grounding + citations.

## 2. Architecture
```
filings/ ──▶ ingest (chunk + embed) ──▶ Qdrant
                                           │
query ──▶ embed ──▶ retrieve top-k ──▶ rerank ──▶ LLM (grounded prompt) ──▶ cited answer
                                                          │
                                                       RAGAS eval
```

## 3. Key decisions
- **Chunking:** 512 tokens, 64 overlap. Sentence-aware splitting keeps financial
  tables/clauses intact. Tune per document type.
- **Embeddings:** `bge-small-en-v1.5` — strong on retrieval benchmarks, runs on
  CPU, free. Upgrade path: `bge-large` or Voyage/OpenAI for higher recall.
- **Vector store:** Qdrant — payload filtering lets us scope queries by
  `company` / `fiscal_year` metadata (critical for multi-filing corpora).
- **Retrieval:** dense top-k now; BM25 hybrid + cross-encoder rerank are the
  next upgrade (hooks left in `src/retrieve.py`).
- **Generation:** system prompt forbids using outside knowledge; answers must
  cite source nodes. Refuses when context is insufficient.
- **Eval:** RAGAS faithfulness (is the answer supported by context?), answer
  relevancy, and context precision. This is the differentiator — most demos skip it.

## 4. Provider swap (cost control)
`config.py` centralizes provider selection. Local (Ollama + bge) = $0.
Set `LLM_PROVIDER="openai"` / `EMBED_PROVIDER="openai"` for the cloud demo.

## 5. Roadmap
- [ ] Hybrid retrieval (BM25 + dense)
- [ ] Cross-encoder reranking
- [ ] Metadata filtering UI (pick company / year)
- [ ] Self-reflection loop (re-query if faithfulness low) — ties to nl2sql-reflect pattern
- [ ] Streaming responses in Streamlit
