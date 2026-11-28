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

from src.domain.models.knowledge_base import Biotype


@dataclass(frozen=True)
class EntityMention:
    """Mención normalizada de una entidad dentro del texto científico."""

    entity_id: str
    start: int
    end: int
    text: str
    name: str
    entity_type: str
    biotype: str
    pubmed_id: str


@dataclass(frozen=True)
class NormalizedEntitiesResult:
    """Resultado consolidado de la normalización de entidades de un documento."""

    entities_by_name: dict[str, tuple[EntityMention, ...]]
    accession_to_name: dict[str, str]
    biotypes: dict[str, Biotype]


@dataclass(frozen=True)
class ExtractedEventRecord:
    """Registro deduplicado de un evento extraído antes de construir la salida KB."""

    subject: str
    relation: str
    object_name: str
    pubmed_ids: tuple[str, ...]
    sentences: tuple[tuple[str, str], ...]
    is_symmetric: bool
