<!--
Copyright © 2026 biopatternsg (biopatternsg@gmail.com)

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
-->
# Build Knowledge Base Service (`build-knowledge-base`)

A **stateless** microservice within the **BioPatternsG** platform, built with **Python 3.11** and **FastAPI** following **Hexagonal Architecture (Ports & Adapters)** and **Domain-Driven Design (DDD)**.

---

## Service Overview

`build-knowledge-base` transforms biomedical documents annotated in **PubTator** format (title, abstract, biological entities, and relations) into a structured **JSON Knowledge Base** entirely in memory, with zero local disk or object-storage persistence.

### Core Responsibilities

- **Entity & Biotype Normalization:** standardizes entity names and accession identifiers (`accession`), mapping PubTator biotypes to the internal taxonomy (`gene` → `protein`, `chemical` → `ligand`, `disease`, `variant`, `species`, `cellline`).
- **Event Extraction & Textual Evidence:** tokenizes abstracts with NLTK (`punkt`/`punkt_tab`), matches justifying sentences for each relation (falling back to the full abstract when no single sentence contains both entities), and automatically emits inverse events for symmetric relations (`positive_correlation`, `negative_correlation`).
- **Synonym Aggregation & Alignment:** consolidates unique synonyms for entities participating in events and generates the standard alignment structure (`aligned`) expected by downstream consumers.
- **Pipeline Integration:** invoked concurrently by `knowledge-base-service` via `POST /generate-kb`, which persists the resulting events and synonyms in MongoDB.

---

## Project Structure

```text
build-knowledge-base/
├── main.py                                 # FastAPI entrypoint, lifespan, and middlewares
├── src/
│   ├── domain/                             # Pure domain (immutable models, ports, exceptions)
│   ├── application/
│   │   ├── use_cases/                      # Interfaces and thin orchestrators
│   │   └── services/knowledge_base/        # SRP services for the KB bounded context
│   └── infrastructure/
│       ├── adapters/nlp/                   # NLTK adapter (SentenceTokenizerPort)
│       ├── config/                         # Typed Settings and exception interceptors
│       ├── delivery/rest/                  # FastAPI controllers and Pydantic DTOs
│       ├── repositories/                   # Support repositories
│       └── container.py                    # Single Composition Root (DI)
├── tests/
│   ├── unit/                               # Unit tests (domain, services, use cases, infra)
│   └── integration/                        # REST integration tests (TestClient)
├── documentation/                          # Service architecture and flow documentation
├── .agents/                                # Blueprint, engineering rules, use cases, and skills
├── .specify/                               # SpecKit governance and constitution
├── jenkins/Jenkinsfile                     # CI/CD pipeline (Build, Test, Deploy)
├── Dockerfile
├── requirements.txt
└── requirements-dev.txt
```

---

## Dependencies

### Environment Requirements
- **Python**: `>= 3.11`
- **NLTK Corpora**: `punkt` and `punkt_tab` (pre-downloaded automatically in the Docker image).

### Production Dependencies ([`requirements.txt`](requirements.txt))

| Package | Version | Purpose |
|---|---|---|
| `fastapi` | `>= 0.100.0` | REST web framework and OpenAPI documentation (`/docs`) |
| `uvicorn` | `>= 0.20.0` | ASGI server for local and containerized execution |
| `pydantic-settings` | `>= 2.0.0` | Typed environment configuration (`Settings`) |
| `nltk` | `>= 3.8` | Sentence tokenization for biomedical abstracts |

### Development & Testing Dependencies ([`requirements-dev.txt`](requirements-dev.txt))

| Package | Version | Purpose |
|---|---|---|
| `pytest` | `>= 8.0.0` | Test runner for unit and integration test suites |
| `httpx` | `>= 0.27.0` | HTTP client required by `fastapi.testclient.TestClient` |

---

## Configuration & Environment Variables (`Settings`)

Configuration is centralized in [`src/infrastructure/config/settings.py`](src/infrastructure/config/settings.py):

| Variable | Type | Default | Description |
|---|---|---|---|
| `APP_NAME` | `str` | `"Build Knowledge Base Service"` | FastAPI application title |
| `APP_VERSION` | `str` | `"1.0.0"` | Version exposed in OpenAPI and `/hello` |
| `APP_PORT` | `int` | `8000` | Internal server port |
| `LOG_LEVEL` | `str` | `"INFO"` | Logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |
| `NLTK_AUTO_DOWNLOAD` | `bool` | `false` | Automatically download `punkt`/`punkt_tab` on startup (already bundled in Docker) |

> **Ports:** The container listens internally on port `8000` ([`Dockerfile`](Dockerfile)). In deployment ([`jenkins/Jenkinsfile`](jenkins/Jenkinsfile)), it is published on host port `8007` (`-p 8007:8000`).

---

## Running the Service

### Local Development

1. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

3. **Download NLTK corpora (one-time local setup):**
   ```bash
   python -m nltk.downloader punkt punkt_tab
   ```

4. **Start the development server:**
   ```bash
   PYTHONPATH=. uvicorn main:app --host 0.0.0.0 --port 8007 --reload
   ```

   Once running, the interactive OpenAPI documentation (Swagger UI) is available at:
   - `http://localhost:8007/docs`

### Running with Docker

```bash
docker build -t build-knowledge-base:latest .
docker run -d --name build-knowledge-base -p 8007:8000 build-knowledge-base:latest
```

---

## Automated Testing

Run the full unit and integration test suite locally:

```bash
PYTHONPATH=. pytest tests/ -v
```

Run the test suite inside Docker:

```bash
docker build -t build-knowledge-base:test .
docker run --rm --entrypoint sh build-knowledge-base:test -c "pip install --no-cache-dir -r requirements-dev.txt && PYTHONPATH=. pytest tests/ -v"
```

---

## Active Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/hello` | Basic health check returning service version and status |
| `GET` | `/docs` | Interactive OpenAPI / Swagger UI documentation |
| `POST` | `/generate-kb` | Generates a structured JSON Knowledge Base from a PubTator document |

### 1. `GET /hello`

**Response (`200 OK`):**
```json
{
  "message": "hello",
  "version": "1.0.0",
  "status": "active"
}
```

### 2. `POST /generate-kb`

**Request (`application/json`):**
```json
{
  "pipelineId": "pipe-123",
  "pmid": "12345",
  "title": "TP53 activates P21",
  "text": "TP53 activates P21 in cells.",
  "objects": [
    {
      "accession": "acc1",
      "biotype": "gene",
      "identifier": "7157",
      "locations": [{ "offset": 0, "length": 4 }],
      "name": "TP53",
      "normalizedId": "7157",
      "text": "TP53",
      "type": "Gene"
    },
    {
      "accession": "acc2",
      "biotype": "gene",
      "identifier": "1026",
      "locations": [{ "offset": 15, "length": 3 }],
      "name": "P21",
      "normalizedId": "1026",
      "text": "P21",
      "type": "Gene"
    }
  ],
  "events": [
    {
      "relationType": "positive_correlation",
      "role1": "acc1",
      "role2": "acc2"
    }
  ]
}
```

**Response (`200 OK`):**
```json
{
  "pipelineId": "pipe-123",
  "pmid": "12345",
  "events": [
    {
      "event": { "first": "TP53", "relation": "positive_correlation", "second": "P21" },
      "pubmedIds": ["12345"]
    },
    {
      "event": { "first": "P21", "relation": "positive_correlation", "second": "TP53" },
      "pubmedIds": ["12345"]
    }
  ],
  "synonyms": {
    "TP53": ["TP53", "7157"],
    "P21": ["P21", "1026"]
  },
  "aligned": {
    "aligned": ["none"],
    "no_aligned": ["none"],
    "aligned_as": [["none", "none"]],
    "aligned_objs": { "items": [], "count": 0 },
    "no_aligned_objs": { "items": [], "count": 0 }
  },
  "biotypes": {
    "TP53": "protein",
    "P21": "protein"
  }
}
```

---

## Documentation, Rules & References (`.agents/`, Architecture & Use Cases)

### Service Documentation (`documentation/`)
- **[System Architecture](documentation/architecture.md):** component diagram, layers, and integration with `knowledge-base-service` and MongoDB.
- **[Knowledge Base Generation Flow](documentation/flow.md):** step-by-step sequence of the stateless `POST /generate-kb` processing pipeline.

### Engineering & AI Agent Guides (`.agents/`)
- **[Agent & Developer Engineering Guide (`.agents/README.md`)](.agents/README.md):** standards index for developers and autonomous AI agents.
- **[Hexagonal Architecture Blueprint (`.agents/ARCHITECTURE.md`)](.agents/ARCHITECTURE.md):** DDD layers reference, standard directory layout, and extension guides.
- **[Architecture Rules (`.agents/architecture_rules.md`)](.agents/architecture_rules.md):** mandatory rules for dependency direction, Use Cases vs. Services (SRP), Ports & Adapters, DI container, testing pyramid, and Use Case checklist.
- **[Python Rules (`.agents/python_rules.md`)](.agents/python_rules.md):** mandatory Python language standards (strict typing, PEP 8, immutability, exception handling, Log Injection / CWE-117 prevention, and `pytest` conventions).
- **[SpecKit Skills (`.agents/skills/`)](.agents/skills/):** SpecKit workflow skills (`specify`, `clarify`, `plan`, `tasks`, `implement`, `analyze`, `checklist`, `constitution`, `converge`).

### Use Cases (`.agents/use_cases/`)
- **[`GENERATE_KB.md`](.agents/use_cases/GENERATE_KB.md):** detailed specification for `POST /generate-kb` (DTO contracts, bounded-context services, symmetry/fallback rules, and testing strategy).

### SpecKit Governance (`.specify/`)
- **[Project Constitution (`.specify/memory/constitution.md`)](.specify/memory/constitution.md):** binding governance principles (`v1.1.0`) covering architecture, code quality, security, and development workflow.
