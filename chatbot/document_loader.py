from pathlib import Path
from typing import Iterable

from langchain_community.document_loaders import (
    Docx2txtLoader,
    PyPDFLoader,
    TextLoader,
)
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from chatbot.config import config


SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md", ".docx"}


def load_documents(paths: Iterable[Path]) -> list[Document]:
    documents: list[Document] = []

    for path in paths:
        suffix = path.suffix.lower()

        if suffix not in SUPPORTED_EXTENSIONS:
            continue

        if suffix == ".pdf":
            loader = PyPDFLoader(str(path))
        elif suffix == ".docx":
            loader = Docx2txtLoader(str(path))
        else:
            loader = TextLoader(str(path), encoding="utf-8")

        documents.extend(loader.load())

    return documents


def split_documents(documents: list[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.chunk_size,
        chunk_overlap=config.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(documents)
