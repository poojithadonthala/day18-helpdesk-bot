# AI Helpdesk Bot – Secure RAG-Based HR and IT Policy Assistant

A containerized AI-powered helpdesk application built using **FastAPI, Google Gemini, Retrieval-Augmented Generation (RAG), ChromaDB and Docker**.

The application answers employee questions using company HR and IT policy documents. It retrieves relevant policy information, generates answers using an LLM, and returns the answer with source references.

The project also includes authentication, rate limiting, provider retries, timeout handling, a circuit breaker, automated tests, request logging and a GitHub Actions CI pipeline.

---

## 1. Project Overview

Employees often need quick answers to questions about leave policies, attendance, work-from-home rules and IT guidelines. Searching through lengthy policy documents manually can be time-consuming.

This project addresses that problem through a policy-grounded AI assistant.

### Main objectives

- Answer HR and IT policy questions using relevant document context.
- Retrieve information from a persistent vector database.
- Generate natural-language answers using Gemini.
- Include source references with answers.
- Protect API endpoints using token-based authentication.
- Prevent excessive requests through rate limiting.
- Handle temporary AI provider failures.
- Package the application in a reproducible Docker image.
- Automate tests and Docker builds through GitHub Actions.

### Example use case

**Question:** How many casual leave days can employees carry forward, and what is the deadline?

**Expected answer:** A maximum of 5 unused casual leave days can be carried forward until March 31 of the following year.

The answer is generated using the HR policy document and includes its source reference.

---

## 2. Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Backend API | FastAPI | Exposes application endpoints |
| Language | Python | Application implementation |
| LLM | Google Gemini | Generates policy-based answers |
| Embeddings | Gemini Embeddings | Converts text into vector representations |
| Vector database | ChromaDB | Stores and retrieves policy chunks |
| Retrieval | RAG | Finds relevant policy context |
| Validation | Pydantic | Validates request and response data |
| Reliability | Tenacity | Handles retryable provider errors |
| Security | HTTP Bearer authentication | Protects the question endpoint |
| Rate limiting | Python in-memory limiter | Controls request frequency |
| Containerization | Docker | Packages the application |
| CI/CD automation | GitHub Actions | Runs tests and builds the image |
| Testing | Pytest | Verifies application behavior |
| Logging | Python logging | Records request status and duration |

---

## 3. System Architecture

The application follows a Retrieval-Augmented Generation architecture.

```mermaid
flowchart TD
    A[Employee / API Client] --> B[FastAPI]
    B --> C[Authentication]
    C --> D[Rate Limiter]
    D --> E[Question Processing]
    E --> F[Query Embedding]
    F --> G[ChromaDB]
    G --> H[Relevant Policy Chunks]
    H --> I[Gemini LLM]
    I --> J[Generated Answer]
    J --> K[Answer + Sources]
    K --> A
```

### How the components connect

**1. Client to FastAPI**

The user submits a policy question through the `/ask` endpoint.

**2. Authentication**

The API validates the Bearer token before processing the request.

**3. Rate limiting**

The application checks whether the client has exceeded the permitted request frequency.

**4. Query embedding**

The question is converted into a vector representation using the configured Gemini embedding model.

**5. Document retrieval**

ChromaDB searches for relevant policy chunks using vector similarity or the hybrid retrieval option.

**6. Answer generation**

The retrieved context is passed to Gemini to generate a policy-grounded response.

**7. Response delivery**

The API returns the answer, source information, latency and token-usage information.

---

## 4. Repository Structure

```text
day18-helpdesk-bot/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── auth.py
│   └── rate_limit.py
│
├── src/
│   ├── config.py
│   ├── chunking_v2.py
│   ├── embeddings.py
│   ├── initialize_db.py
│   ├── retrieve_v2.py
│   ├── retrieve_hybrid.py
│   ├── generate_answer.py
│   ├── llm_retry.py
│   └── circuit_breaker.py
│
├── client/
│   └── MCP client components
│
├── server/
│   └── MCP server components
│
├── data/
│   ├── hr_policy.md
│   └── it_policy.md
│
├── tests/
│   ├── test_api_auth.py
│   ├── test_api_chaos.py
│   ├── test_circuit_breaker.py
│   ├── test_llm_retry.py
│   ├── test_rate_limit.py
│   └── other project tests
│
├── docs/
│   └── RUNBOOK.md
│
├── .github/
│   └── workflows/
│       └── eval.yml
│
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
├── requirements.txt
└── README.md
```

The ChromaDB database is created under `storage/` at runtime. It is excluded from Git and is not included in the repository.

---

## 5. Implementation Process

The project was implemented in stages.

### Stage 1 – Policy document preparation

HR and IT policy documents were stored as Markdown files under `data/`.

The documents contain information such as:

- Casual, sick and earned leave.
- Leave carry-forward rules.
- Attendance requirements.
- Work-from-home policies.
- IT policy information.

### Stage 2 – Document chunking

The documents were divided into smaller chunks to make retrieval more relevant.

Each chunk contains identifying information such as its ID, source and section metadata.

### Stage 3 – Embedding generation

The text chunks were converted into vector embeddings using the configured Gemini embedding model.

These embeddings represent the semantic meaning of the policy text.

### Stage 4 – ChromaDB initialization

The generated embeddings and their metadata were stored in a persistent ChromaDB collection.

The application initializes the database using:

```powershell
python -m src.initialize_db
```

The initialization process prepares the vector collection before the API starts.

### Stage 5 – Retrieval implementation

The retrieval layer searches the vector database for relevant policy chunks.

The API supports:

- Vector retrieval.
- Hybrid retrieval.

The number of retrieved chunks can be controlled using `top_k`.

### Stage 6 – Gemini answer generation

The retrieved policy context is passed to Gemini.

The model generates an answer based on the available context rather than relying only on general knowledge.

The response contains the answer, source references, retrieval latency, generation latency and token usage.

### Stage 7 – API development

FastAPI exposes the application through HTTP endpoints.

Main endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Basic service information |
| GET | `/health` | Health check |
| POST | `/ask` | Submit a policy question |
| GET | `/docs` | Interactive API documentation |

### Stage 8 – Reliability and security

The API was hardened with authentication, rate limiting, retry handling, timeout controls and a circuit breaker.

### Stage 9 – Docker deployment

A Docker image was created to package the application and its dependencies.

The container initializes ChromaDB and starts the FastAPI server.

### Stage 10 – Automated testing and CI

Pytest was used to validate application behavior. GitHub Actions was configured to run tests and build the Docker image automatically when code is pushed or a pull request is created.

---

## 6. Reliability and Security Implementation

### Authentication

The `/ask` endpoint requires a valid Bearer token.

The API token is configured through `API_AUTH_TOKEN`.

Requests without a valid token receive HTTP 401.

The `/health` endpoint remains public so Docker can perform health checks.

### Rate limiting

The API allows a maximum of 10 requests per client IP within 60 seconds.

Requests exceeding the limit receive HTTP 429.

The current implementation uses in-memory storage. A shared store such as Redis is recommended for multi-worker production deployments.

### Timeout handling

The Gemini client is configured with a 15-second HTTP timeout.

This prevents requests from waiting indefinitely for the provider.

### Retry mechanism

Tenacity handles retryable provider failures, including:

- HTTP 429.
- HTTP 5xx.
- Timeout errors.

The retry configuration allows up to four total attempts, with randomized exponential backoff.

Non-retryable errors are not repeatedly retried.

### Fallback model

The application supports a configurable fallback model through `GEMINI_FALLBACK_MODEL`.

When configured, the fallback is attempted after retryable failures from the primary model.

A backup model must be configured and independently verified before relying on live failover.

### Circuit breaker

The circuit breaker protects the application from repeated provider failures.

Its behavior includes:

- Closed state: requests are allowed.
- Open state: requests are temporarily rejected after repeated failures.
- Half-open state: a recovery probe is permitted after the recovery period.

Configuration:

- Failure threshold: 3 failures.
- Recovery timeout: 30 seconds.
- Half-open probes: one at a time.

### Observability

Python logging records:

- HTTP method.
- Endpoint path.
- Response status code.
- Request processing duration.
- Unexpected application errors.

Sensitive information such as authorization headers, tokens and question bodies is not intentionally logged.

---

## 7. Clone and Set Up the Project

Follow these steps when using the project on a new computer.

### Prerequisites

Install:

1. Git.
2. Python 3.11 or compatible Python version.
3. Docker Desktop.
4. A Google Gemini API key.

Docker uses Python 3.11 in the application image.

### Step 1 – Clone the repository

Open PowerShell and run:

```powershell
git clone https://github.com/poojithadonthala/day18-helpdesk-bot.git
```

Enter the project directory:

```powershell
cd day18-helpdesk-bot
```

### Step 2 – Create a virtual environment

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use the appropriate execution policy for your environment or run the Python executable inside `.venv` directly.

### Step 3 – Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4 – Configure environment variables

Create the local environment file:

```powershell
Copy-Item .env.example .env
```

Open it:

```powershell
notepad .env
```

Configure the values:

```env
GEMINI_API_KEY=your_actual_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_FALLBACK_MODEL=
EMBEDDING_MODEL=gemini-embedding-001

API_AUTH_TOKEN=your_secure_api_token
MCP_AUTH_TOKEN=your_separate_mcp_token
```

Replace the placeholders with valid values.

Important:

- Obtain a Gemini API key from Google AI Studio.
- Use a secure, randomly generated API token.
- Keep API and MCP tokens separate.
- Do not commit `.env` to GitHub.
- Never share API keys in screenshots or public repositories.

The `.env.example` file is a template. The actual `.env` file is local configuration and is ignored by Git.

---

## 8. Run the Application Locally

After configuring the environment and installing dependencies, initialize the vector database:

```powershell
python -m src.initialize_db
```

Start the FastAPI application:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Open interactive documentation:

```text
http://127.0.0.1:8000/docs
```

Check service health:

```text
http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "healthy"
}
```

---

## 9. Test the API

### Step 1 – Check health

In a separate PowerShell window:

```powershell
Invoke-RestMethod http://localhost:8000/health
```

Expected result:

```text
status
------
healthy
```

### Step 2 – Prepare authentication

Load the API token from the local `.env` file without printing it:

```powershell
$token = (Get-Content .env | Where-Object { $_ -match '^API_AUTH_TOKEN=' }) -replace '^API_AUTH_TOKEN=', ''
```

Prepare the Bearer header:

```powershell
$headers = @{
    Authorization = "Bearer $token"
}
```

### Step 3 – Submit a question

```powershell
$body = @{
    question = "How many casual leave days can employees carry forward, and what is the deadline?"
    retrieval_method = "vector"
    top_k = 5
} | ConvertTo-Json
```

Send the request:

```powershell
Invoke-RestMethod `
    -Uri http://localhost:8000/ask `
    -Method Post `
    -Headers $headers `
    -ContentType "application/json" `
    -Body $body
```

### Expected outcome

The response should contain:

- The submitted question.
- A policy-based answer.
- Source references.
- Retrieval latency.
- Generation latency.
- Input and output token counts.

A successful response returns HTTP 200.

### Step 4 – Test authentication failure

Submit a request without the Bearer token.

Expected result: HTTP 401 Unauthorized.

### Step 5 – Test rate limiting

Send more than 10 requests from the same client within the configured 60-second window.

Expected result after the limit is exceeded: HTTP 429 Too Many Requests.

---

## 10. Run Automated Tests

The project uses Pytest.

Run all tests:

```powershell
python -m pytest -v
```

For a shorter summary:

```powershell
python -m pytest -q
```

The completed Day 18 implementation was verified with:

```text
31 passed, 18 warnings
```

The tests cover application behavior including authentication, rate limiting, retry handling, circuit breaker behavior and API failure handling.

The warnings were third-party deprecation warnings from dependencies; they did not cause test failures.

---

## 11. Docker Deployment

Docker packages the application into a reproducible container.

### Step 1 – Build the image

From the project root:

```powershell
docker build -t day18-helpdesk-bot:local .
```

### Step 2 – Run the container

```powershell
docker run -d --name day18-helpdesk-bot -p 8000:8000 --env-file .env day18-helpdesk-bot:local
```

### Step 3 – Check container status

```powershell
docker ps
```

The container should show a running status and become healthy after initialization.

### Step 4 – Check logs

```powershell
docker logs --tail 50 day18-helpdesk-bot
```

### Step 5 – Check API health

```powershell
Invoke-RestMethod http://localhost:8000/health
```

### Step 6 – Stop the container

```powershell
docker stop day18-helpdesk-bot
```

Remove the container when needed:

```powershell
docker rm day18-helpdesk-bot
```

The Docker image can be started again using the `docker run` command.

For deployments that must retain ChromaDB data when containers are removed, configure a persistent Docker volume for `/app/storage`.

---

## 12. GitHub Actions CI Pipeline

The project includes:

```text
.github/workflows/eval.yml
```

The workflow runs automatically on pushes and pull requests targeting `main` or `master`.

### CI Job 1 – Tests and Offline Evaluation

The workflow:

1. Checks out the repository.
2. Sets up Python 3.12.
3. Installs project dependencies.
4. Runs the automated Pytest suite.

Dummy environment values are used in CI because these tests are designed to run without live Gemini API requests.

The existing interactive evaluation script is not used as an automated CI gate.

### CI Job 2 – Docker Build

This job starts only after the test job succeeds.

It:

1. Checks out the repository.
2. Builds the Docker image.
3. Fails the workflow if the image cannot be built.

### Verify the workflow

Open:

https://github.com/poojithadonthala/day18-helpdesk-bot/actions

A green check indicates that the configured workflow jobs completed successfully.

The workflow verifies tests and image building. It does not automatically publish the image to a container registry or deploy it to a cloud server.

---

## 13. Monitoring and Troubleshooting

The project includes `docs/RUNBOOK.md`, which documents operational checks, alerts, troubleshooting and rollback procedures.

Useful commands:

| Purpose | Command |
|---|---|
| Container status | `docker ps` |
| Container logs | `docker logs day18-helpdesk-bot` |
| Health check | `Invoke-RestMethod http://localhost:8000/health` |
| Run tests | `python -m pytest -q` |
| Build image | `docker build -t day18-helpdesk-bot:local .` |
| View Git status | `git status` |
| View commit history | `git log --oneline` |

### Common problems

**Gemini API key error**

- Verify `GEMINI_API_KEY` in `.env`.
- Check that the key is valid and has available quota.
- Restart the application after configuration changes.

**Port 8000 already in use**

- Check whether another application or container is using port 8000.
- Stop the conflicting process or use another host port.

**ChromaDB collection missing**

- Run `python -m src.initialize_db`.
- Verify that policy documents exist under `data/`.
- Check the application logs.

**HTTP 401**

- Verify the `API_AUTH_TOKEN`.
- Confirm the request includes a valid Bearer token.

**HTTP 429**

- Check the rate-limit window.
- Wait for the limit to reset.

**HTTP 503**

- Inspect provider and circuit-breaker logs.
- Check Gemini availability, quota and connectivity.
- Verify fallback configuration if applicable.

---

## 14. Security and Best Practices

- Never commit `.env`.
- Never expose Gemini API keys or authentication tokens.
- Use separate API and MCP tokens.
- Keep `.env.example` limited to placeholders.
- Keep `storage/` and generated data out of Git.
- Do not log request bodies or authorization headers.
- Use HTTPS when deploying beyond localhost.
- Rotate credentials if they are accidentally exposed.
- Use shared rate-limit storage for multi-worker production deployments.
- Configure and verify a real fallback model before relying on provider failover.

---

## 15. Current Implementation Scope and Limitations

This repository demonstrates a local Docker deployment and an automated CI workflow.

The following distinctions are important:

- Docker deployment has been verified locally.
- GitHub Actions successfully runs the configured test and Docker build jobs.
- The fallback mechanism is implemented, but live backup-model failover requires a configured backup model and separate verification.
- Request logging is implemented; a centralized monitoring dashboard and distributed tracing are not part of the current implementation.
- The in-memory rate limiter is suitable for this lab deployment, not a horizontally scaled production service.
- Cloud hosting and automatic image publishing are not configured.

### Future improvements

- Deploy the application to a cloud hosting platform.
- Add Redis-based distributed rate limiting.
- Integrate centralized metrics and monitoring.
- Add live fallback-model evaluation.
- Add automated deployment after successful CI.
- Add stronger production secret management.
- Expand retrieval evaluation with a larger policy question dataset.

---

## 16. Final Project Outcomes

The Day 18 implementation demonstrates how an AI-powered policy assistant can be hardened and packaged for deployment.

The completed work includes:

| Deliverable | Outcome |
|---|---|
| RAG-based policy assistant | Retrieves policy context and generates answers |
| FastAPI application | Exposes authenticated question-answering endpoints |
| Security | Bearer authentication and rate limiting |
| Reliability | Timeout, retry, fallback support and circuit breaker |
| Observability | Request and error logging |
| Testing | 31 automated tests passed |
| Docker | Image built and local container health verified |
| CI | GitHub Actions tests and Docker build succeeded |
| Documentation | Setup guide and operations runbook |

### Repository

GitHub: https://github.com/poojithadonthala/day18-helpdesk-bot

GitHub Actions: https://github.com/poojithadonthala/day18-helpdesk-bot/actions

**Project status: Day 18 implementation and CI verification completed.**
