# Documentation Zero-Drift Contract

**Feature**: `007-documentation-zero-drift-sync`  
**Date**: 2026-11-28

1. **Cero referencias obsoletas**: `README.md`, `documentation/architecture.md`, `documentation/flow.md` y `.agents/use_cases/GENERATE_KB.md` no deben mencionar `/generate-pathways`, `MinIO`, `MINIO_*`, `kbase.pl` en almacenamiento de objetos ni `GET/PUT /pipeline/{id}/kb/{file}` como funcionalidades vigentes.
2. **Exactitud de contratos HTTP**: Los ejemplos JSON de `GET /hello` y `POST /generate-kb` deben coincidir exactamente con `HelloResponseDto`, `PubTatorDocumentRequest` (`identifier`, `normalizedId`, `relationType`) y `GenerateKbResponseDto`.
3. **Exactitud de configuración y comandos**: Las variables de entorno deben coincidir con `Settings` (`APP_NAME`, `APP_VERSION`, `APP_PORT`, `LOG_LEVEL`, `NLTK_AUTO_DOWNLOAD`) y los comandos de prueba deben usar `requirements-dev.txt` y `PYTHONPATH=. pytest tests/ -v`.
