from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

DocumentType = Literal[
    "invoice",
    "contract",
    "resume",
    "receipt",
    "report",
    "other",
]


class FinancialAmount(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    amount: float = Field(
        description="The monetary amount explicitly stated in the document."
    )

    currency: str | None = Field(
        description="The currency of the monetary amount, or null if unknown."
    )

    description: str | None = Field(
        description="The purpose or context of the monetary amount, or null if unknown."
    )


class Entities(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    persons: list[str] = Field(
        description="Names of individuals explicitly mentioned in the document. Return an empty list if none are found."
    )

    organizations: list[str] = Field(
        description="Names of organizations explicitly mentioned in the document. Return an empty list if none are found."
    )


class DocumentAnalysis(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    document_type: DocumentType = Field(
        description=(
            "Classify the document according to its primary purpose. "
            "Invoice: a request for payment for goods or services. "
            "Receipt: confirmation or proof of a completed payment, "
            "including payment confirmations and transaction receipts. "
            "Contract: an agreement defining obligations between parties. "
            "Resume: a person's professional or academic background. "
            "Report: a document presenting findings, results, or performance. "
            "Other: a document that does not match any of these categories."
        )
    )
    summary: str | None = Field(
        description="A concise and factual summary of the document's main content, or null if a meaningful summary cannot be produced."
    )

    key_points: list[str] = Field(
        description="The most important facts and information extracted from the document. Avoid redundant or unsupported information."
    )

    entities: Entities = Field(
        description="Individuals and organizations explicitly identified in the document."
    )

    dates: list[str] = Field(
        description="Relevant dates explicitly mentioned in the document. Normalize unambiguous dates to YYYY-MM-DD. Return an empty list if none are found."
    )

    financial_amounts: list[FinancialAmount] = Field(
        description="Monetary amounts explicitly mentioned in the document, including their currencies and context. Return an empty list if none are found."
    )
