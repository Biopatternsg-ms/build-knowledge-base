# Research: Sincronización de Documentación Viva (Zero-Drift)

**Feature**: `007-documentation-zero-drift-sync`  
**Date**: 2026-11-28

## 1. Inventario de Deriva Documental Detectada

- **Decision**: Actualizar `README.md`, `documentation/architecture.md`, `documentation/flow.md` y crear `.agents/use_cases/GENERATE_KB.md` para alinear el 100% de la documentación con el código actual tras `001`–`006`.
- **Rationale**:
  - `README.md` documenta un endpoint inexistente (`POST /generate-pathways`), omite `POST /generate-kb`, omite variables de `Settings` (`APP_NAME`, `APP_VERSION`, `APP_PORT`, `LOG_LEVEL`, `NLTK_AUTO_DOWNLOAD`), omite distinción entre puerto interno (`8000`) y puerto host (`8007`), y omite comandos de `pytest`.
  - `documentation/architecture.md` y `documentation/flow.md` describen la arquitectura histórica con MinIO, `routes.py`, `PubTatorKbAdapter`, `KbStorageAdapter`, `DownloadKbUseCase`, `UploadKbUseCase` y `GET/PUT /pipeline/{id}/kb/{file}` ya eliminados.
  - No existe `.agents/use_cases/GENERATE_KB.md` (el directorio `.agents/use_cases/` está vacío) y tampoco existe `documentation/generate_kb_flow.md`.
- **Alternatives considered**: Dejar `documentation/flow.md` con notas de deprecación manteniendo diagramas de MinIO. Descartado por Principio de Documentación Viva (Zero-Drift).

## 2. Fuente de Verdad del Código Actual

- **Decision**: Toda la documentación sincronizada se basará estrictamente en:
  - Endpoints activos: `GET /hello` (`HelloResponseDto`: `message`, `version`, `status`) y `POST /generate-kb` (`PubTatorDocumentRequest` -> `GenerateKbResponseDto`).
  - Capas: `src/domain/` (`models`, `ports`, `exceptions`), `src/application/` (`use_cases`, `services/knowledge_base`), `src/infrastructure/` (`adapters/nlp`, `config/settings.py`, `config/interceptors/exception_handlers.py`, `container.py`, `delivery/rest/`, `repositories/`).
  - Pruebas y CI: `requirements-dev.txt`, `PYTHONPATH=. pytest tests/ -v`, `jenkins/Jenkinsfile` (`Build Docker Image` -> `Test` -> `Deploy Application`).
- **Rationale**: Garantiza 0% de discrepancia entre documentación y runtime.
- **Alternatives considered**: Ninguna.
