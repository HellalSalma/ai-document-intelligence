import pymupdf

from app.core.exceptions import (
    CorruptedPDFError,
    EmptyPDFError,
    NoExtractableTextError,
    PasswordProtectedPDFError,
)


def extract_pdf(pdf_bytes: bytes) -> dict:
    pages = []
    total_characters = 0
    try:
        with pymupdf.open(stream=pdf_bytes, filetype="pdf") as doc:
            if doc.needs_pass:
                raise PasswordProtectedPDFError(
                    "The PDF file is password-protected and cannot be processed."
                )
            if doc.page_count == 0:
                raise EmptyPDFError("The PDF contains no pages.")

            raw_metadata = doc.metadata or {}

            metadata = {
                "title": raw_metadata.get("title") or "N/A",
                "author": raw_metadata.get("author") or "N/A",
            }

            for page in doc:
                text = page.get_text("text")
                character_count = len(text)
                total_characters += character_count
                pages.append(
                    {
                        "page_number": page.number + 1,
                        "character_count": character_count,
                        "text": text,
                    }
                )
            if not any(page["text"].strip() for page in pages):
                raise NoExtractableTextError("No extractable text found in the PDF.")
            return {
                "page_count": doc.page_count,
                "metadata": metadata,
                "pages": pages,
                "total_characters": total_characters,
            }
    except pymupdf.FileDataError as exc:
        raise CorruptedPDFError("Invalid or corrupted PDF file.") from exc
