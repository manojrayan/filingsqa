"""Central configuration. Change providers here — nowhere else."""
import os
from dotenv import load_dotenv

load_dotenv()

# --- Provider selection ("local" = $0) -------------------------------------
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")      # "ollama" | "openai"
EMBED_PROVIDER = os.getenv("EMBED_PROVIDER", "hf")       # "hf" | "openai"

# --- Models ----------------------------------------------------------------
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
HF_EMBED_MODEL = os.getenv("HF_EMBED_MODEL", "BAAI/bge-small-en-v1.5")
OPENAI_LLM_MODEL = os.getenv("OPENAI_LLM_MODEL", "gpt-4o-mini")
OPENAI_EMBED_MODEL = os.getenv("OPENAI_EMBED_MODEL", "text-embedding-3-small")

# --- Vector store ----------------------------------------------------------
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
COLLECTION = os.getenv("COLLECTION", "filings")

# --- Chunking & retrieval --------------------------------------------------
CHUNK_SIZE = 512
CHUNK_OVERLAP = 64
TOP_K = 5

DATA_DIR = "data/filings"


def get_llm():
    if LLM_PROVIDER == "openai":
        from llama_index.llms.openai import OpenAI
        return OpenAI(model=OPENAI_LLM_MODEL)
    from llama_index.llms.ollama import Ollama
    return Ollama(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL, request_timeout=120)


def get_embed_model():
    if EMBED_PROVIDER == "openai":
        from llama_index.embeddings.openai import OpenAIEmbedding
        return OpenAIEmbedding(model=OPENAI_EMBED_MODEL)
    from llama_index.embeddings.huggingface import HuggingFaceEmbedding
    return HuggingFaceEmbedding(model_name=HF_EMBED_MODEL)
