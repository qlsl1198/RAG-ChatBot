import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class AppConfig:
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    deepseek_model: str = os.getenv("DEEPSEEK_MODEL", "deepseek-r1:1.5b")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")
    chroma_db_dir: str = os.getenv("CHROMA_DB_DIR", "./chroma_db")
    collection_name: str = "deepseek_rag_chatbot"
    chunk_size: int = 900
    chunk_overlap: int = 150
    retrieval_k: int = 4


config = AppConfig()
