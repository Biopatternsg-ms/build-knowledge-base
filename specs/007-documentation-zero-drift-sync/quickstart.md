# Quickstart & Validation Guide: Documentación Zero-Drift

**Feature**: `007-documentation-zero-drift-sync`  
**Date**: 2026-11-28

## 1. Verificar Ausencia de Referencias Obsoletas en Documentación

```bash
grep -rnE "generate-pathways|MinIO|MINIO_|minio_client|kb_storage_adapter|pubtator_kb_adapter|download_kb_use_case|upload_kb_use_case|/pipeline/.*kb/" \
  README.md documentation/ .agents/use_cases/GENERATE_KB.md
```
**Resultado esperado**: Sin coincidencias (código de salida `1`).

## 2. Verificar Existencia de Artefactos Requeridos

```bash
test -f README.md && test -f documentation/architecture.md && test -f documentation/flow.md && test -f .agents/use_cases/GENERATE_KB.md && echo "DOCS_OK"
```
**Resultado esperado**: Imprime `DOCS_OK`.
