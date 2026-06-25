"""Ingest filings: load -> chunk -> embed -> store in Qdrant.

Usage:
    python -m src.ingest
Drop PDFs/.txt files into data/filings/ first. Filename convention
'COMPANY_FY2024.pdf' is parsed into metadata for filtering.
"""
import os
import qdrant_client
from llama_index.core import (
    SimpleDirectoryReader, StorageContext, VectorStoreIndex, Settings,
)
from llama_index.core.node_parser import SentenceSplitter
from llama_index.vector_stores.qdrant import QdrantVectorStore

import config


def _metadata_from_filename(filename: str) -> dict:
    base = os.path.splitext(os.path.basename(filename))[0]
    parts = base.split("_")
    company = parts[0] if parts else base
    fiscal_year = next((p for p in parts if p.upper().startswith("FY")), "unknown")
    return {"company": company, "fiscal_year": fiscal_year, "source": base}


def main():
    Settings.embed_model = config.get_embed_model()
    Settings.llm = config.get_llm()

    docs = SimpleDirectoryReader(
        config.DATA_DIR, file_metadata=_metadata_from_filename
    ).load_data()
    print(f"Loaded {len(docs)} document(s) from {config.DATA_DIR}")

    client = qdrant_client.QdrantClient(url=config.QDRANT_URL)
    vector_store = QdrantVectorStore(client=client, collection_name=config.COLLECTION)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    splitter = SentenceSplitter(
        chunk_size=config.CHUNK_SIZE, chunk_overlap=config.CHUNK_OVERLAP
    )

    VectorStoreIndex.from_documents(
        docs, storage_context=storage_context, transformations=[splitter]
    )
    print(f"Indexed into Qdrant collection '{config.COLLECTION}'. Ready to query.")


if __name__ == "__main__":
    main()
