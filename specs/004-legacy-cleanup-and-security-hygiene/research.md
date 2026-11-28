# Research: Limpieza de Código Legado, Endpoints Deprecados e Higiene de Seguridad

**Feature**: `004-legacy-cleanup-and-security-hygiene`  
**Date**: 2026-11-28

## 1. Verificación de Consumidores Externos (`/pipeline/{pipeline_id}/kb/{filename}`)

- **Decision**: Proceder con la eliminación completa de `GET /pipeline/{pipeline_id}/kb/{filename}` y `PUT /pipeline/{pipeline_id}/kb/{filename}`, junto con `DownloadKbUseCase`, `UploadKbUseCase`, `KbStorageAdapter`, `minio_client.py` y `UploadKbResponseDto`.
- **Rationale**: Se inspeccionaron los repositorios consumidores conocidos (`services/biopatternsg-ui/src` y `services/krakend-gateway/`). No existe ninguna referencia a `/pipeline/` ni `/kb/` en ninguno de los dos repositorios. La única ruta consumida por `biopatternsg-ui` es `POST /pubmed/generate-kb` (`services/biopatternsg-ui/src/services/apiConfig.ts:121`, `experimentService.ts:286`).
- **Alternatives considered**: Conservar los endpoints temporalmente sin credenciales por defecto (regla de contención). Descartada porque no existen consumidores activos.

## 2. Inventario de Código Muerto y Legado en el Repositorio Actual

- **Decision**: Retirar los siguientes archivos/directorios y símbolos obsoletos:
  - `src/infrastructure/storage/minio_client.py` (contiene credenciales hardcodeadas `"minio-user"` y `"+h361R&_85Ac"`) y `src/infrastructure/storage/kb_storage_adapter.py` (y el directorio `src/infrastructure/storage/`).
  - `src/application/download_kb_use_case.py` y `src/application/upload_kb_use_case.py`.
  - `src/infrastructure/generator/pubtator_kb_adapter.py` (y el directorio `src/infrastructure/generator/`).
  - `src/legacy/generator/kb_generator.py` (y el directorio `src/legacy/`).
  - En `src/infrastructure/delivery/rest/controllers/kb_controller.py`: rutas `download_kb_file`, `upload_kb_file`, constante `VALID_KB_FILES` e importaciones asociadas (`io`, `File`, `HTTPException`, `UploadFile`, `StreamingResponse`, `DownloadKbUseCase`, `UploadKbUseCase`, `get_download_kb_use_case`, `get_upload_kb_use_case`, `UploadKbResponseDto`).
  - En `src/infrastructure/delivery/rest/dtos/kb_dtos.py` y `__init__.py`: clase `UploadKbResponseDto`.
  - En `src/infrastructure/container.py`: funciones `get_storage_adapter`, `get_download_kb_use_case`, `get_upload_kb_use_case` e importaciones de `DownloadKbUseCase`, `UploadKbUseCase`, `KbStorageAdapter`.
  - En `tests/integration/infrastructure/test_rest_delivery.py` y `tests/unit/infrastructure/test_settings_and_container.py`: verificación `importlib.util.find_spec("minio") is not None`.
- **Rationale**: `main.py` ya fue limpiado en `003-delivery-container-and-settings` (no contiene `PathwaysRequest` ni importaciones de `os`, `shutil`, `Path`, `HTTPException`). El resto de los artefactos legados listados son código muerto o residuos de MinIO sin consumidores.
- **Alternatives considered**: Mantener `UploadKbResponseDto` o `get_storage_adapter` como utilidades inertes. Descartado por Principio IV (No Dead Code).

## 3. Higiene de Dependencias e Infraestructura

- **Decision**:
  - Depurar `requirements.txt` para conservar únicamente `fastapi>=0.100.0`, `uvicorn>=0.20.0`, `pydantic-settings>=2.0.0`, `nltk>=3.8` y eliminar `regex`, `minio>=7.2.0`, `python-multipart>=0.0.5` y el comentario obsoleto al final del archivo.
  - Eliminar las variables `ENV MINIO_*` de `Dockerfile` (líneas 28–32) y los parámetros `-e MINIO_ENDPOINT=...` y `-e MINIO_BUCKET=...` de `jenkins/Jenkinsfile` (líneas 38–39).
- **Rationale**: `python-multipart` solo era requerido por `UploadFile` en el endpoint deprecado `PUT /pipeline/{pipeline_id}/kb/{filename}`; `minio` solo era usado por `minio_client.py` y `kb_storage_adapter.py`; `regex` no es importado en ningún módulo activo (se usa `re` de la biblioteca estándar).
- **Alternatives considered**: Dejar `MINIO_*` en `Dockerfile` con valores vacíos. Descartado por claridad operativa y alineación con arquitectura *stateless*.
