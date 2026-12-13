"""Keep a short-lived chat history for each customer session."""

import os

from dotenv import load_dotenv
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_groq import ChatGroq


MODEL_NAME = "openai/gpt-oss-120b"
history_by_session: dict[str, InMemoryChatMessageHistory] = {}


def get_session_history(session_id: str) -> InMemoryChatMessageHistory:
    """Return the message store for a session, creating it on first use."""
    if session_id not in history_by_session:
        history_by_session[session_id] = InMemoryChatMessageHistory()
    return history_by_session[session_id]


def main() -> None:
    load_dotenv()
    if not os.getenv("GROQ_API_KEY") or os.getenv("GROQ_API_KEY") == "add_your_groq_api_key_here":
        raise RuntimeError("Set your Groq API key in the .env file before running this example.")

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "You are a helpful retail support assistant. Keep answers concise."),
            MessagesPlaceholder(variable_name="history"),
            ("human", "{question}"),
        ]
    )
    chain_with_history = RunnableWithMessageHistory(
        prompt | ChatGroq(model=MODEL_NAME, temperature=0),
        get_session_history,
        input_messages_key="question",
        history_messages_key="history",
    )
    config = {"configurable": {"session_id": "customer-1001"}}

    first_reply = chain_with_history.invoke(
        {"question": "My delivery address is 17 Pine Street."}, config=config
    )
    print("Assistant:", first_reply.content)

    second_reply = chain_with_history.invoke(
        {"question": "What address should the parcel go to?"}, config=config
    )
    print("Assistant:", second_reply.content)


if __name__ == "__main__":
    main()
