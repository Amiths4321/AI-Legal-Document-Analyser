# legal_parser.py
import fitz
from pathlib import Path


def extract_from_pdf(pdf_bytes: bytes) -> str:
    """Extract text from PDF contract."""
    doc   = fitz.open(stream=pdf_bytes, filetype="pdf")
    pages = []
    for page in doc:
        text = page.get_text().strip()
        if text:
            pages.append(text)
    doc.close()
    return "\n\n".join(pages)


def extract_from_docx(docx_bytes: bytes) -> str:
    """Extract text from Word contract."""
    import io
    from docx import Document
    doc  = Document(io.BytesIO(docx_bytes))
    text = "\n".join(
        para.text for para in doc.paragraphs if para.text.strip()
    )
    return text


def extract_contract_text(file_bytes: bytes, filename: str) -> str:
    """Auto-detect file type and extract text."""
    ext = Path(filename).suffix.lower()
    if ext == ".pdf":
        return extract_from_pdf(file_bytes)
    elif ext in (".docx", ".doc"):
        return extract_from_docx(file_bytes)
    else:
        # Try plain text
        return file_bytes.decode("utf-8", errors="replace")


def split_into_chunks(text: str, chunk_size: int = 2000) -> list[str]:
    """Split long contracts into overlapping chunks for analysis."""
    words  = text.split()
    chunks = []
    step   = chunk_size - 200   # 200 word overlap

    for i in range(0, len(words), step):
        chunk = " ".join(words[i:i + chunk_size])
        if chunk.strip():
            chunks.append(chunk)

    return chunks