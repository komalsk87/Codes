from fastapi import FastAPI
from langchain_groq import ChatGroq
from langchain_groq import ChatGroq
from pydantic import BaseModel

app = FastAPI()

class promptrequest(BaseModel):
    prompt: str

@app.post("/prompt")
def generate_response(request: promptrequest):
    prompt = f"Write a short poem about the beauty of nature and flowers.\n\n{request.prompt}"

client = ChatGroq(
    model="openai/gpt-oss-120b",
)

@app.post("/generate")
def generate_response(request: promptrequest):
    prompt = f"Write a short poem about the beauty of nature and flowers.\n\n{request.prompt}"
    response = client.invoke(prompt)
    return {"response": response}