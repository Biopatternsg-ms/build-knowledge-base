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


@dataclass(frozen=True)
class Location:
    """Posición y longitud de una anotación dentro de un texto científico."""

    length: int
    offset: int


@dataclass(frozen=True)
class PubTatorObject:
    """Entidad biomédica anotada dentro de un documento PubTator."""

    accession: str
    biotype: str
    identifier: str
    locations: tuple[Location, ...]
    name: str
    normalized_id: str
    text: str
    type: str


@dataclass(frozen=True)
class PubTatorEvent:
    """Relación anotada entre dos entidades participantes."""

    relation_type: str
    role1: str
    role2: str


@dataclass(frozen=True)
class PubTatorDocument:
    """Documento científico PubTator asociado a un pipeline y un PMID."""

    pipeline_id: str
    pmid: str
    title: str
    text: str
    objects: tuple[PubTatorObject, ...]
    events: tuple[PubTatorEvent, ...]
