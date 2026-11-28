# Data Model: Configuración y DTOs de Transporte REST

**Feature**: `003-delivery-container-and-settings` | **Date**: 2026-11-28

## 1. Configuración Tipada (`src/infrastructure/config/settings.py`)

### `Settings(BaseSettings)`
- `app_name: str = "Build Knowledge Base Service"`
- `app_version: str = "1.0.0"`
- `app_port: int = 8000`
- `log_level: str = "INFO"`
- `nltk_auto_download: bool = False`

## 2. DTOs de Transporte KB (`src/infrastructure/delivery/rest/dtos/kb_dtos.py`)

- `LocationDto`: `length: int`, `offset: int`, `to_domain() -> Location`
- `PubTatorObjectDto`: `accession`, `biotype`, `identifier`, `locations: list[LocationDto]`, `name`, `normalizedId`, `text`, `type`, `to_domain() -> PubTatorObject`
- `PubTatorEventDto`: `relationType`, `role1`, `role2`, `to_domain() -> PubTatorEvent`
- `PubTatorDocumentRequest`: `pipelineId`, `pmid`, `title`, `text`, `objects: list[PubTatorObjectDto]`, `events: list[PubTatorEventDto]`, `to_domain() -> PubTatorDocument`
- `KbRelationDto`: `first: str`, `relation: str`, `second: str`
- `KbEventResponseDto`: `event: KbRelationDto`, `pubmedIds: list[str]`
- `AlignedResponseDto`: `aligned: list[str]`, `no_aligned: list[str]`, `aligned_as: list[list[str]]`, `aligned_objs: dict[str, Any]`, `no_aligned_objs: dict[str, Any]`
- `GenerateKbResponseDto`: `pipelineId`, `pmid`, `events: list[KbEventResponseDto]`, `synonyms: dict[str, list[str]]`, `aligned: AlignedResponseDto`, `biotypes: dict[str, str]`, con método `@classmethod def from_domain(cls, result: KnowledgeBaseResult) -> GenerateKbResponseDto`
- `UploadKbResponseDto`: `status: str`, `pipelineId: str`, `filename: str`, `sizeBytes: int` *(para rutas deprecadas de almacenamiento)*

## 3. DTOs de Salud (`src/infrastructure/delivery/rest/dtos/health_dtos.py`)

- `HelloResponseDto`: `message: str`, `version: str`, `status: str`, con método `@classmethod def from_domain(cls, msg: HelloMessage) -> HelloResponseDto`
