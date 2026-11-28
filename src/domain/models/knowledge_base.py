#
# Copyright © 2026 biopatternsg (biopatternsg@gmail.com)
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
from dataclasses import dataclass
from enum import Enum


class Biotype(str, Enum):
    """Catálogo cerrado de biotipos biológicos soportados por el dominio."""

    PROTEIN = "protein"
    LIGAND = "ligand"
    DISEASE = "disease"
    VARIANT = "variant"
    SPECIES = "species"
    CELLLINE = "cellline"


@dataclass(frozen=True)
class KbRelation:
    """Componentes estructurados de una relación en la base de conocimiento."""

    first: str
    relation: str
    second: str


@dataclass(frozen=True)
class KbEvent:
    """Evento de la base de conocimiento con trazabilidad a publicaciones y oraciones."""

    event: KbRelation
    pubmed_ids: tuple[str, ...]
    sentences: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class AlignmentCollection:
    """Colección inmutable de términos alineados o no alineados y su conteo."""

    items: tuple[str, ...]
    count: int


@dataclass(frozen=True)
class AlignmentResult:
    """Resultado completo del proceso de alineamiento de entidades."""

    aligned: AlignmentCollection
    no_aligned: AlignmentCollection
    aligned_as: tuple[tuple[str, str], ...]
    aligned_objs: dict[str, tuple[str, ...]]
    no_aligned_objs: dict[str, tuple[str, ...]]


@dataclass(frozen=True)
class KnowledgeBaseResult:
    """Resultado tipado integral de la generación de una base de conocimiento."""

    pipeline_id: str
    pmid: str
    events: tuple[KbEvent, ...]
    synonyms: dict[str, tuple[str, ...]]
    aligned: AlignmentResult
    biotypes: dict[str, Biotype | str]
