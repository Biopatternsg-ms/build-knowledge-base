# Quickstart Validation Guide: Servicios de Aplicación KB y Adaptador NLP

**Feature**: `002-kb-application-services-refactor` | **Date**: 2026-11-28

## Prerrequisitos

- Capa `src/domain/` (`001-hexagonal-domain-layer`) implementada.
- Python 3.10+ en la raíz del repositorio (`services/build-knowledge-base/`).

## Escenario 1: Verificar aislamiento de `src/application/services/knowledge_base/` y `src/application/use_cases/`

Comprobar que ningún servicio ni caso de uso importa `nltk`, `fastapi`, `pydantic` ni `minio`:

```bash
grep -rnE --include="*.py" "\b(nltk|fastapi|pydantic|minio)\b" src/application/services/ src/application/use_cases/
```

**Resultado esperado**: Sin coincidencias (código de salida `1`).

## Escenario 2: Verificar tamaño y limpieza de `GenerateKbUseCaseImpl`

Confirmar que `GenerateKbUseCaseImpl.execute()` actúa como orquestador delgado (~50–80 líneas) sin `re.` ni llamadas a `nltk`:

```bash
wc -l src/application/use_cases/impl/generate_kb_use_case_impl.py
```

## Escenario 3: Ejecutar pruebas unitarias de servicios, casos de uso y adaptador NLP

```bash
PYTHONPATH=. python3 -m unittest discover -s tests/unit -v
```
*(En entornos con `pytest` instalado: `PYTHONPATH=. pytest tests/ -v`)*

**Resultado esperado**:
- Todos los tests unitarios de `EntityNormalizationService`, `EventExtractionService`, `SynonymAggregationService`, `AlignmentReportService`, `GenerateKbUseCaseImpl`, `GetHelloUseCaseImpl` y `NltkSentenceTokenizerAdapter` (incluyendo traducción de errores a `TokenizationError`) pasan al 100%.
- Las pruebas de equivalencia confirman salida idéntica a `generate_kb_as_json` para un mismo `PubTatorDocument`.
