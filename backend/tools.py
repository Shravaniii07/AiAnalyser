import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import rag


def search_knowledge_base(query: str) -> str:
    result = rag.search(query)
    if not result:
        return "No relevant information found in the knowledge base for this query."
    return f"Results from knowledge base:\n{result}"


def add_to_knowledge_base(text: str) -> str:
    rag.add_documents([text])
    return f"Stored the following into the knowledge base: \"{text}\""


def generate_quiz(topic: str) -> str:
    context = rag.search(topic)
    context_section = f"Use this context if relevant:\n{context}\n\n" if context else ""
    return (
        f"{context_section}"
        f"Generate a 3-question multiple-choice quiz about: '{topic}'. "
        f"Format each question with 4 options (A, B, C, D) and provide the correct answers at the end."
    )


def analyze_text(text: str) -> str:
    context = rag.search(text)
    context_section = f"Reference context from knowledge base:\n{context}\n\n" if context else ""
    return (
        f"{context_section}"
        f"Analyze the following text. Check for factual accuracy, clarity, and completeness. "
        f"Point out any mistakes and suggest improvements:\n\n\"{text}\""
    )


def generate_flashcards(topic: str, session_id: str = "default") -> str:
    context = rag.search(topic)
    context_section = f"Use this context:\n{context}\n\n" if context else ""
    return (
        f"{context_section}"
        f"Generate 5 flashcards about '{topic}'. "
        f"Format exactly like this for each card:\n"
        f"Q: <question>\n"
        f"A: <answer>\n\n"
        f"Make questions concise and answers clear. Cover key concepts."
    )


def save_study_guide(filename: str, content: str) -> str:
    export_dir = os.path.join(os.path.dirname(__file__), "exports")
    os.makedirs(export_dir, exist_ok=True)

    if not filename.endswith(".md"):
        filename += ".md"

    file_path = os.path.join(export_dir, filename)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)

    return f"Study guide saved as 'backend/exports/{filename}'."
