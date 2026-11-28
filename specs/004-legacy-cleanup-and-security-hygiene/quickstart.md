# Quickstart & Validation Guide: Limpieza de Código Legado e Higiene de Seguridad

**Feature**: `004-legacy-cleanup-and-security-hygiene`  
**Date**: 2026-11-28

## 1. Verificación de Ausencia de Secretos y Residuos

Ejecutar desde la raíz del servicio (`/home/yacson/Proyectos/biopatternsg-ms/services/build-knowledge-base`):

```bash
# Confirmar cero referencias a credenciales o módulos eliminados
grep -rnE "minio-user|\+h361R|MINIO_|minio|download_kb|upload_kb|pubtator_kb_adapter|kb_generator|PathwaysRequest|UploadKbResponseDto" \
  src/ tests/ main.py requirements.txt Dockerfile jenkins/Jenkinsfile
```

**Resultado esperado**: Sin coincidencias (código de salida `1`).

## 2. Verificación de Estructura Limpia

```bash
# Confirmar eliminación de directorios y archivos legados
test ! -e src/legacy && test ! -e src/infrastructure/storage && test ! -e src/infrastructure/generator && \
test ! -e src/application/download_kb_use_case.py && test ! -e src/application/upload_kb_use_case.py && \
echo "CLEANUP_OK"
```

**Resultado esperado**: Imprime `CLEANUP_OK`.

## 3. Ejecución de Pruebas Automatizadas

```bash
PYTHONPATH=. python3 -m unittest discover -s tests -p "test_*.py" -v
```
*(O con `pytest` si está disponible en el entorno del proyecto: `PYTHONPATH=. pytest tests/ -v`)*

**Resultado esperado**: 100% de las pruebas pasan sin errores ni regresiones en `/hello` y `/generate-kb`, y las rutas `/pipeline/{pipeline_id}/kb/{filename}` ya no están registradas.
