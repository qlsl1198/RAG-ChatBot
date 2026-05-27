from pathlib import Path
from uuid import uuid4

import streamlit as st

from chatbot.config import config
from chatbot.document_loader import load_documents, split_documents
from chatbot.rag_chain import answer_question
from chatbot.vector_store import add_documents_to_vector_store


UPLOAD_DIR = Path("uploaded_docs")
DATA_DIR = Path("data")
SAMPLE_DOC = Path("sample_docs/global_education_program.md")
SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md", ".docx"}


st.set_page_config(page_title="DeepSeek-R1 RAG Chatbot", page_icon="🤖", layout="wide")


def initialize_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "안녕하세요. 문서를 업로드하고 질문하면 DeepSeek-R1 기반으로 답변해드릴게요.",
            }
        ]


def save_uploaded_files(uploaded_files) -> list[Path]:
    UPLOAD_DIR.mkdir(exist_ok=True)
    saved_paths = []

    for uploaded_file in uploaded_files:
        safe_name = Path(uploaded_file.name).name
        destination = UPLOAD_DIR / f"{uuid4().hex}_{safe_name}"
        destination.write_bytes(uploaded_file.getbuffer())
        saved_paths.append(destination)

    return saved_paths


def index_paths(paths: list[Path]) -> int:
    documents = load_documents(paths)
    chunks = split_documents(documents)
    return add_documents_to_vector_store(chunks)


def get_data_files() -> list[Path]:
    if not DATA_DIR.exists():
        return []

    return sorted(
        path
        for path in DATA_DIR.rglob("*")
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
    )


def show_indexing_error(exc: Exception) -> None:
    st.error(
        "문서 인덱싱에 실패했습니다. Ollama 서버가 실행 중인지, "
        f"`{config.embedding_model}` 임베딩 모델이 설치되어 있는지 확인해주세요."
    )
    st.code(str(exc), language="text")


initialize_state()

st.title("DeepSeek-R1 RAG Chatbot")
st.caption("LangChain + ChromaDB + Streamlit")

with st.sidebar:
    st.header("문서 인덱싱")
    st.write(f"LLM: `{config.deepseek_model}`")
    st.write(f"Embedding: `{config.embedding_model}`")
    st.write(f"Vector DB: `{config.chroma_db_dir}`")

    uploaded_files = st.file_uploader(
        "문서 업로드",
        type=["pdf", "txt", "md", "docx"],
        accept_multiple_files=True,
    )

    if st.button("업로드 문서 인덱싱", use_container_width=True):
        if not uploaded_files:
            st.warning("먼저 문서를 업로드해주세요.")
        else:
            with st.spinner("문서를 읽고 벡터 DB에 저장하는 중입니다..."):
                try:
                    saved = save_uploaded_files(uploaded_files)
                    chunk_count = index_paths(saved)
                except Exception as exc:
                    show_indexing_error(exc)
                else:
                    st.success(f"{chunk_count}개 문서 조각을 ChromaDB에 저장했습니다.")

    data_files = get_data_files()
    with st.expander("data 폴더 파일", expanded=False):
        if data_files:
            for path in data_files:
                st.write(f"- `{path}`")
        else:
            st.write("`data/` 폴더에 인덱싱 가능한 문서가 없습니다.")

    if st.button("data 폴더 인덱싱", use_container_width=True):
        if not data_files:
            st.warning("`data/` 폴더에 PDF, TXT, MD, DOCX 파일을 넣어주세요.")
        else:
            with st.spinner("data 폴더의 문서를 인덱싱하는 중입니다..."):
                try:
                    chunk_count = index_paths(data_files)
                except Exception as exc:
                    show_indexing_error(exc)
                else:
                    st.success(
                        f"{len(data_files)}개 파일에서 {chunk_count}개 문서 조각을 ChromaDB에 저장했습니다."
                    )

    if st.button("샘플 문서 인덱싱", use_container_width=True):
        with st.spinner("샘플 문서를 인덱싱하는 중입니다..."):
            try:
                chunk_count = index_paths([SAMPLE_DOC])
            except Exception as exc:
                show_indexing_error(exc)
            else:
                st.success(f"샘플 문서 {chunk_count}개 조각을 저장했습니다.")

    if st.button("대화 초기화", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


question = st.chat_input("문서 내용에 대해 질문해보세요")

if question:
    st.session_state.messages.append({"role": "user", "content": question})

    with st.chat_message("user"):
        st.markdown(question)

    previous_history = st.session_state.messages[:-1]

    with st.chat_message("assistant"):
        with st.spinner("DeepSeek-R1이 문서를 검색하고 답변하는 중입니다..."):
            try:
                answer = answer_question(question, previous_history)
            except Exception as exc:
                answer = (
                    "답변을 생성하지 못했습니다. Ollama 서버가 실행 중인지, "
                    f"`{config.deepseek_model}` 및 `{config.embedding_model}` 모델이 설치되어 있는지 확인해주세요.\n\n"
                    f"오류: `{exc}`"
                )
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
