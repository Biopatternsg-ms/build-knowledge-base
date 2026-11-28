# Quickstart Validation Guide: Capa de Dominio Pura

**Feature**: `001-hexagonal-domain-layer` | **Date**: 2026-11-28

Esta guía describe los escenarios de validación ejecutables para confirmar que la capa `src/domain/` cumple con el aislamiento hexagonal, inmutabilidad y cero regresiones tras su implementación.

## Prerrequisitos

- Entorno Python 3.10+ (o entorno virtual `.venv` del proyecto) con `pytest` disponible.
- Ejecutar todos los comandos desde la raíz del repositorio (`services/build-knowledge-base/`).

## Escenario 1: Verificar aislamiento de `src/domain/` (0 importaciones prohibidas)

Comprobar que ningún archivo bajo `src/domain/` importa librerías de infraestructura o capas superiores (`fastapi`, `pydantic`, `nltk`, `minio`, `src.application`, `src.infrastructure`):

```bash
grep -rnE "fastapi|pydantic|nltk|minio|src\.application|src\.infrastructure" src/domain/
```

**Resultado esperado**: El comando no retorna coincidencias (código de salida `1` en `grep`).

## Escenario 2: Verificar eliminación completa de `src/model/`

Comprobar que no existen referencias residuales a `src.model` ni el directorio heredado:

```bash
test ! -d src/model && ! grep -rn "src\.model" src/ tests/ main.py
```

**Resultado esperado**: El comando finaliza con código de salida `0`.

## Escenario 3: Ejecutar pruebas unitarias de dominio y suite completa

Ejecutar las pruebas unitarias del dominio y la suite completa de pruebas:

```bash
PYTHONPATH=. pytest tests/unit/domain/ -v
PYTHONPATH=. pytest tests/ -v
```

**Resultado esperado**:
- Todos los tests de `tests/unit/domain/` (inmutabilidad de `Location`, `PubTatorObject`, `PubTatorEvent`, `PubTatorDocument`, `KnowledgeBaseResult`, `HelloMessage`, valores de `Biotype`, cumplimiento de contratos `SentenceTokenizerPort` y `HelloRepositoryPort`, y jerarquía de `DomainError`) pasan al 100%.
- La suite completa `tests/` pasa al 100% sin regresiones.
