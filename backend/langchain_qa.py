"""
EMMA-Lite - Phase 9
LangChain RAG QA Pipeline

Flow:
Question
    ↓
ChromaDB Retriever
    ↓
LangChain Prompt
    ↓
Ollama qwen2.5:3b
    ↓
Answer + Sources
"""

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate


# ---------------------------------------------------------
# 1. Embedding model
# ---------------------------------------------------------

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# ---------------------------------------------------------
# 2. Connect to existing ChromaDB
# ---------------------------------------------------------

vectorstore = Chroma(
    collection_name="emma_knowledge",
    embedding_function=embeddings,
    persist_directory="data/chroma"
)


# ---------------------------------------------------------
# 3. Create retriever
# ---------------------------------------------------------

retriever = vectorstore.as_retriever(
    search_kwargs={"k": 2}
)


# ---------------------------------------------------------
# 4. Prompt template
# ---------------------------------------------------------

prompt_template = """
/no_think

You are EMMA, a clinic information assistant.

Answer the user's question using only the provided context.

Return only the final answer.
Do not show reasoning, analysis, or intermediate steps.

When referring to the user, always use "you", not "I".

If the answer is not present in the context, say:
"I don't have enough information to answer that."

Context:
{context}

Question:
{question}

Answer:
"""


prompt = PromptTemplate(
    template=prompt_template,
    input_variables=["context", "question"]
)


# ---------------------------------------------------------
# 5. Local Ollama model
# ---------------------------------------------------------

llm = OllamaLLM(
    model="qwen2.5:3b",
    temperature=0.1,
    num_predict=150
)


# ---------------------------------------------------------
# 6. Ask question
# ---------------------------------------------------------

def answer_question(question):

    if not question or not question.strip():
        return {
            "answer": "Please enter a question.",
            "sources": []
        }

    print("User question:", question)

    # Retrieve relevant documents
    documents = retriever.invoke(question)

    # Build context
    context = "\n\n".join(
        document.page_content
        for document in documents
    )

    # Build prompt
    final_prompt = prompt.format(
        context=context,
        question=question
    )

    # Generate answer
    answer = llm.invoke(final_prompt).strip()

    if not answer:
        answer = "I don't have enough information to answer that."

    # Get sources
    sources = []

    for document in documents:
        source = document.metadata.get("source")

        if source and source not in sources:
            sources.append(source)

    return {
        "answer": answer,
        "sources": sources
    }


# ---------------------------------------------------------
# 7. Test
# ---------------------------------------------------------

if __name__ == "__main__":

    question = "What is the clinic's phone number?"

    result = answer_question(question)

    print("\nAnswer:")
    print(result["answer"])

    print("\nSources:")

    for source in result["sources"]:
        print("-", source)