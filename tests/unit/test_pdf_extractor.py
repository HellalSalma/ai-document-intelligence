import pymupdf
import pytest

from app.core.exceptions import (
    CorruptedPDFError,
    NoExtractableTextError,
    PasswordProtectedPDFError,
)
from app.services.pdf_extractor import extract_pdf


def test_extract_valid_pdf(pdf_bytes):
    result = extract_pdf(pdf_bytes)

    assert result["page_count"] == 1
    assert result["total_characters"] > 0
    assert len(result["pages"]) == 1

    page = result["pages"][0]

    assert page["page_number"] == 1
    assert "500 EUR" in page["text"]
    assert page["character_count"] == len(page["text"])


def test_extract_multiple_pages(pdf_factory):
    pdf = pdf_factory(
        pages=[
            "First page",
            "Second page",
            "Third page",
        ]
    )

    result = extract_pdf(pdf)

    assert result["page_count"] == 3

    assert [page["page_number"] for page in result["pages"]] == [1, 2, 3]

    assert "Second page" in result["pages"][1]["text"]

    assert result["total_characters"] == sum(
        page["character_count"] for page in result["pages"]
    )


def test_first_page_without_text(pdf_factory):
    pdf = pdf_factory(
        pages=["", "Invoice total: 500 EUR"],
    )

    result = extract_pdf(pdf)

    assert result["page_count"] == 2
    assert result["pages"][0]["text"].strip() == ""
    assert "500 EUR" in result["pages"][1]["text"]


def test_pdf_metadata():
    with pymupdf.open() as document:
        page = document.new_page()
        page.insert_text((72, 72), "Test document")

        document.set_metadata(
            {
                "title": "Test invoice",
                "author": "ABC Technologies",
            }
        )

        pdf = document.tobytes()

    result = extract_pdf(pdf)

    assert result["metadata"]["title"] == "Test invoice"
    assert result["metadata"]["author"] == "ABC Technologies"


def test_missing_metadata(pdf_bytes):
    result = extract_pdf(pdf_bytes)

    assert result["metadata"]["title"] == "N/A"
    assert result["metadata"]["author"] == "N/A"


def test_corrupted_pdf():
    with pytest.raises(CorruptedPDFError):
        extract_pdf(b"%PDF-1.7\nInvalid PDF content.")


def test_pdf_without_text(pdf_factory):
    pdf = pdf_factory()

    with pytest.raises(NoExtractableTextError):
        extract_pdf(pdf)


def test_password_protected_pdf():
    with pymupdf.open() as document:
        page = document.new_page()
        page.insert_text((72, 72), "Protected content")

        pdf = document.tobytes(
            encryption=pymupdf.PDF_ENCRYPT_AES_256,
            owner_pw="owner-password",
            user_pw="user-password",
        )

    with pytest.raises(PasswordProtectedPDFError):
        extract_pdf(pdf)
