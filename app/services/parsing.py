from io import BytesIO

from pypdf import PdfReader


def extract_text(data: bytes, content_type: str, filename: str) -> str:
    lowered = filename.lower()
    if content_type == "application/pdf" or lowered.endswith(".pdf"):
        reader = PdfReader(BytesIO(data))
        return "\n".join((page.extract_text() or "") for page in reader.pages)

    if content_type.startswith("text/") or lowered.endswith((".txt", ".md")):
        return data.decode("utf-8", errors="ignore")

    raise ValueError("Unsupported file type. Upload PDF, TXT, or Markdown.")
