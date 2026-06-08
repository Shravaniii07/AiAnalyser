from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
import agent
import memory
import rag
import flashcards as flashcard_store
import document_parser

app = FastAPI(title="AI Study Agent")


class AgentRequest(BaseModel):
    session_id: str
    message: str

class DocData(BaseModel):
    documents: list[str]


@app.post("/agent")
def agent_chat(data: AgentRequest):
    if not data.session_id or not data.message:
        raise HTTPException(status_code=400, detail="session_id and message are required.")
    try:
        response = agent.run_agent(session_id=data.session_id, user_message=data.message)
        return {"response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/upload_document")
async def upload_document(file: UploadFile = File(...), session_id: str = Form(...)):
    try:
        file_bytes = await file.read()
        text = document_parser.extract_text(file.filename, file_bytes)

        if not text.strip():
            raise HTTPException(status_code=400, detail="No text could be extracted from this file.")

        chunks = document_parser.chunk_text(text)
        rag.add_documents(chunks)

        system_msg = (
            f"A document named '{file.filename}' has been uploaded and stored in the knowledge base "
            f"({len(chunks)} sections). When the user asks anything about this document, "
            f"always use the search_knowledge_base tool first to retrieve its content before answering."
        )
        memory.append_message(session_id, "user", f"[System] {system_msg}")
        memory.append_message(session_id, "assistant", f"Got it. I have stored '{file.filename}' and will search it when you ask questions about it.")

        return {
            "message": f"Document '{file.filename}' processed successfully.",
            "chunks_added": len(chunks),
            "preview": text[:300] + "..." if len(text) > 300 else text,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/flashcards/{session_id}")
def get_flashcards(session_id: str):
    cards = flashcard_store.get_flashcards(session_id)
    return {"flashcards": cards, "count": len(cards)}


@app.delete("/flashcards/{session_id}")
def clear_flashcards(session_id: str):
    flashcard_store.clear_flashcards(session_id)
    return {"message": "Flashcards cleared."}


@app.get("/history/{session_id}")
def get_history(session_id: str):
    return {"history": memory.get_history(session_id)}


@app.post("/clear_session/{session_id}")
def clear_session(session_id: str):
    memory.clear_session(session_id)
    return {"message": f"Session cleared."}


@app.post("/add_documents")
def add_documents(data: DocData):
    rag.add_documents(data.documents)
    return {"message": f"Added {len(data.documents)} document(s)."}


@app.post("/clear_documents")
def clear_documents():
    rag.clear_knowledge()
    return {"message": "Knowledge base cleared."}


@app.get("/status")
def status():
    return {
        "status": "online",
        "docs_count": rag.collection.count(),
        "active_sessions": len(memory.list_sessions()),
    }
