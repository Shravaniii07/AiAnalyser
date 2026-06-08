import os
import fitz  # PyMuPDF
from docx import Document
from PIL import Image
import pytesseract


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extracts text from a PDF.
    - If the page has real text, uses that directly.
    - If the page is scanned/image-based, renders it and runs OCR.
    """
    text = []
    with fitz.open(stream=file_bytes, filetype="pdf") as doc:
        for page in doc:
            page_text = page.get_text().strip()
            if len(page_text) > 50:  # Real text found
                text.append(page_text)
            else:
                # Scanned page — render to image and OCR
                pix = page.get_pixmap(dpi=200)
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                ocr_text = pytesseract.image_to_string(img).strip()
                if ocr_text:
                    text.append(ocr_text)
    return "\n".join(text).strip()


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extracts all text from a Word (.docx) file."""
    import io
    doc = Document(io.BytesIO(file_bytes))
    return "\n".join([para.text for para in doc.paragraphs if para.text.strip()])


def extract_text_from_image(file_bytes: bytes) -> str:
    """Extracts text from an image using OCR (pytesseract)."""
    import io
    image = Image.open(io.BytesIO(file_bytes))
    return pytesseract.image_to_string(image).strip()


def extract_text_from_txt(file_bytes: bytes) -> str:
    """Decodes plain text file."""
    return file_bytes.decode("utf-8", errors="ignore").strip()


def extract_text(filename: str, file_bytes: bytes) -> str:
    """
    Auto-detects file type by extension and extracts text.
    Supports: .pdf, .docx, .txt, .png, .jpg, .jpeg
    """
    ext = os.path.splitext(filename.lower())[1]

    if ext == ".pdf":
        return extract_text_from_pdf(file_bytes)
    elif ext == ".docx":
        return extract_text_from_docx(file_bytes)
    elif ext == ".txt":
        return extract_text_from_txt(file_bytes)
    elif ext in [".png", ".jpg", ".jpeg", ".webp"]:
        return extract_text_from_image(file_bytes)
    else:
        raise ValueError(f"Unsupported file type: {ext}. Supported: pdf, docx, txt, png, jpg, jpeg")


def chunk_text(text: str, chunk_size: int = 500) -> list[str]:
    """
    Splits large text into smaller chunks for better vector search.
    Each chunk is ~500 characters with overlap at sentence boundaries.
    """
    words = text.split()
    chunks = []
    current_chunk = []
    current_len = 0

    for word in words:
        current_chunk.append(word)
        current_len += len(word) + 1
        if current_len >= chunk_size:
            chunks.append(" ".join(current_chunk))
            # Keep last 20 words for overlap/context continuity
            current_chunk = current_chunk[-20:]
            current_len = sum(len(w) + 1 for w in current_chunk)

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return [c for c in chunks if len(c.strip()) > 20]
