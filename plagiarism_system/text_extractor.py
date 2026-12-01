# text_extractor.py
import os
from PyPDF2 import PdfReader


def extract_text_from_txt(path: str) -> str:
    """Extract text from a .txt file"""
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def extract_text_from_pdf(path: str) -> str:
    """Extract text from a .pdf file"""
    reader = PdfReader(path)
    text = []

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text.append(page_text)

    return "\n".join(text)


def extract_text(path: str) -> str:
    """
    Unified extractor for txt and pdf files.
    Raises clear errors for unsupported formats.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"File does not exist: {path}")

    path = path.lower()

    if path.endswith(".txt"):
        return extract_text_from_txt(path)

    elif path.endswith(".pdf"):
        return extract_text_from_pdf(path)

    else:
        raise ValueError("Unsupported file format. Only .txt and .pdf allowed.")
