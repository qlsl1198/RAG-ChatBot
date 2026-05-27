from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnablePassthrough
from langchain_ollama import ChatOllama

from chatbot.config import config
from chatbot.vector_store import get_retriever


def create_llm() -> ChatOllama:
    return ChatOllama(
        model=config.deepseek_model,
        temperature=0.2,
    )


def format_docs(docs) -> str:
    if not docs:
        return "검색된 문서 내용이 없습니다."

    formatted = []
    for index, doc in enumerate(docs, start=1):
        source = doc.metadata.get("source", "unknown")
        formatted.append(f"[문서 {index}] 출처: {source}\n{doc.page_content}")
    return "\n\n".join(formatted)


def to_langchain_messages(history: list[dict[str, str]]):
    messages = []
    for item in history:
        role = item.get("role")
        content = item.get("content", "")
        if role == "user":
            messages.append(HumanMessage(content=content))
        elif role == "assistant":
            messages.append(AIMessage(content=content))
    return messages


def create_rag_chain():
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "너는 문서 기반으로 답변하는 한국어 AI 챗봇이다. "
                "반드시 제공된 문서 맥락을 우선 사용하고, 문서에 없는 내용은 추측하지 말고 모른다고 말한다. "
                "답변은 친절하고 간결하게 작성한다.\n\n"
                "문서 맥락:\n{context}",
            ),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{question}"),
        ]
    )

    retriever = get_retriever()
    llm = create_llm()

    return (
        RunnablePassthrough.assign(
            context=lambda item: format_docs(retriever.invoke(item["question"]))
        )
        | prompt
        | llm
        | StrOutputParser()
    )


def answer_question(question: str, history: list[dict[str, str]]) -> str:
    chain = create_rag_chain()
    return chain.invoke(
        {
            "question": question,
            "chat_history": to_langchain_messages(history),
        }
    )
