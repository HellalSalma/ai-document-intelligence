class PDFExtractionError(Exception):
    """Base exception for PDF extraction errors."""


class CorruptedPDFError(PDFExtractionError):
    """Raised when a PDF file cannot be parsed."""


class PasswordProtectedPDFError(PDFExtractionError):
    """Raised when a PDF file is password-protected and cannot be processed."""


class NoExtractableTextError(PDFExtractionError):
    """Raised when a PDF file contains no extractable text."""


class EmptyPDFError(PDFExtractionError):
    """Raised when a PDF file contains no pages."""


class TokenLimitExceededError(ValueError):
    """Raised when the estimated input exceeds the token budget."""
