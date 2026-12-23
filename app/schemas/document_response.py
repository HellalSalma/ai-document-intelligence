from pydantic import BaseModel, ConfigDict, Field

from app.schemas.analysis_metrics import AnalysisMetrics
from app.schemas.document_analysis import DocumentAnalysis


class DocumentMetadata(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
    )

    filename: str
    content_type: str
    size_bytes: int = Field(gt=0)
    page_count: int = Field(gt=0)
    total_characters: int = Field(gt=0)


class DocumentAnalyzeResponse(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
    )

    document: DocumentMetadata
    analysis: DocumentAnalysis
    metrics: AnalysisMetrics


class ErrorResponse(BaseModel):
    detail: str
