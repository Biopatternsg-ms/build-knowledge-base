# Data Model: Limpieza de Código Legado, Endpoints Deprecados e Higiene de Seguridad

**Feature**: `004-legacy-cleanup-and-security-hygiene`  
**Date**: 2026-11-28

Esta característica no introduce nuevas entidades de dominio ni persistencia; por el contrario, **retira** modelos de transporte y configuración de almacenamiento obsoletos y **preserva** intactos los modelos de dominio activos.

## Modelos Retirados

| Símbolo / Artefacto | Ubicación Actual | Motivo de Retiro |
|---|---|---|
| `UploadKbResponseDto` | `src/infrastructure/delivery/rest/dtos/kb_dtos.py` | DTO exclusivo del endpoint deprecado `PUT /pipeline/{pipeline_id}/kb/{filename}` |
| `KbStorageAdapter` | `src/infrastructure/storage/kb_storage_adapter.py` | Adaptador de almacenamiento MinIO sin consumidores |
| `_minio_instance` / `get_minio_client` / `get_bucket_name` | `src/infrastructure/storage/minio_client.py` | Cliente MinIO con credenciales literales de respaldo |
| `VALID_KB_FILES` | `src/infrastructure/delivery/rest/controllers/kb_controller.py` | Lista blanca de archivos exclusiva de rutas deprecadas |

## Modelos de Dominio Activos (Sin Cambios)

- `HelloMessage` (`src/domain/models/hello.py`)
- `PubTatorDocument`, `PubTatorObject`, `PubTatorEvent` (`src/domain/models/pubtator.py`)
- `KnowledgeBaseResult`, `KnowledgeBaseMetrics`, `BiologicalBiotype` (`src/domain/models/knowledge_base.py`)
