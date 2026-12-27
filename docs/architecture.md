
# System Architecture

## 1. Overview

AI Document Intelligence is a modular backend application
designed to convert unstructured PDF content into validated
structured information using a Large Language Model.

The system exposes a synchronous HTTP request-response
interface with asynchronous LLM provider communication.

## 2. High-Level Architecture

```mermaid
flowchart LR
    Client[HTTP Client] --> API[FastAPI Routes]
    API --> Validation[File Validation]
    Validation --> Extraction[PDF Extraction]
    Extraction --> Analyzer[DocumentAnalyzer]
    Analyzer --> Tokens[Token Counter]
    Analyzer --> Prompts[Prompt Builder]
    Analyzer --> Provider[OpenAI Client]
    Provider --> OpenAI[External OpenAI API]
    Analyzer --> Schemas[Pydantic Schemas]
    Analyzer --> Cost[Cost Calculator]
    Schemas --> API
    Cost --> Analyzer
```

## 3. Application Layers

### API Layer

Responsibilities:

- HTTP request handling
- Multipart file uploads
- Dependency injection
- Response serialization
- Exception-to-HTTP status mapping

Main components:

- `app/main.py`
- `app/api/routes/documents.py`
- `app/api/dependencies.py`
- `app/api/exception_handlers.py`

### Service Layer

Responsibilities:

- PDF validation
- Text extraction
- LLM orchestration
- Token counting
- Cost calculation

Main components:

- `app/services/validation.py`
- `app/services/pdf_extractor.py`
- `app/services/document_analyzer.py`
- `app/services/token_counter.py`
- `app/services/cost_calculator.py`

### Provider Integration Layer

Responsibilities:

- OpenAI client initialization
- SDK error translation
- Request timeout management
- LLM response status validation

Main components:

- `app/clients/openai_client.py`
- `app/clients/error_handler.py`
- `app/clients/response_validator.py`

### Schema Layer

Responsibilities:

- Structured output definitions
- Strict data validation
- Token usage consistency validation
- Public API response contracts

### Configuration Layer

Responsibilities:

- Environment variable loading
- Secret handling
- Application settings
- Logging configuration

## 4. Document Analysis Sequence

```mermaid
sequenceDiagram
    participant C as Client
    participant A as FastAPI
    participant P as PDF Extractor
    participant D as DocumentAnalyzer
    participant L as OpenAI API

    C->>A: POST /documents/analyze
    A->>A: Validate uploaded file
    A->>P: Extract PDF text
    P-->>A: Pages and metadata
    A->>D: Analyze document text
    D->>D: Validate token budget
    D->>D: Build instructions and schema
    D->>L: Structured analysis request
    L-->>D: Structured response and usage
    D->>D: Validate response
    D->>D: Calculate cost and latency
    D-->>A: Analysis and metrics
    A-->>C: Validated JSON response
```

## 5. LLM Integration Strategy

The application uses a single structured analysis request
to classify the document and extract relevant information.

Document content is passed separately from application
instructions.

The expected output is defined using Pydantic schemas.

Structured output validation improves format reliability,
but does not guarantee factual correctness.

## 6. Token and Cost Management

Estimated input token usage includes:

- Document text
- Analysis instructions
- Structured output schema

The application rejects inputs exceeding the configured
budget before sending an analysis request.

Actual token usage is collected from the provider response
when available.

Estimated cost is calculated using:

```text
uncached_input = input_tokens - cached_tokens

cost =
    uncached_input * input_price
    + cached_tokens * cached_input_price
    + output_tokens * output_price
```

Prices are normalized to their per-token equivalent.

Reasoning tokens are already included in output token
usage and must not be billed twice.

## 7. Reliability

The provider integration layer translates SDK exceptions
into application-specific exceptions.

The system handles:

- Connection failures
- Request timeouts
- Rate limits
- Authentication failures
- Provider errors
- Incomplete responses
- Model refusals
- Invalid structured outputs

The OpenAI SDK retry configuration handles eligible
transient errors.

An application-level timeout bounds the asynchronous
provider request, including retry attempts.

Cancellation does not guarantee that the provider stops
processing or billing the request.

## 8. Security Model

Uploaded documents are treated as untrusted input.

Defensive measures include file validation, token budgets,
structured output validation, prompt-level security
instructions, and sanitized error handling.

The application does not provide complete isolation from
malicious documents or prompt injection attacks.

The container runs as a non-root user and receives secrets
through runtime environment variables.

Public deployment requires additional authentication,
authorization, rate limiting, request size enforcement,
network security, and monitoring.

## 9. Testing Strategy

### Unit Tests

Validate isolated functions and services, including token
counting, cost calculation, schema validation, PDF
processing, and LLM error translation.

### Integration Tests

Validate HTTP endpoints, dependency injection, application
lifespan, document extraction, and the complete analysis
pipeline with a mocked external provider.

### Manual End-to-End Tests

Validate actual provider communication using sample
documents and a real API key.

The default automated test suite does not call OpenAI.

### LLM Evaluation

Formal extraction accuracy, hallucination measurement,
and prompt robustness evaluation remain future work.

## 10. Deployment Architecture

```mermaid
flowchart LR
    Client[Local Client] --> Port[Local Port 8000]

    subgraph Docker
        API[FastAPI and Uvicorn]
        Services[Document Processing Services]
        API --> Services
    end

    Port --> API
    Config[Runtime Environment] --> API
    Services --> Provider[OpenAI API]
```

The Docker image contains Python, application dependencies,
tokenizer data, and application source code.

Development dependencies are excluded from the runtime
image.

Docker Compose manages service configuration and local
port publication.

## 11. Architectural Trade-offs

| Decision | Benefit | Limitation |
| --- | --- | --- |
| Single LLM request | Lower request overhead | Less independent control over extraction stages |
| Structured outputs | Predictable response format | Does not guarantee factual accuracy |
| Synchronous PDF extraction | Simple implementation | Can block the event loop |
| Reject oversized inputs | Prevents silent truncation | Limits large document processing |
| External LLM provider | No local GPU requirement | External cost and availability dependency |
| Static pricing table | Simple cost estimation | Requires manual pricing updates |
| No persistent storage | Reduced infrastructure complexity | No document history |
| Single Uvicorn worker | Simple runtime configuration | Limited process-level parallelism |

## 12. Future Evolution

The architecture can be extended with:

- OCR and layout-aware parsing
- Background processing workers
- Persistent document storage
- Authentication and authorization
- Request quotas and rate limiting
- Distributed tracing and monitoring
- Provider abstraction
- Retrieval-Augmented Generation
- Automated LLM evaluation
