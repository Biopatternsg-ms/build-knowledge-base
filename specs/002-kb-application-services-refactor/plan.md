# Implementation Plan: Refactorización de Lógica KB hacia Servicios por Bounded Context

**Branch**: `002-kb-application-services-refactor` | **Date**: 2026-11-28 | **Spec**: [spec.md](file:///home/yacson/Proyectos/biopatternsg-ms/services/build-knowledge-base/specs/002-kb-application-services-refactor/spec.md)

**Input**: Feature specification from `/specs/002-kb-application-services-refactor/spec.md`

## Summary

Extraer toda la lógica de negocio de generación de bases de conocimiento desde `src/infrastructure/generator/pubtator_kb_adapter.py` hacia cuatro servicios SRP agrupados bajo `src/application/services/knowledge_base/` (`EntityNormalizationService`, `EventExtractionService`, `SynonymAggregationService`, `AlignmentReportService`). Estructurar los casos de uso bajo `src/application/use_cases/` e `impl/` (`GenerateKbUseCase` / `GenerateKbUseCaseImpl` y `GetHelloUseCase` / `GetHelloUseCaseImpl`), encapsular `nltk.sent_tokenize` en `NltkSentenceTokenizerAdapter(SentenceTokenizerPort)` bajo `src/infrastructure/adapters/nlp/`, y actualizar `src/infrastructure/api/routes.py` para usar los nuevos casos de uso manteniendo 100% de paridad en el JSON de `POST /generate-kb`.

## Technical Context

**Language/Version**: Python 3.10.12 (local) / Python 3.11-slim (`Dockerfile`), tipado estático Python 3.10+  
**Primary Dependencies**: Librería estándar únicamente en `src/application/` (`abc`, `dataclasses`, `logging`); `nltk` encapsulado exclusivamente en `src/infrastructure/adapters/nlp/nltk_sentence_tokenizer_adapter.py`  
**Storage**: N/A en este requerimiento (la generación JSON es stateless; almacenamiento MinIO se mantiene separado)  
**Testing**: `unittest` / `pytest` (`PYTHONPATH=. python3 -m unittest discover -s tests/unit -v` / `PYTHONPATH=. pytest tests/ -v`)  
**Target Platform**: Linux server (contenedor Docker `python:3.11-slim`)  
**Project Type**: Microservicio web (FastAPI) con Arquitectura Hexagonal  
**Performance Goals**: Equivalente o superior al procesamiento en memoria actual sin I/O de disco  
**Constraints**: `src/application/services/knowledge_base/` y `src/application/use_cases/` NO deben importar `nltk`, `fastapi`, `pydantic` ni `minio`; `GenerateKbUseCaseImpl.execute()` debe mantenerse en ~50–100 LOC; paridad 100% con `generate_kb_as_json`  
**Scale/Scope**: 4 servicios SRP, 2 interfaces de caso de uso + 2 implementaciones, 1 adaptador NLP, actualización de `routes.py`, retiro de 2 archivos planos heredados en `src/application/`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio | Estado Pre-Design | Estado Post-Design | Notas |
|-----------|-------------------|--------------------|-------|
| **I. Hexagonal & Clean Architecture Boundaries** | PASS | PASS | `nltk` queda confinado a `src/infrastructure/adapters/nlp/`. Los servicios de aplicación solo dependen de `src/domain/` y entre sí. |
| **II. Thin Use Cases & Bounded-Context Services** | PASS | PASS | `GenerateKbUseCaseImpl` es un orquestador delgado (~50–80 LOC) y los 4 servicios residen en `src/application/services/knowledge_base/` cumpliendo SRP. |
| **III. Single Composition Root & Cross-Cutting** | PASS | PASS | `routes.py` instancia temporalmente los colaboradores hasta el requerimiento de `container.py` centralizado. |
| **IV. Python Type Safety, Immutability & Hygiene** | PASS | PASS | Estructuras intermedias `@dataclass(frozen=True)`, anotaciones completas y sin `dict` sin tipar entre etapas. |
| **V. Explicit Error Handling & Safe I/O** | PASS | PASS | `InvalidDocumentError` en precondiciones del caso de uso; `TokenizationError` con `raise ... from exc` en `NltkSentenceTokenizerAdapter`. |
| **VI. Testing Pyramid & Zero-Regression Gate** | PASS | PASS | Pruebas unitarias aisladas para cada servicio, cada caso de uso, el adaptador NLP (con mock de `nltk`) y equivalencia funcional. |

## Project Structure

### Documentation (this feature)

```text
specs/002-kb-application-services-refactor/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── application-use-cases.md
└── tasks.md             # Generado por /speckit-tasks
```

### Source Code (repository root)

```text
src/
├── application/
│   ├── services/
│   │   └── knowledge_base/
│   │       ├── __init__.py
│   │       ├── models.py                       # EntityMention, NormalizedEntitiesResult, ExtractedEventRecord
│   │       ├── entity_normalization_service.py # EntityNormalizationService
│   │       ├── event_extraction_service.py     # EventExtractionService
│   │       ├── synonym_aggregation_service.py  # SynonymAggregationService
│   │       └── alignment_report_service.py     # AlignmentReportService
│   └── use_cases/
│       ├── __init__.py
│       ├── generate_kb_use_case.py             # GenerateKbUseCase(ABC)
│       ├── get_hello_use_case.py               # GetHelloUseCase(ABC)
│       └── impl/
│           ├── __init__.py
│           ├── generate_kb_use_case_impl.py    # GenerateKbUseCaseImpl
│           └── get_hello_use_case_impl.py      # GetHelloUseCaseImpl
├── infrastructure/
│   ├── adapters/
│   │   ├── __init__.py
│   │   └── nlp/
│   │       ├── __init__.py
│   │       └── nltk_sentence_tokenizer_adapter.py # NltkSentenceTokenizerAdapter
│   └── api/
│       └── routes.py                           # Actualizado para usar GenerateKbUseCaseImpl y GetHelloUseCaseImpl
└── (Retirar archivos planos obsoletos: src/application/generate_kb_use_case.py y src/application/get_hello_message.py)

tests/
└── unit/
    ├── application/
    │   ├── services/
    │   │   └── knowledge_base/
    │   │       ├── test_entity_normalization_service.py
    │   │       ├── test_event_extraction_service.py
    │   │       ├── test_synonym_aggregation_service.py
    │   │       └── test_alignment_report_service.py
    │   ├── test_generate_kb_use_case.py
    │   └── test_get_hello_use_case.py
    └── infrastructure/
        └── test_nltk_sentence_tokenizer_adapter.py
```

**Structure Decision**: Se sigue exactamente el layout hexagonal de la Constitución (`src/application/services/<context>/`, `src/application/use_cases/{,impl/}`, `src/infrastructure/adapters/nlp/`, `tests/unit/application/` y `tests/unit/infrastructure/`).

## Complexity Tracking

> No se detectan violaciones a la Constitución que requieran justificación.
