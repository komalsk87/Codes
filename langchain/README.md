# LangChain: five practical examples

These standalone lessons use Groq's open-weight `openai/gpt-oss-120b` model. They demonstrate common LangChain building blocks in small business scenarios.

## Setup

1. Use Python 3.11 or 3.12 and create/activate a virtual environment.
2. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Add your own Groq API key to `.env`:

   ```dotenv
   GROQ_API_KEY=your_real_groq_api_key
   ```

   `.env` is ignored by Git. Never commit or share the real key. The checked-in `.env` contains only a placeholder; replace it with a key from the Groq console before running the examples.

4. Run any lesson from this directory, for example:

   ```powershell
   python 01_prompt_chain.py
   ```

The RAG lesson downloads the open embedding model `sentence-transformers/all-MiniLM-L6-v2` the first time it runs. The chat model and embeddings are separate: Groq generates answers, while the local embedding model searches the sample policy documents.

## Lessons

1. **`01_prompt_chain.py` — Drafting an incident update.** `ChatPromptTemplate` keeps instructions and input fields separate. `StrOutputParser` converts the model response to text, and LCEL's `|` operator composes the prompt, model, and parser into one runnable chain.
2. **`02_structured_ticket_triage.py` — Classifying support tickets.** A Pydantic schema describes the expected result; `with_structured_output` asks the model for validated, typed fields rather than an unstructured paragraph.
3. **`03_conversation_history.py` — Continuing a customer-support conversation.** `MessagesPlaceholder` inserts prior turns into the prompt, and `RunnableWithMessageHistory` loads and saves messages per session ID. This example keeps history in memory, so it is lost when the process exits.
4. **`04_rag_policy_assistant.py` — Answering questions from a return policy.** Text splitting prepares documents, local Hugging Face embeddings represent their meaning, and an in-memory vector store retrieves relevant passages. The prompt grounds the answer in those passages; this is retrieval-augmented generation (RAG).
5. **`05_order_lookup_agent.py` — Answering order questions.** `@tool` exposes narrowly scoped order and policy lookups to an agent. `create_agent` lets the model decide when to call those tools and use their results in a response. The sample order data is mock data.

The examples use a Groq-hosted open-weight model; the model is not run locally. Check Groq's model catalog and your account availability if the selected model is no longer offered.
