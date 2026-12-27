![CI](https://github.com/HellalSalma/ai-document-intelligence/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED)
![Coverage](https://img.shields.io/badge/Coverage-%E2%89%A585%25-brightgreen)
![Version](https://img.shields.io/badge/Version-0.1.0-blue)

# AI Document Intelligence

An AI-powered document processing API that extracts text
from PDF files and transforms unstructured document content
into validated, structured information using Large Language
Models (LLMs).

The project demonstrates the engineering practices required
to build a reliable LLM-powered backend, including structured
outputs, token budgeting, cost estimation, error handling,
automated testing, and containerized deployment.

## Features

- PDF upload and file validation
- Multi-page PDF text extraction
- Zero-shot document classification
- Structured information extraction using LLMs
- Document summarization
- Named entity extraction
- Date and financial amount extraction
- Input token budgeting
- Token usage and estimated cost tracking
- LLM request latency measurement
- Centralized error handling
- Prompt injection mitigation through instruction design
- Automated unit and integration testing
- Branch coverage enforcement
- Continuous integration with GitHub Actions
- Containerized execution with Docker and Docker Compose

## Demonstration

The repository includes six synthetic PDF documents
covering all supported document categories.

All demonstration documents contain fictional data.

| Document type | Sample PDF | Analysis result |
|---|---|---|
| Invoice | [PDF](docs/demo/documents/invoice.pdf) | [JSON](docs/demo/results/invoice.json) |
| Contract | [PDF](docs/demo/documents/contract.pdf) | [JSON](docs/demo/results/contract.json) |
| Resume | [PDF](docs/demo/documents/resume.pdf) | [JSON](docs/demo/results/resume.json) |
| Receipt | [PDF](docs/demo/documents/receipt.pdf) | [JSON](docs/demo/results/receipt.json) |
| Report | [PDF](docs/demo/documents/report.pdf) | [JSON](docs/demo/results/report.json) |
| Other | [PDF](docs/demo/documents/other.pdf) | [JSON](docs/demo/results/other.json) |

### API Documentation

![Swagger UI](docs/demo/screenshots/swagger-ui.png)

### Structured Document Analysis

![Document Analysis](docs/demo/screenshots/document-analysis.png)

### Continuous Integration

![CI Pipeline](docs/demo/screenshots/ci-pipeline.png)

### Reproduce the Demo Documents

```bash
uv run python scripts/generate_demo_documents.py
```
## Supported Document Types

| Type | Description |
| --- | --- |
| Invoice | Requests for payment |
| Receipt | Proof of completed payment |
| Contract | Agreements between parties |
| Resume | Professional or academic background |
| Report | Findings, results, or performance |
| Other | Documents outside the supported categories |

## Technology Stack

| Component | Technology |
| --- | --- |
| Language | Python 3.12 |
| API framework | FastAPI |
| ASGI server | Uvicorn |
| LLM provider | OpenAI |
| PDF processing | PyMuPDF |
| Data validation | Pydantic |
| Configuration | Pydantic Settings |
| Tokenization | tiktoken |
| Dependency management | uv |
| Testing | pytest |
| Async testing | pytest-asyncio |
| Code coverage | pytest-cov |
| Code quality | Ruff |
| Containerization | Docker |
| Service configuration | Docker Compose |
| Continuous integration | GitHub Actions |

## Architecture

```mermaid
flowchart TD
    A[Client] --> B[FastAPI]
    B --> C[PDF Validation]
    C --> D[PyMuPDF Extraction]
    D --> E[DocumentAnalyzer]
    E --> F[Token Budget Validation]
    F --> G[Prompt Construction]
    G --> H[OpenAI API]
    H --> I[Response Validation]
    I --> J[Pydantic Structured Output]
    J --> K[Usage and Cost Metrics]
    K --> L[JSON Response]
```

The application separates HTTP routing, document processing,
LLM orchestration, configuration, and response validation.

The LLM client is initialized once during the FastAPI
application lifespan and reused across requests.

For more details, see the
[architecture documentation](docs/architecture.md).

## Getting Started

### Prerequisites

For Docker-based execution:

- Docker
- Docker Compose
- An OpenAI API key

For local development:

- Python 3.12
- uv
- An OpenAI API key

### Clone the Repository

Clone this repository and navigate to the project directory.

```bash
git clone https://github.com/HellalSalma/ai-document-intelligence
cd ai-document-intelligence
```

### Environment Configuration

Create a local environment file:

```bash
cp .env.example .env
```

Set your OpenAI API key in `.env`.

```dotenv
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-5.4-mini
```

Never commit the `.env` file or expose your API key.

### Option 1: Run with Docker

Build and start the application:

```bash
docker compose up --build -d
```

Check the service status:

```bash
docker compose ps
```

View application logs:

```bash
docker compose logs -f api
```

Stop the application:

```bash
docker compose down
```

### Option 2: Run Locally

Install dependencies:

```bash
uv sync --locked --dev
```

Start the development server:

```bash
uv run uvicorn app.main:app --reload
```

## API Documentation

Once the application is running, the interactive API
documentation is available at:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI schema: http://localhost:8000/openapi.json

### Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/` | Application welcome message |
| GET | `/health` | Application liveness check |
| GET | `/info` | Application metadata |
| POST | `/documents/upload` | Validate and extract PDF text |
| POST | `/documents/analyze` | Perform structured AI analysis |

### Extract PDF Text

```bash
curl -X POST http://localhost:8000/documents/upload \
  -F "file=@invoice.pdf;type=application/pdf"
```

This endpoint performs PDF validation and text extraction
without calling the LLM provider.

### Analyze a Document

```bash
curl -X POST http://localhost:8000/documents/analyze \
  -F "file=@invoice.pdf;type=application/pdf"
```

This endpoint performs document extraction, classification,
structured information extraction, and analysis metrics
collection.

### Example Response

The following is an illustrative response for a sample
invoice. Token usage, cost, latency, and model identifiers
depend on the actual request.

```json
{
  "document": {
    "filename": "invoice.pdf",
    "content_type": "application/pdf",
    "size_bytes": 2048,
    "page_count": 1,
    "total_characters": 120
  },
  "analysis": {
    "document_type": "invoice",
    "summary": "Invoice issued by ABC Technologies.",
    "key_points": [
      "Total amount due: 500 EUR"
    ],
    "entities": {
      "persons": [],
      "organizations": [
        "ABC Technologies"
      ]
    },
    "dates": [
      "2026-12-01"
    ],
    "financial_amounts": [
      {
        "amount": 500.0,
        "currency": "EUR",
        "description": "Total due"
      }
    ]
  },
  "metrics": {
    "model": "gpt-5.4-mini",
    "estimated_input_tokens": 1100,
    "usage": {
      "input_tokens": 1200,
      "output_tokens": 250,
      "total_tokens": 1450,
      "cached_tokens": 0,
      "reasoning_tokens": 0
    },
    "estimated_cost_usd": 0.002025,
    "latency_ms": 1500.0
  }
}
```

## Configuration

| Variable | Default | Description |
| --- | --- | --- |
| OPENAI_API_KEY | Required | Provider API key |
| OPENAI_MODEL | gpt-5.4-mini | LLM identifier |
| OPENAI_MAX_INPUT_TOKENS | 20000 | Estimated input token budget |
| OPENAI_MAX_OUTPUT_TOKENS | 1500 | Maximum output token budget |
| OPENAI_TIMEOUT | 30.0 | SDK timeout in seconds |
| OPENAI_MAX_RETRIES | 2 | SDK retry limit |
| LLM_REQUEST_TIMEOUT | 60.0 | Application-level LLM request deadline |

## Error Handling

The API maps document processing and LLM failures to
appropriate HTTP status codes.

| Status | Description |
| --- | --- |
| 400 | Empty or invalid upload |
| 413 | File size or token budget exceeded |
| 415 | Unsupported file type |
| 422 | Extraction failure, validation error, or LLM refusal |
| 500 | Internal service or provider configuration error |
| 502 | Invalid or failed provider response |
| 503 | Provider unavailable or rate limited |
| 504 | LLM request timeout |

## Testing

The project includes automated unit and integration tests.

External LLM requests are mocked in the default test suite.
PDF test fixtures are generated dynamically in memory.

Run all automated tests:

```bash
uv run pytest -v
```

Run unit tests:

```bash
uv run pytest tests/unit -v
```

Run integration tests:

```bash
uv run pytest tests/integration -v
```

Generate coverage reports:

```bash
uv run pytest \
  --cov=app \
  --cov-report=term-missing \
  --cov-report=html \
  --cov-report=xml
```

The project enforces a minimum combined statement and
branch coverage threshold of 85%.

The HTML coverage report is generated in `htmlcov/`.

Automated software tests verify application behavior.
They do not guarantee the factual accuracy of LLM responses.

## Code Quality

Run Ruff linting:

```bash
uv run ruff check app tests
```

Check code formatting:

```bash
uv run ruff format --check app tests
```

## Continuous Integration

GitHub Actions automatically runs:

- Dependency installation
- Ruff linting
- Formatting checks
- Unit and integration tests
- Coverage threshold validation
- Coverage report generation

The automated test pipeline does not require a real
OpenAI API key.

## Security and Privacy

The application implements several defensive measures:

- File extension and MIME type validation
- PDF signature verification
- Maximum upload size of 10 MiB
- Input and output token budgets
- Explicit treatment of document content as untrusted data
- Structured response validation
- Request timeouts and retry limits
- Sensitive configuration handling with SecretStr
- Sanitized provider error messages
- Restricted application logging
- Runtime secret injection
- Non-root container execution
- Read-only container filesystem with temporary storage

Document text is transmitted to the configured external
LLM provider for analysis.

The application does not intentionally persist uploaded
documents in a database or permanent document store.

Provider-side data handling remains subject to the
provider's policies and account configuration.

These controls reduce risk but do not constitute a
comprehensive security guarantee.

## Project Structure

```text
ai-document-intelligence/
├── .github/workflows/
├── app/
│   ├── api/
│   │   └── routes/
│   ├── clients/
│   ├── core/
│   ├── prompts/
│   ├── schemas/
│   ├── services/
│   └── main.py
├── docs/
│   └── architecture.md
├── tests/
│   ├── unit/
│   ├── integration/
│   └── conftest.py
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── .env.example
├── pyproject.toml
├── uv.lock
└── README.md
```

## Design Decisions

### Structured Outputs

Pydantic schemas define the expected response structure.
This improves integration reliability and reduces the need
for manual parsing of free-form LLM responses.

### Single-Request Document Analysis

Document classification and information extraction are
combined into a single structured LLM request.

This reduces unnecessary provider requests compared with
separate classification and extraction calls.

### Token Budgeting

Documents exceeding the configured estimated token budget
are rejected rather than silently truncated.

### Cost Observability

Provider token usage is used to calculate estimated request
costs from a locally maintained pricing table.

These estimates are not authoritative billing records.

### Dependency Injection

FastAPI dependencies separate application services from
HTTP routing and support isolated integration testing.

### Containerization

A multi-stage Docker build separates dependency installation
from runtime execution.

The runtime image excludes development dependencies and
runs the application as a non-root user.

## Current Limitations

- Text-based PDF documents only; OCR is not implemented.
- No persistent document storage or database.
- No user authentication or application-level rate limiting.
- PDF extraction is synchronous.
- The upload size limit is checked after multipart parsing.
- No advanced table or layout reconstruction.
- No formal LLM accuracy evaluation dataset.
- Cost estimates rely on a static pricing table.
- Prompt injection mitigation is not a complete defense.
- The health endpoint does not verify provider availability.
- Public production deployment requires additional controls.

## Roadmap

Potential future improvements include:

- OCR for scanned documents
- Layout-aware document parsing
- Asynchronous background processing
- Authentication and request quotas
- Structured logging and distributed tracing
- LLM evaluation datasets
- Provider abstraction
- Retrieval-Augmented Generation integration

## Dependency Licensing

This project uses third-party open-source dependencies.

PyMuPDF is available under AGPL and commercial licensing
terms. Review the applicable licensing requirements before
redistributing or commercially deploying this application.

## Project Status

This project is an AI engineering portfolio MVP focused on
document processing, reliable LLM integration, software
testing, and deployment fundamentals.
