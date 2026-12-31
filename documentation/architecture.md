# Arquitectura del Sistema — Build Knowledge Base

## Visión General

`build-knowledge-base` es un microservicio **stateless** basado en **Arquitectura Hexagonal (Ports & Adapters)** y **DDD**. Transforma anotaciones biomédicas en formato **PubTator** en una Base de Conocimiento estructurada en JSON (`events`, `synonyms`, `aligned`, `biotypes`) para que el servicio consumidor (`knowledge-base-service`) la consolide y persista en **MongoDB**.

---

## Diagrama de Arquitectura

```mermaid
graph TB
    subgraph KBS["knowledge-base-service (Java / Quarkus)"]
        UC_KBS["GenerateKbForPipelineUseCase"]
        MONGO_CLIENT["MongoDB Client"]
    end

    subgraph BKB["build-knowledge-base (Python / FastAPI — Stateless)"]
        direction TB
        subgraph DELIVERY["Infrastructure — Delivery & Config"]
            CTRL["REST Controllers\nhealth_controller.py (GET /hello)\nkb_controller.py (POST /generate-kb)"]
            INTERCEPT["Interceptors\nexception_handlers.py\n(Correlation ID + Domain->HTTP)"]
            CONTAINER["Composition Root\ncontainer.py + settings.py"]
        end

        subgraph APP["Application Layer"]
            UC_GEN["GenerateKbUseCaseImpl"]
            UC_HELLO["GetHelloUseCaseImpl"]
            SVC_NORM["EntityNormalizationService"]
            SVC_EVT["EventExtractionService"]
            SVC_SYN["SynonymAggregationService"]
            SVC_ALN["AlignmentReportService"]
        end

        subgraph DOMAIN["Domain Layer (Zero Framework Deps)"]
            MODELS["Models\nPubTatorDocument, KnowledgeBaseResult,\nBiotype, HelloMessage"]
            PORTS["Ports (ABC)\nSentenceTokenizerPort,\nHelloRepositoryPort"]
            EX["Exceptions\nDomainError, InvalidDocumentError,\nTokenizationError"]
        end

        subgraph ADAPTERS["Infrastructure — Driven Adapters"]
            NLTK_ADP["NltkSentenceTokenizerAdapter"]
            HELLO_REPO["MockHelloRepository"]
        end
    end

    MONGODB[("MongoDB\npubmed_results / pubtator_results / kb")]

    UC_KBS -->|"POST /generate-kb\n{pipelineId, pmid, ...}"| CTRL
    MONGO_CLIENT <-->|"Lee PubTator / Persiste KB"| MONGODB

    CTRL --> UC_GEN
    CTRL --> UC_HELLO
    CONTAINER -.->|"Inyecta dependencias"| CTRL

    UC_GEN --> SVC_NORM
    UC_GEN --> SVC_EVT
    UC_GEN --> SVC_SYN
    UC_GEN --> SVC_ALN
    SVC_EVT --> PORTS
    UC_HELLO --> PORTS

    NLTK_ADP -.->|"Implementa"| PORTS
    HELLO_REPO -.->|"Implementa"| PORTS
```

---

## Capas de la Aplicación

Las dependencias apuntan estrictamente hacia adentro: `Infrastructure → Application → Domain`.

### Domain (`src/domain/`)
Entidades inmutables, contratos abstractos (`ABC`) y excepciones de negocio sin dependencias externas.

| Módulo | Responsabilidad |
|---|---|
| `models/pubtator.py` | `PubTatorDocument`, `PubTatorObject`, `PubTatorEvent`, `Location` |
| `models/knowledge_base.py` | `KnowledgeBaseResult`, `KnowledgeBaseMetrics`, `AlignmentResult`, `KbEvent`, `KbRelation`, `Biotype` |
| `models/hello.py` | `HelloMessage` |
| `ports/sentence_tokenizer_port.py` | Puerto abstracto `SentenceTokenizerPort` |
| `ports/hello_repository_port.py` | Puerto abstracto `HelloRepositoryPort` |
| `exceptions/domain_exceptions.py` | `DomainError`, `InvalidDocumentError`, `TokenizationError` |

### Application (`src/application/`)
Orquestadores delgados (`use_cases/`) y servicios especializados por contexto acotado (`services/knowledge_base/`).

| Módulo | Responsabilidad |
|---|---|
| `use_cases/impl/generate_kb_use_case_impl.py` | Orquesta validación y los 4 servicios de generación KB |
| `use_cases/impl/get_hello_use_case_impl.py` | Consulta estado del servicio vía `HelloRepositoryPort` |
| `services/knowledge_base/entity_normalization_service.py` | Normalización de nombres, escape `'`, menciones y mapeo de `Biotype` |
| `services/knowledge_base/event_extraction_service.py` | Selección de oraciones, fallback, deduplicación y expansión simétrica |
| `services/knowledge_base/synonym_aggregation_service.py` | Sinónimos sin duplicados para entidades participantes en eventos |
| `services/knowledge_base/alignment_report_service.py` | Estructura `AlignmentResult` |

### Infrastructure (`src/infrastructure/`)
Entrega REST, contenedor único de dependencias, configuración tipada y adaptadores de salida.

| Módulo | Responsabilidad |
|---|---|
| `container.py` | Composition Root único (`Settings → Adapters → Services → Use Cases`) |
| `config/settings.py` | Configuración tipada (`BaseSettings`) |
| `config/interceptors/exception_handlers.py` | Mapeo `DomainError → HTTP` (`400`/`422`/`500`) y `x-correlation-id` |
| `delivery/rest/controllers/health_controller.py` | `GET /hello` |
| `delivery/rest/controllers/kb_controller.py` | `POST /generate-kb` (con sanitización de logs CWE-117) |
| `delivery/rest/dtos/` | DTOs Pydantic (`PubTatorDocumentRequest`, `GenerateKbResponseDto`, `AlignedCollectionDto`, `HelloResponseDto`) |
| `adapters/nlp/nltk_sentence_tokenizer_adapter.py` | Adaptador NLTK de segmentación de oraciones |
| `repositories/mock_hello_repository.py` | Implementación en memoria de `HelloRepositoryPort` |

---

## Tecnologías

| Componente | Tecnología |
|---|---|
| API & Validación | FastAPI + Pydantic (Python 3.11) |
| Configuración | `pydantic-settings` |
| Servidor ASGI | Uvicorn (puerto interno `8000`, host `8007`) |
| NLP | NLTK (`punkt`, `punkt_tab`) |
| Pruebas | `pytest` + `httpx` |
| CI/CD & Contenedor | Jenkins (`Build → Test → Deploy`) + Docker |
