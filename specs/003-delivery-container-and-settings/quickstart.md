# Quickstart Validation Guide: Delivery REST, Container y Settings

**Feature**: `003-delivery-container-and-settings` | **Date**: 2026-11-28

## Prerrequisitos

- Features `001-hexagonal-domain-layer` y `002-kb-application-services-refactor` implementadas.
- Python 3.10+ en la raíz del repositorio (`services/build-knowledge-base/`).

## Escenario 1: Verificar retiro de `src/infrastructure/api/routes.py` y ausencia de `print()` en `main.py`

```bash
test ! -f src/infrastructure/api/routes.py && ! grep -rn "print(" main.py src/infrastructure/
```

**Resultado esperado**: Código de salida `0`.

## Escenario 2: Verificar pre-descarga de `punkt` y `punkt_tab` en `Dockerfile`

```bash
grep -n "punkt punkt_tab" Dockerfile
```

**Resultado esperado**: Muestra la instrucción `RUN python -m nltk.downloader punkt punkt_tab`.

## Escenario 3: Ejecutar pruebas unitarias y de integración

```bash
PYTHONPATH=. python3 -m unittest discover -s tests -v
```
*(En entornos con `pytest` y `fastapi` instalados: `PYTHONPATH=. pytest tests/ -v`)*

**Resultado esperado**:
- Pruebas de `Settings`, `Container`, mapeo DTO ↔ Dominio, controladores y manejadores de excepciones pasan al 100%.
