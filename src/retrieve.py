"""Build a grounded query engine over the existing Qdrant index.

Hooks for hybrid retrieval and reranking are marked TODO — those are the
natural next upgrades to show depth.
"""
import qdrant_client
from llama_index.core import VectorStoreIndex, Settings
from llama_index.core.prompts import PromptTemplate
from llama_index.vector_stores.qdrant import QdrantVectorStore

import config

GROUNDED_PROMPT = PromptTemplate(
    "You are a financial-filings analyst. Answer the question using ONLY the "
    "context below. Do not use outside knowledge. If the context is "
    "insufficient, say so explicitly. Cite the source of each claim using the "
    "company and fiscal year from the context metadata.\n\n"
    "Context:\n{context_str}\n\n"
    "Question: {query_str}\n\n"
    "Grounded, cited answer:"
)


def get_query_engine(top_k: int = config.TOP_K):
    Settings.embed_model = config.get_embed_model()
    Settings.llm = config.get_llm()

    client = qdrant_client.QdrantClient(url=config.QDRANT_URL)
    vector_store = QdrantVectorStore(client=client, collection_name=config.COLLECTION)
    index = VectorStoreIndex.from_vector_store(vector_store)

    # TODO: add BM25Retriever + QueryFusionRetriever for hybrid search
    # TODO: add SentenceTransformerRerank as a node_postprocessor
    return index.as_query_engine(
        similarity_top_k=top_k,
        text_qa_template=GROUNDED_PROMPT,
    )
