from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.core.exceptions import PDFExtractionError
from app.services.pdf_extractor import extract_pdf
from app.services.validation import validate_pdf

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    await validate_pdf(file)
    pdf_bytes = await file.read()
    try:
        extraction = extract_pdf(pdf_bytes)
    except PDFExtractionError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc),
        ) from exc
    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size": file.size,
        "extraction": extraction,
    }
