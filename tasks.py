# async_concurrency_demo.py
import asyncio
import json
import random
import time
import httpx
from config import config

GROQ_ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"

async def generate_completion_raw(task_id: int, prompt: str) -> dict | None:
    headers = {
        "Authorization": f"Bearer {config.groq_api_key.get_secret_value()}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    payload = {
        "model": config.groq_model,
        "messages": [
            {"role": "system", "content": "You are an assistant that outputs strictly JSON."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.5,
        "response_format": {"type": "json_object"}
    }

    print(f"🚀 [Task {task_id}] Fired request at {time.strftime('%X')}")

    # Reusing connection pool across requests
    async with httpx.AsyncClient(timeout=15.0) as client:
        for attempt in range(config.max_retries):
            try:
                response = await client.post(GROQ_ENDPOINT, headers=headers, json=payload)

                if response.status_code == 200:
                    raw_data = response.json()
                    ai_content = raw_data["choices"][0]["message"]["content"]
                    print(f"✅ [Task {task_id}] Completed at {time.strftime('%X')}")
                    return json.loads(ai_content)

                # Async Non-blocking Backoff for Rate Limits
                elif response.status_code == 429:
                    retry_after = response.headers.get("Retry-After")
                    wait_time = float(retry_after) if retry_after else (2 ** attempt) + random.uniform(0, 1)
                    print(f"⚠️ [Task {task_id}] 429 Rate Limit hit! Pausing for {wait_time:.2f}s (Non-blocking)...")
                    
                    # Yields control back to event loop so other tasks can run
                    await asyncio.sleep(wait_time)

                else:
                    response.raise_for_status()

            except httpx.HTTPStatusError as err:
                print(f"❌ [Task {task_id}] HTTP Error: {err.response.status_code}")
                break
            except json.JSONDecodeError:
                print(f"❌ [Task {task_id}] Failed to parse JSON response.")
                break

    return None

async def main():
    prompts = [
        "Give 1 fact about Python in JSON with key 'fact'.",
        "Give 1 fact about JavaScript in JSON with key 'fact'.",
        "Give 1 fact about Rust in JSON with key 'fact'.",
        "Give 1 fact about Go in JSON with key 'fact'."
    ]

    start_time = time.perf_counter()
    print("--- Starting Concurrent Batch Execution ---\n")

    # Launching all 4 API tasks simultaneously into the Asyncio Event Loop
    tasks = [generate_completion_raw(i + 1, prompt) for i, prompt in enumerate(prompts)]
    
    # asyncio.gather waits for all concurrent requests to complete
    results = await asyncio.gather(*tasks)

    total_duration = time.perf_counter() - start_time
    print(f"\n--- Batch Finished in {total_duration:.2f} seconds ---")
    
    print("\nParsed Aggregated Output:")
    for idx, res in enumerate(results, start=1):
        print(f"Result {idx}: {res}")

if __name__ == "__main__":
    asyncio.run(main())