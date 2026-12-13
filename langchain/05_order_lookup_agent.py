"""Let an agent use read-only order and return-policy tools."""

import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_groq import ChatGroq


MODEL_NAME = "openai/gpt-oss-120b"
ORDERS = {
    "ORD-1042": "shipped; estimated delivery 2026-11-27",
    "ORD-2088": "processing; estimated dispatch 2026-11-26",
}


@tool
def lookup_order(order_id: str) -> str:
    """Look up the status and estimated delivery for an order ID."""
    status = ORDERS.get(order_id.upper())
    if status is None:
        return f"No sample order was found for {order_id}."
    return f"Order {order_id.upper()} is {status}."


@tool
def get_return_policy() -> str:
    """Return the store's basic return policy."""
    return (
        "Unused items in original packaging can be returned within 30 days "
        "of delivery. Begin the return from the Orders page."
    )


def main() -> None:
    load_dotenv()
    if not os.getenv("GROQ_API_KEY") or os.getenv("GROQ_API_KEY") == "add_your_groq_api_key_here":
        raise RuntimeError("Set your Groq API key in the .env file before running this example.")

    agent = create_agent(
        model=ChatGroq(model=MODEL_NAME, temperature=0),
        tools=[lookup_order, get_return_policy],
        system_prompt=(
            "You are a retail support assistant. Use the available tools for "
            "order status and return policy questions. Do not invent order data."
        ),
    )
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "Where is order ORD-1042, and when should it arrive?",
                }
            ]
        }
    )
    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()
