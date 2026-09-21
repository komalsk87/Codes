# async_error_handling_demo.py
import asyncio
import json
import random
import time
import httpx
from config import config

GROQ_ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"

async def generate_completion_raw(task_id: int, prompt: str, override_model: str = None) -> dict:
    headers = {
        "Authorization": f"Bearer {config.groq_api_key.get_secret_value()}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    # Intentional error injection via override_model
    target_model = override_model if override_model else config.groq_model

    payload = {
        "model": target_model,
        "messages": [
            {"role": "system", "content": "You are an assistant that outputs strictly JSON."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.5,
        "response_format": {"type": "json_object"}
    }

    print(f"🚀 [Task {task_id}] Fired request at {time.strftime('%X')} (Model: {target_model})")

    async with httpx.AsyncClient(timeout=15.0) as client:
        for attempt in range(config.max_retries):
            response = await client.post(GROQ_ENDPOINT, headers=headers, json=payload)

            if response.status_code == 200:
                raw_data = response.json()
                ai_content = raw_data["choices"][0]["message"]["content"]
                print(f"✅ [Task {task_id}] Completed successfully at {time.strftime('%X')}")
                return json.loads(ai_content)

            elif response.status_code == 429:
                retry_after = response.headers.get("Retry-After")
                wait_time = float(retry_after) if retry_after else (2 ** attempt) + random.uniform(0, 1)
                print(f"⚠️ [Task {task_id}] 429 Rate Limit hit! Retrying in {wait_time:.2f}s...")
                await asyncio.sleep(wait_time)

            else:
                # Force httpx to raise an HTTPStatusError exception for non-200 responses
                response.raise_for_status()

async def main():
    start_time = time.perf_counter()
    print("--- Starting Execution with 1 Faulty Task ---\n")

    # Define tasks: Task 3 is intentionally given a broken model name
    tasks = [
        generate_completion_raw(1, "Give 1 fact about Python in JSON with key 'fact'."),
        generate_completion_raw(2, "Give 1 fact about JavaScript in JSON with key 'fact'."),
        generate_completion_raw(3, "Give 1 fact about Rust in JSON with key 'fact'.", override_model="invalid-model-id"),
        generate_completion_raw(4, "Give 1 fact about Go in JSON with key 'fact'.")
    ]

    # KEY ASYNC FEATURE: return_exceptions=True captures exceptions without crashing other tasks
    results = await asyncio.gather(*tasks, return_exceptions=True)

    total_duration = time.perf_counter() - start_time
    print(f"\n--- Batch Finished in {total_duration:.2f} seconds ---")
    
    print("\nProcessing Batch Results:")
    for idx, result in enumerate(results, start=1):
        # Isolate exception objects from valid dictionary outputs
        if isinstance(result, Exception):
            print(f"❌ Result {idx} Failed with Exception: {type(result).__name__} -> {result}")
        else:
            print(f"✅ Result {idx} Success: {result}")

if __name__ == "__main__":
    asyncio.run(main())