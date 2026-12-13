"""Retrieve relevant policy passages before answering a customer question."""

import os

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_groq import ChatGroq


MODEL_NAME = "openai/gpt-oss-120b"


def main() -> None:
    load_dotenv()
    if not os.getenv("GROQ_API_KEY") or os.getenv("GROQ_API_KEY") == "add_your_groq_api_key_here":
        raise RuntimeError("Set your Groq API key in the .env file before running this example.")

    source_documents = [
        Document(
            page_content=(
                "Customers may return unused items within 30 days of delivery. "
                "The item must be in its original packaging. Start a return from "
                "the Orders page and include the order number."
            ),
            metadata={"source": "returns"},
        ),
        Document(
            page_content=(
                "Refunds are sent to the original payment method after the returned "
                "item passes inspection. Allow 5 to 7 business days for the refund "
                "to appear after approval."
            ),
            metadata={"source": "refunds"},
        ),
        Document(
            page_content=(
                "Personalized items and perishable goods cannot be returned, "
                "unless they arrived damaged or incorrect. Contact support with "
                "photos within 48 hours of delivery."
            ),
            metadata={"source": "exceptions"},
        ),
    ]
    splitter = RecursiveCharacterTextSplitter(chunk_size=350, chunk_overlap=40)
    chunks = splitter.split_documents(source_documents)

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    vector_store = InMemoryVectorStore(embeddings)
    vector_store.add_documents(chunks)

    question = "The item arrived a week ago and is unused. How can I return it?"
    matches = vector_store.similarity_search(question, k=3)
    context = "\n\n".join(
        f"Source: {document.metadata['source']}\n{document.page_content}"
        for document in matches
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "Answer only from the supplied policy excerpts. If they do not "
                "contain the answer, say what is missing. Do not make up policy.",
            ),
            ("human", "Policy excerpts:\n{context}\n\nCustomer question: {question}"),
        ]
    )
    answer = (prompt | ChatGroq(model=MODEL_NAME, temperature=0)).invoke(
        {"context": context, "question": question}
    )

    print("Retrieved passages:")
    for document in matches:
        print(f"- [{document.metadata['source']}] {document.page_content}")
    print("\nAnswer:\n", answer.content)


if __name__ == "__main__":
    main()
