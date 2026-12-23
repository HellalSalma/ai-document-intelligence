from typing import Annotated

from fastapi import APIRouter, Depends, File, UploadFile

from app.api.dependencies import get_document_analyzer
from app.schemas.document_response import (
    DocumentAnalyzeResponse,
    DocumentMetadata,
    ErrorResponse,
)
from app.services.document_analyzer import DocumentAnalyzer
from app.services.pdf_extractor import extract_pdf
from app.services.validation import validate_pdf

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)


UPLOAD_ERROR_RESPONSES = {
    400: {
        "model": ErrorResponse,
        "description": "Empty or invalid file.",
    },
    413: {
        "model": ErrorResponse,
        "description": "File exceeds the allowed size.",
    },
    415: {
        "model": ErrorResponse,
        "description": "Unsupported file type.",
    },
    422: {
        "model": ErrorResponse,
        "description": "PDF extraction or request validation failed.",
    },
}


ANALYSIS_ERROR_RESPONSES = {
    **UPLOAD_ERROR_RESPONSES,
    413: {
        "model": ErrorResponse,
        "description": "File size or token budget exceeded.",
    },
    422: {
        "model": ErrorResponse,
        "description": "Extraction failed, request invalid, or model refusal.",
    },
    500: {
        "model": ErrorResponse,
        "description": "Internal service error.",
    },
    502: {
        "model": ErrorResponse,
        "description": "Invalid or failed LLM response.",
    },
    503: {
        "model": ErrorResponse,
        "description": "LLM provider unavailable.",
    },
    504: {
        "model": ErrorResponse,
        "description": "LLM request timed out.",
    },
}


async def extract_uploaded_pdf(file: UploadFile) -> dict:
    try:
        await validate_pdf(file)

        pdf_bytes = await file.read()

        return extract_pdf(pdf_bytes)

    finally:
        await file.close()


@router.post(
    "/upload",
    summary="Upload and extract a PDF document",
    responses=UPLOAD_ERROR_RESPONSES,
)
async def upload_document(
    file: Annotated[UploadFile, File()],
) -> dict:
    extraction = await extract_uploaded_pdf(file)

    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size": file.size,
        "extraction": extraction,
    }


@router.post(
    "/analyze",
    response_model=DocumentAnalyzeResponse,
    summary="Analyze a PDF document using AI",
    responses=ANALYSIS_ERROR_RESPONSES,
)
async def analyze_document(
    file: Annotated[UploadFile, File()],
    analyzer: Annotated[
        DocumentAnalyzer,
        Depends(get_document_analyzer),
    ],
) -> DocumentAnalyzeResponse:
    extraction = await extract_uploaded_pdf(file)

    document_text = "\n\n".join(page["text"] for page in extraction["pages"])

    result = await analyzer.analyze_document(document_text)

    metadata = DocumentMetadata(
        filename=file.filename,
        content_type=file.content_type,
        size_bytes=file.size,
        page_count=extraction["page_count"],
        total_characters=extraction["total_characters"],
    )

    return DocumentAnalyzeResponse(
        document=metadata,
        analysis=result.analysis,
        metrics=result.metrics,
    )
