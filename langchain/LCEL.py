"""Pass the output of one LCEL model chain into a second chain."""

import os

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_groq import ChatGroq


MODEL_NAME = "openai/gpt-oss-120b"


def main() -> None:
    load_dotenv()
    if not os.getenv("GROQ_API_KEY") or os.getenv("GROQ_API_KEY") == "add_your_groq_api_key_here":
        raise RuntimeError("Set your Groq API key in the .env file before running this example.")

    model = ChatGroq(model=MODEL_NAME, temperature=0)

    explanation_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "Explain the requested topic clearly and factually."),
            ("human", "{topic}"),
        ]
    )
    final_answer_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "Write a concise answer using the supplied explanation."),
            ("human", "Topic: {topic}\nExplanation:\n{explanation}"),
        ]
    )

    explanation_chain = explanation_prompt | model | StrOutputParser()
    final_answer_chain = final_answer_prompt | model | StrOutputParser()

    combined_chain = RunnablePassthrough.assign(
        explanation=explanation_chain
    ) | final_answer_chain

    topic = "Why is regular exercise beneficial?"
    result = combined_chain.invoke({"topic": topic})
    print(result)


if __name__ == "__main__":
    main()