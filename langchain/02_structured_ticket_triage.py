"""Turn a support ticket into a typed triage record."""

import os
from typing import Literal

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field


MODEL_NAME = "openai/gpt-oss-120b"
FALLBACK_MODEL_NAME = "llama-3.3-70b-versatile"


class TicketTriage(BaseModel):
    """Fields a support queue needs to route a new ticket."""

    category: str = Field(description="Short issue category, such as billing or access")
    priority: Literal["low", "normal", "high", "urgent"]
    summary: str = Field(description="One-sentence summary of the customer's issue")
    next_action: str = Field(description="The next useful action for the support team")


def main() -> None:
    load_dotenv()
    if not os.getenv("GROQ_API_KEY") or os.getenv("GROQ_API_KEY") == "add_your_groq_api_key_here":
        raise RuntimeError("Set your Groq API key in the .env file before running this example.")

    model = ChatGroq(model=MODEL_NAME, temperature=0)
    fallback_model = ChatGroq(model=FALLBACK_MODEL_NAME, temperature=0)
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "Triage the support ticket. Do not claim a refund has been issued."),
            ("human", "{ticket}"),
        ]
    )
    ticket = (
        "I was charged twice for order 5821. One charge is still pending, "
        "and I need to know whether I should dispute it."
    )
    primary_chain = prompt | model.with_structured_output(TicketTriage)
    fallback_chain = prompt | fallback_model.with_structured_output(TicketTriage)
    triage = primary_chain.with_fallbacks([fallback_chain]).invoke({"ticket": ticket})

    print(triage.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
