# Research: Refactorización de Lógica KB hacia Servicios por Bounded Context

**Feature**: `002-kb-application-services-refactor` | **Date**: 2026-11-28

## 1. Paridad Funcional 100% con `PubTatorKbAdapter.generate_kb_as_json`

- **Decision**: Replicar exactamente las reglas de transformación de `src/infrastructure/generator/pubtator_kb_adapter.py` (`_process_document_to_structures` + `generate_kb_as_json`) distribuidas en cuatro servicios SRP bajo `src/application/services/knowledge_base/`:
  1. `EntityNormalizationService`: Normaliza `std_name = obj.name.replace("'", "\\'").upper()`, construye `accession_to_name` (clave original y `.upper()`), extrae menciones `abstract[loc.offset:loc.offset + loc.length].replace("'", "\\'").upper()` y mapea `biotype` (`gene -> protein`, `chemical -> ligand`, `disease`, `variant`, `species`, `cellline`) solo en la primera aparición de `std_name`.
  2. `EventExtractionService`: Recibe `SentenceTokenizerPort` vía `__init__`, resuelve `role1`/`role2` con `accession_to_name` (con fallback a `role.replace("'", "\\'").upper()`), busca oraciones que contengan al menos una mención de sujeto y una de objeto (con fallback a `(abstract, pmid)`), deduplica por `(subject, relation, object)` y genera eventos inversos para `positive_correlation` y `negative_correlation`.
  3. `SynonymAggregationService`: Consolida sinónimos únicos (`subject`/`object_`, `name`, `ID`, `text`) únicamente para entidades participantes en eventos.
  4. `AlignmentReportService`: Genera `AlignmentResult` equivalente al formato histórico de `aligned.pl`.
- **Rationale**: Garantiza equivalencia exacta en orden, contenido y estructura respecto a `generate_kb_as_json`.
- **Alternatives considered**:
  - *Simplificar o alterar el orden de eventos simétricos o sinónimos*: Descartado porque rompería la paridad funcional requerida por el endpoint `POST /generate-kb`.

## 2. Estructuras Intermedias Tipadas entre Servicios

- **Decision**: Definir `@dataclass(frozen=True)` internos al bounded context (por ejemplo, `EntityMention`, `NormalizedEntitiesResult`, `ExtractedEventRecord`) dentro de `src/application/services/knowledge_base/` para comunicar los servicios entre sí sin usar diccionarios `dict[str, Any]` sin tipar.
- **Rationale**: Cumple el Principio IV de la Constitución ("Structured models (`@dataclass` or Pydantic `BaseModel`) MUST be used instead of untyped `dict` objects across layers").
- **Alternatives considered**:
  - *Pasar diccionarios crudos entre servicios*: Descartado por violar el Principio IV y dificultar la verificación estática.

## 3. Traducción de Errores en `NltkSentenceTokenizerAdapter`

- **Decision**: Implementar `NltkSentenceTokenizerAdapter(SentenceTokenizerPort)` en `src/infrastructure/adapters/nlp/nltk_sentence_tokenizer_adapter.py`, retornando `[]` para texto vacío/espacios y capturando `LookupError` (recurso `punkt` faltante) o cualquier error de `nltk.sent_tokenize` para relanzar `TokenizationError(...) from exc`.
- **Rationale**: Cumple el Principio V ("Exceptions translated across boundaries MUST preserve the original cause via `raise DomainError(...) from exc`") y aísla `nltk` completamente de `src/application/`.
- **Alternatives considered**:
  - *Descargar `punkt` dinámicamente en runtime dentro del adaptador*: Descartado porque `Dockerfile` ya descarga `punkt` en build time y descargas en runtime violarían entornos aislados sin red.

## 4. Transición Limpia de Casos de Uso y Mapeo en `routes.py`

- **Decision**: Crear `src/application/use_cases/` y `src/application/use_cases/impl/` para `GenerateKbUseCase` y `GetHelloUseCase`, actualizar `src/infrastructure/api/routes.py` para invocar `GenerateKbUseCaseImpl` y `GetHelloUseCaseImpl` (mapeando `KnowledgeBaseResult` -> `GenerateKbResponse` en `routes.py`), y retirar los archivos planos obsoletos `src/application/generate_kb_use_case.py` y `src/application/get_hello_message.py`.
- **Rationale**: Mantiene el endpoint `POST /generate-kb` y `GET /hello` operativos con la nueva arquitectura sin dejar archivos duplicados en `src/application/`, preservando `pubtator_kb_adapter.py` solo para los flujos de almacenamiento (`upload_kb_use_case.py` / `download_kb_use_case.py`) que se migrarán en requerimientos posteriores.
- **Alternatives considered**:
  - *Mantener wrappers en `src/application/generate_kb_use_case.py`*: Descartado porque duplicaría puntos de entrada y violaría el Principio II (estructura `src/application/use_cases/`).
