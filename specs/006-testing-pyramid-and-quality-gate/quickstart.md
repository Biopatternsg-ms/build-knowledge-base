# Quickstart & Validation Guide: Pirámide de Pruebas y Quality Gate

**Feature**: `006-testing-pyramid-and-quality-gate`  
**Date**: 2026-11-28

## 1. Verificar Eliminación de `tests/test_dummy.py` y Presencia de `requirements-dev.txt`

```bash
test ! -e tests/test_dummy.py && test -f requirements-dev.txt && echo "STRUCTURE_OK"
```

## 2. Ejecutar la Suite Completa

Con `pytest` (entorno con `requirements-dev.txt` instalado / Docker CI):
```bash
PYTHONPATH=. pytest tests/ -v
```

Con `unittest` en host sin `pytest`:
```bash
PYTHONPATH=. python3 -m unittest discover -s tests -p "test_*.py" -v
```

**Resultado esperado**: 100% de aprobación sin fallos, incluyendo pruebas parametrizadas de biotipos, relaciones simétricas/direccionales, documentos sin eventos e integración HTTP.

## 3. Verificar Stage `Test` en `jenkins/Jenkinsfile`

Confirmar que `stage('Test')` precede a `stage('Deploy Application')` y ejecuta `PYTHONPATH=. pytest tests/ -v`.
