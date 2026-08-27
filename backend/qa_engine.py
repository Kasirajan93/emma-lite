"""
EMMA-Lite QA Engine

Current step:
Connect the QA engine to the semantic retriever.
"""

import requests
from .retriever import retrieve



def build_context(documents):
    """
    Combine retrieved documents into one context string
    that can later be given to the LLM.
    """

    context = "\n\n".join(documents)

    return context


def build_prompt(question, context):
    """
    Create the instruction that will be sent to the local LLM.
    """

    prompt = f"""
/no_think
    
You are EMMA, a clinic information assistant.

Answer the user's question using only the provided context.

Return only the final answer.
Do not show reasoning, analysis, or intermediate steps.


If the answer is not present in the context, say:
"I don't have enough information to answer that."

Context:
{context}

Question:
{question}

Answer:
"""

    return prompt




def ask_ollama(prompt):
    """Send the prompt to Ollama and return only the final answer."""

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen2.5:3b",
                "prompt": prompt,
                "stream": False,
                "think": False,
                "options": {
                    "num_predict": 500,
                    "temperature": 0.1
                }
            },
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        # Qwen3 may return reasoning separately from the final response.
        answer = result.get("response", "").strip()

        if not answer:
            return "I don't have enough information to answer that."

        return answer

    except requests.exceptions.ConnectionError:
        return "Ollama is not available. Please make sure Ollama is running."

    except requests.exceptions.Timeout:
        return "The AI response timed out. Please try again."

    except requests.exceptions.RequestException:
        return "Unable to generate an answer right now."

def answer_question(question):
    """
    Receive a question and retrieve relevant clinic information.
    """

    if not question or not question.strip():
        return {
            "answer": "Please enter a question.",
            "sources": []
        }

    print("User question:", question)

    # Ask ChromaDB for the most relevant chunks.
    try:
        results = retrieve(question)
    except Exception:
        return {
            "answer": "I’m unable to access the clinic information right now.",
            "sources": []
        }

    # Get the retrieved documents.
    documents = results["documents"][0]

    metadatas = results["metadatas"][0]

    context = build_context(documents)

    prompt = build_prompt(question, context)

    answer = ask_ollama(prompt)

    sources = [metadata["source"] for metadata in metadatas]

    return {
        "answer": answer,
        "sources": sources
    }

    return answer

    print("\nPrompt:")
    print(prompt)

    # Temporary answer.
    # Ollama will be connected in a later step.
    return "Retrieval completed."


if __name__ == "__main__":

    question = "What are the clinic hours?"

    result = answer_question(question)

    print("\nAnswer:")
    print(result["answer"])

    print("\nSources:")
    for source in result["sources"]:
        print("-", source)