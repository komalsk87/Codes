# direct_rest_demo.py
import asyncio
import json
import random
import httpx
from config import config

GROQ_ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"

async def generate_completion_raw(prompt: str) -> dict | None:
    # 1. Setup Secure Headers
    headers = {
        "Authorization": f"Bearer {config.groq_api_key.get_secret_value()}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    # 2. Build JSON Request Payload
    payload = {
        "model": config.groq_model,
        "messages": [
            {"role": "system", "content": "You are an assistant that outputs strictly JSON."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.5,
        "response_format": {"type": "json_object"}
    }

    # 3. Async HTTP Client Execution with Resilience
    async with httpx.AsyncClient(timeout=15.0) as client:
        for attempt in range(config.max_retries):
            try:
                response = await client.post(GROQ_ENDPOINT, headers=headers, json=payload)

                # Success
                if response.status_code == 200:
                    raw_data = response.json()
                    
                    # Extract the model's text payload safely
                    ai_content = raw_data["choices"][0]["message"]["content"]
                    
                    # Parse returned JSON string
                    return json.loads(ai_content)

                # Handle Rate Limits (HTTP 429)
                elif response.status_code == 429:
                    retry_after = response.headers.get("Retry-After")
                    wait_time = float(retry_after) if retry_after else (2 ** attempt) + random.uniform(0, 1)
                    print(f"[429 Rate Limit] Retrying in {wait_time:.2f}s...")
                    await asyncio.sleep(wait_time)

                else:
                    response.raise_for_status()

            except httpx.HTTPStatusError as err:
                print(f"HTTP Error: {err.response.status_code} - {err.response.text}")
                break
            except json.JSONDecodeError as err:
                print(f"Failed to parse JSON response: {err}")
                break

    return None

# Run Script
if __name__ == "__main__":
    test_prompt = 'Extract facts about Python in JSON with keys "language" and "is_object_oriented".'
    result = asyncio.run(generate_completion_raw(test_prompt))
    print("\nParsed Response from Groq API:")
    print(result)