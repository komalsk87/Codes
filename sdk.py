# sdk_demo.py
import asyncio
from groq import AsyncGroq
from config import config

async def main():
    # 1. Initialize Async Client using injected secure settings
    client = AsyncGroq(
        api_key=config.groq_api_key.get_secret_value()
    )

    print(f"Querying Groq Model ({config.groq_model})...")

    # 2. Make Non-blocking Async Request
    chat_completion = await client.chat.completions.create(
        model=config.groq_model,
        messages=[
            {"role": "user", "content": "Explain JSON in one sentence."}
        ],
        max_tokens=100
    )

    # 3. Access structured output from response object
    reply = chat_completion.choices[0].message.content
    print("\nModel Reply:")
    print(reply)

    # 4. Convert SDK Pydantic model back to a dict/JSON object
    raw_dict = chat_completion.model_dump()
    print("\nTotal Tokens Consumed:", raw_dict["usage"]["total_tokens"])

if __name__ == "__main__":
    asyncio.run(main())