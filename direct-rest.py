import asyncio
import httpx
from config import config

GROQ_MODELS_ENDPOINT = "https://api.groq.com/openai/v1/models"

async def get_active_groq_models():
    # 1. Standard Auth Headers
    headers = {
        "Authorization": f"Bearer {config.groq_api_key.get_secret_value()}",
        "Content-Type": "application/json"
    }

    # 2. Issue GET request to retrieve all available models
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(GROQ_MODELS_ENDPOINT, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract list of available model IDs
            models = [model["id"] for model in data.get("data", [])]
            return models

        except httpx.HTTPStatusError as err:
            print(f"Failed to fetch models: HTTP {err.response.status_code}")
            print(err.response.text)
            return []

async def main():
    print("Fetching active models from Groq API...")
    available_models = await get_active_groq_models()
    
    if available_models:
        print("\nSuccessfully retrieved active models:")
        for m in available_models[:5]:  # Print top 5
            print(f" - {m}")
    else:
        print("No models found or invalid API key.")

if __name__ == "__main__":
    asyncio.run(main())