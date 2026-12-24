from io import BytesIO

import pytest
from fastapi import HTTPException, UploadFile
from starlette.datastructures import Headers

from app.services.validation import (
    MAX_FILE_SIZE,
    validate_pdf,
)


def create_upload(
    content: bytes,
    filename: str | None = "invoice.pdf",
    content_type: str = "application/pdf",
) -> UploadFile:
    return UploadFile(
        file=BytesIO(content),
        filename=filename,
        size=len(content),
        headers=Headers({"content-type": content_type}),
    )


async def test_valid_pdf(pdf_bytes):
    file = create_upload(pdf_bytes)

    try:
        await validate_pdf(file)

        assert await file.read(5) == b"%PDF-"

    finally:
        await file.close()


async def test_uppercase_extension(pdf_bytes):
    file = create_upload(
        pdf_bytes,
        filename="INVOICE.PDF",
    )

    try:
        await validate_pdf(file)

    finally:
        await file.close()


@pytest.mark.parametrize(
    "filename,content_type,content,expected_status",
    [
        (
            "document.txt",
            "text/plain",
            b"Hello",
            415,
        ),
        (
            "document.pdf",
            "text/plain",
            b"%PDF-1.7",
            415,
        ),
        (
            None,
            "application/pdf",
            b"%PDF-1.7",
            415,
        ),
        (
            "document.pdf",
            "application/pdf",
            b"",
            400,
        ),
        (
            "document.pdf",
            "application/pdf",
            b"Invalid signature",
            415,
        ),
    ],
)
async def test_invalid_upload(
    filename,
    content_type,
    content,
    expected_status,
):
    file = create_upload(
        content=content,
        filename=filename,
        content_type=content_type,
    )

    try:
        with pytest.raises(HTTPException) as exc_info:
            await validate_pdf(file)

        assert exc_info.value.status_code == expected_status

    finally:
        await file.close()


async def test_unknown_file_size(pdf_bytes):
    file = create_upload(pdf_bytes)
    file.size = None

    try:
        with pytest.raises(HTTPException) as exc_info:
            await validate_pdf(file)

        assert exc_info.value.status_code == 400

    finally:
        await file.close()


async def test_file_too_large():
    file = create_upload(
        b"%PDF-" + b"x" * MAX_FILE_SIZE,
    )

    try:
        with pytest.raises(HTTPException) as exc_info:
            await validate_pdf(file)

        assert exc_info.value.status_code == 413

    finally:
        await file.close()


async def test_exact_size_limit():
    content = b"%PDF-" + b"x" * (MAX_FILE_SIZE - 5)
    file = create_upload(content)

    try:
        await validate_pdf(file)

    finally:
        await file.close()
