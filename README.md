# AI Study Agent (AiAnalyser)

An autonomous AI-powered study assistant that helps you analyze documents, generate quizzes, create flashcards, and more.

## Tech Stack
- **Backend**: FastAPI, Google Gemini API, ChromaDB (Vector DB), Sentence Transformers (Embeddings).
- **Frontend**: Streamlit.
- **OCR**: Tesseract OCR (via `pytesseract`) and PyMuPDF for document parsing.

## Prerequisites
- Python 3.9+
- [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) installed on your system (required for OCR features).

## Installation

1. **Clone the repository**:
   ```bash
   cd AiAnalyser
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**:
   Create a `.env` file in the `backend` directory (one already exists with a key, but you can update it):
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

## How to Run

You need to run both the backend and the frontend in separate terminal windows.

### 1. Start the Backend
```bash
cd backend
uvicorn main:app --reload
```
The backend will run at `http://127.0.0.1:8000`.

### 2. Start the Frontend
```bash
cd frontend
streamlit run app.py
```
The frontend will open in your browser (usually at `http://localhost:8501`).

## Key Features
- **Intelligent Chat**: Ask questions about your study topics.
- **Document Analysis**: Upload PDFs, DOCX, or images for the AI to analyze.
- **Auto-Flashcards**: The agent automatically generates flashcards during conversation or upon request.
- **Quizzes**: Request a quiz on any topic to test your knowledge.
- **Study Guides**: Export structured notes as Markdown.
