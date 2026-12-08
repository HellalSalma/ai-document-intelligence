from fastapi import APIRouter, File, UploadFile

from app.services.validation import validate_pdf

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    await validate_pdf(file)
    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size": file.size,
    }
