"""Use a prompt template and LCEL chain to draft an incident update."""

import os

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq


MODEL_NAME = "openai/gpt-oss-120b"


def main() -> None:
    load_dotenv()
    if not os.getenv("GROQ_API_KEY") or os.getenv("GROQ_API_KEY") == "add_your_groq_api_key_here":
        raise RuntimeError("Set your Groq API key in the .env file before running this example.")

    model = ChatGroq(model=MODEL_NAME, temperature=0)
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are an operations communications assistant. Write a concise, "
                "factual incident update for non-technical customers. Do not invent facts.",
            ),
            (
                "human",
                "Incident: {incident}\n"
                "Customer impact: {impact}\n"
                "Mitigation: {mitigation}\n"
                "Next update: {next_update}",
            ),
        ]
    )
    chain = prompt | model | StrOutputParser()

    update = chain.invoke(
        {
            "incident": "Checkout requests are intermittently timing out.",
            "impact": "Some customers cannot complete purchases.",
            "mitigation": "Engineers have shifted traffic to healthy capacity.",
            "next_update": "In 30 minutes",
        }
    )
    print(update)


if __name__ == "__main__":
    main()
