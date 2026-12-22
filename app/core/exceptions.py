class PDFExtractionError(Exception):
    """Base exception for PDF extraction errors."""


class CorruptedPDFError(PDFExtractionError):
    """Raised when a PDF is invalid or corrupted."""


class PasswordProtectedPDFError(PDFExtractionError):
    """Raised when a PDF requires a password."""


class NoExtractableTextError(PDFExtractionError):
    """Raised when a PDF contains no extractable text."""


class EmptyPDFError(PDFExtractionError):
    """Raised when a PDF contains no pages."""


class TokenLimitExceededError(ValueError):
    """Raised when the estimated input exceeds the token budget."""


class LLMError(Exception):
    """Base exception for LLM-related errors."""


class LLMConnectionError(LLMError):
    """Raised when the LLM provider cannot be reached."""


class LLMTimeoutError(LLMError):
    """Raised when an LLM request exceeds its timeout."""


class LLMRateLimitError(LLMError):
    """Raised when the provider rejects a request due to limits."""


class LLMAuthenticationError(LLMError):
    """Raised when provider authentication or authorization fails."""


class LLMProviderError(LLMError):
    """Raised when the LLM provider returns an unexpected error."""


class LLMIncompleteResponseError(LLMError):
    """Raised when the LLM response does not complete."""


class LLMRefusalError(LLMError):
    """Raised when the model refuses to process a request."""


class LLMInvalidResponseError(LLMError):
    """Raised when the LLM response cannot be validated."""
