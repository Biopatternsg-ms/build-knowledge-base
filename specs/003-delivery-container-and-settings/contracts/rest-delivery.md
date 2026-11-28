# REST Delivery & Interceptor Contracts

**Feature**: `003-delivery-container-and-settings` | **Date**: 2026-11-28

## 1. Endpoints REST Públicos

- **`GET /hello`** (`health_controller.py`) → `200 OK` con `HelloResponseDto` (`{message, version, status}`).
- **`POST /generate-kb`** (`kb_controller.py`) → Recibe `PubTatorDocumentRequest`, retorna `200 OK` con `GenerateKbResponseDto`.
- **`GET /pipeline/{pipeline_id}/kb/{filename}`** y **`PUT /pipeline/{pipeline_id}/kb/{filename}`** (`kb_controller.py`, marcados `deprecated=True`) → Conservados por compatibilidad con integraciones heredadas.

## 2. Mapeo Transversal de Excepciones (`exception_handlers.py`)

| Excepción de Dominio | Código HTTP | Cuerpo JSON |
|----------------------|-------------|-------------|
| `InvalidDocumentError` | `400 Bad Request` | `{"detail": "<mensaje>"}` |
| `TokenizationError` | `500 Internal Server Error` | `{"detail": "<mensaje>"}` |
| `DomainError` | `422 Unprocessable Entity` | `{"detail": "<mensaje>"}` |

## 3. Composition Root (`src/infrastructure/container.py`)

Orden de instanciación:
`Settings` → `Adapters` (`NltkSentenceTokenizerAdapter`, `MockHelloRepository`, `KbStorageAdapter`) → `Services` (`EntityNormalizationService`, `EventExtractionService`, `SynonymAggregationService`, `AlignmentReportService`) → `Use Cases` (`GenerateKbUseCaseImpl`, `GetHelloUseCaseImpl`, `DownloadKbUseCase`, `UploadKbUseCase`).

Providers expuestos:
- `get_settings() -> Settings`
- `get_generate_kb_use_case() -> GenerateKbUseCase`
- `get_hello_use_case() -> GetHelloUseCase`
- `get_download_kb_use_case() -> DownloadKbUseCase`
- `get_upload_kb_use_case() -> UploadKbUseCase`
