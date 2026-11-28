# Application Contracts: Casos de Uso y Servicios KB

**Feature**: `002-kb-application-services-refactor` | **Date**: 2026-11-28

## 1. Interfaces de Casos de Uso (`src/application/use_cases/`)

### `GenerateKbUseCase` (`src/application/use_cases/generate_kb_use_case.py`)
```python
class GenerateKbUseCase(ABC):
    @abstractmethod
    def execute(self, document: PubTatorDocument) -> KnowledgeBaseResult:
        """Orquesta la generación de la base de conocimiento para un documento."""
```
- **Precondiciones**: `document.pipeline_id.strip()` y `document.pmid.strip()` deben ser no vacíos; de lo contrario, lanza `InvalidDocumentError`.
- **Postcondiciones**: Retorna `KnowledgeBaseResult` con `events` (incluyendo simétricos), `synonyms`, `aligned` y `biotypes`.

### `GetHelloUseCase` (`src/application/use_cases/get_hello_use_case.py`)
```python
class GetHelloUseCase(ABC):
    @abstractmethod
    def execute(self) -> HelloMessage:
        """Obtiene el mensaje de estado del servicio."""
```

## 2. Servicios del Bounded Context (`src/application/services/knowledge_base/`)

- `EntityNormalizationService.normalize(document: PubTatorDocument, abstract: str) -> NormalizedEntitiesResult`
- `EventExtractionService.extract(document: PubTatorDocument, abstract: str, normalized: NormalizedEntitiesResult) -> tuple[ExtractedEventRecord, ...]` (inyecta `SentenceTokenizerPort`)
- `EventExtractionService.to_kb_events(records: tuple[ExtractedEventRecord, ...]) -> tuple[KbEvent, ...]`
- `SynonymAggregationService.aggregate(records: tuple[ExtractedEventRecord, ...], entities_by_name: dict[str, tuple[EntityMention, ...]]) -> dict[str, tuple[str, ...]]`
- `AlignmentReportService.build_default_alignment() -> AlignmentResult`

## 3. Adaptador NLP (`src/infrastructure/adapters/nlp/`)

- `NltkSentenceTokenizerAdapter(SentenceTokenizerPort)`:
  - `tokenize(self, text: str) -> list[str]`
  - Traduce errores de `nltk.sent_tokenize` (como `LookupError`) a `TokenizationError` con `raise TokenizationError(...) from exc`.
