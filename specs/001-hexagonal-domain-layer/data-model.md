# Data Model: Capa de Dominio Pura (`src/domain/models/`)

**Feature**: `001-hexagonal-domain-layer` | **Date**: 2026-11-28

Todos los modelos se implementan como `@dataclass(frozen=True)` o `Enum` sin dependencias externas ni argumentos mutables por defecto.

---

## 1. Modelos de Documento PubTator (`src/domain/models/pubtator.py`)

### `Location`
Representa el desplazamiento y longitud de una anotación dentro del texto.
- `length: int`
- `offset: int`

### `PubTatorObject`
Entidad biomédica anotada dentro de un documento científico.
- `accession: str`
- `biotype: str`
- `identifier: str`
- `locations: tuple[Location, ...]`
- `name: str`
- `normalized_id: str` *(mapeado desde `normalizedId` en la frontera de infraestructura)*
- `text: str`
- `type: str`

### `PubTatorEvent`
Relación anotada entre dos entidades del documento.
- `relation_type: str` *(mapeado desde `relationType` en la frontera de infraestructura)*
- `role1: str`
- `role2: str`

### `PubTatorDocument`
Raíz agregada del documento científico de entrada.
- `pipeline_id: str` *(obligatorio; mapeado desde `pipelineId` en la frontera de infraestructura)*
- `pmid: str`
- `title: str`
- `text: str`
- `objects: tuple[PubTatorObject, ...]`
- `events: tuple[PubTatorEvent, ...]`

**Reglas de validación / invariantes**:
- Inmutabilidad garantizada (`frozen=True` + `tuple` para colecciones).
- `pipeline_id` y `pmid` identifican el contexto de ejecución y publicación; documentos sin estos campos o estructuralmente inválidos pueden ser rechazados con `InvalidDocumentError`.

---

## 2. Modelos de Base de Conocimiento (`src/domain/models/knowledge_base.py`)

### `Biotype` (`Enum` de tipo `str`)
Catálogo cerrado de biotipos biológicos soportados:
- `PROTEIN = "protein"`
- `LIGAND = "ligand"`
- `DISEASE = "disease"`
- `VARIANT = "variant"`
- `SPECIES = "species"`
- `CELLLINE = "cellline"`

### `KbRelation`
Componentes estructurados de una relación en la base de conocimiento.
- `first: str`
- `relation: str`
- `second: str`

### `KbEvent`
Evento de la base de conocimiento con trazabilidad a publicaciones y oraciones.
- `event: KbRelation`
- `pubmed_ids: tuple[str, ...]`
- `sentences: tuple[tuple[str, str], ...]` *(pares `(oración, pubmed_id)`)*

### `AlignmentCollection`
Colección inmutable de términos alineados o no alineados junto con su conteo.
- `items: tuple[str, ...]`
- `count: int`

### `AlignmentResult`
Resultado completo del proceso de alineamiento de entidades.
- `aligned: AlignmentCollection`
- `no_aligned: AlignmentCollection`
- `aligned_as: tuple[tuple[str, str], ...]`
- `aligned_objs: dict[str, tuple[str, ...]]` *(o estructura inmutable equivalente sin mutación externa)*
- `no_aligned_objs: dict[str, tuple[str, ...]]`

### `KnowledgeBaseResult`
Resultado tipado integral de la generación de base de conocimiento.
- `pipeline_id: str`
- `pmid: str`
- `events: tuple[KbEvent, ...]`
- `synonyms: dict[str, tuple[str, ...]]`
- `aligned: AlignmentResult`
- `biotypes: dict[str, Biotype | str]`

---

## 3. Modelo de Estado / Saludo (`src/domain/models/hello.py`)

### `HelloMessage`
Mensaje estructurado de verificación de estado del servicio.
- `message: str`
- `version: str`
- `status: str`
