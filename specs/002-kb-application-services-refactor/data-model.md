# Data Model: Estructuras Intermedias del Bounded Context `knowledge_base`

**Feature**: `002-kb-application-services-refactor` | **Date**: 2026-11-28

Además de los modelos de dominio ya existentes en `src/domain/models/` (`PubTatorDocument`, `Biotype`, `KbRelation`, `KbEvent`, `AlignmentCollection`, `AlignmentResult`, `KnowledgeBaseResult`, `HelloMessage`), los servicios bajo `src/application/services/knowledge_base/` utilizan estructuras tipadas e inmutables para intercambiar datos entre etapas:

## 1. `EntityMention` (`@dataclass(frozen=True)`)
Representa una mención normalizada de una entidad dentro del resumen (`title + "\n" + text`).
- `entity_id: str` (`std_name`)
- `start: int` (`loc.offset`)
- `end: int` (`loc.offset + loc.length`)
- `text: str` (`abstract[start:end]` normalizado)
- `name: str` (`std_name`)
- `entity_type: str` (`obj.type`)
- `biotype: str` (`obj.biotype`)
- `pubmed_id: str`

## 2. `NormalizedEntitiesResult` (`@dataclass(frozen=True)`)
Resultado consolidado de `EntityNormalizationService.normalize(document, abstract)`.
- `entities_by_name: dict[str, tuple[EntityMention, ...]]`
- `accession_to_name: dict[str, str]`
- `biotypes: dict[str, Biotype]`

## 3. `ExtractedEventRecord` (`@dataclass(frozen=True)`)
Registro interno deduplicado producido por `EventExtractionService` antes de construir `KbEvent` y expandir sinónimos/simetrías.
- `subject: str`
- `relation: str`
- `object_name: str`
- `pubmed_ids: tuple[str, ...]`
- `sentences: tuple[tuple[str, str], ...]`
- `is_symmetric: bool` (`relation in {"positive_correlation", "negative_correlation"}`)
