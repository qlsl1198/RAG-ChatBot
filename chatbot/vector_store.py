from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings

from chatbot.config import config


def get_embeddings() -> OllamaEmbeddings:
    return OllamaEmbeddings(model=config.embedding_model)


def get_vector_store() -> Chroma:
    Path(config.chroma_db_dir).mkdir(parents=True, exist_ok=True)
    return Chroma(
        collection_name=config.collection_name,
        embedding_function=get_embeddings(),
        persist_directory=config.chroma_db_dir,
    )


def add_documents_to_vector_store(documents: list[Document]) -> int:
    if not documents:
        return 0

    vector_store = get_vector_store()
    vector_store.add_documents(documents)
    return len(documents)


def get_retriever():
    return get_vector_store().as_retriever(search_kwargs={"k": config.retrieval_k})
