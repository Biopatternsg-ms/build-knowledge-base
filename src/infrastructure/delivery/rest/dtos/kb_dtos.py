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
from typing import Any

from pydantic import BaseModel

from src.domain.models.knowledge_base import KnowledgeBaseResult
from src.domain.models.pubtator import (
    Location,
    PubTatorDocument,
    PubTatorEvent,
    PubTatorObject,
)


class LocationDto(BaseModel):
    """DTO de ubicación de anotación en texto."""

    length: int
    offset: int

    def to_domain(self) -> Location:
        return Location(length=self.length, offset=self.offset)


class PubTatorObjectDto(BaseModel):
    """DTO de entidad anotada PubTator."""

    accession: str
    biotype: str
    identifier: str
    locations: list[LocationDto]
    name: str
    normalizedId: str
    text: str
    type: str

    def to_domain(self) -> PubTatorObject:
        return PubTatorObject(
            accession=self.accession,
            biotype=self.biotype,
            identifier=self.identifier,
            locations=tuple(loc.to_domain() for loc in self.locations),
            name=self.name,
            normalized_id=self.normalizedId,
            text=self.text,
            type=self.type,
        )


class PubTatorEventDto(BaseModel):
    """DTO de evento anotado PubTator."""

    relationType: str
    role1: str
    role2: str

    def to_domain(self) -> PubTatorEvent:
        return PubTatorEvent(
            relation_type=self.relationType,
            role1=self.role1,
            role2=self.role2,
        )


class PubTatorDocumentRequest(BaseModel):
    """DTO de entrada para POST /generate-kb."""

    pipelineId: str
    pmid: str
    title: str
    text: str
    objects: list[PubTatorObjectDto]
    events: list[PubTatorEventDto]

    def to_domain(self) -> PubTatorDocument:
        """Convierte el payload HTTP en una entidad inmutable de dominio."""
        return PubTatorDocument(
            pipeline_id=self.pipelineId,
            pmid=self.pmid,
            title=self.title,
            text=self.text,
            objects=tuple(obj.to_domain() for obj in self.objects),
            events=tuple(ev.to_domain() for ev in self.events),
        )


class KbRelationDto(BaseModel):
    """Componentes estructurados de un evento de la base de conocimiento."""

    first: str
    relation: str
    second: str


class KbEventResponseDto(BaseModel):
    """Evento de la base de conocimiento con sus PubMed IDs asociados."""

    event: KbRelationDto
    pubmedIds: list[str]


class AlignedResponseDto(BaseModel):
    """Estructura equivalente al contenido de aligned.pl."""

    aligned: list[str]
    no_aligned: list[str]
    aligned_as: list[list[str]]
    aligned_objs: dict[str, Any]
    no_aligned_objs: dict[str, Any]


class GenerateKbResponseDto(BaseModel):
    """DTO de respuesta completa del endpoint POST /generate-kb."""

    pipelineId: str
    pmid: str
    events: list[KbEventResponseDto]
    synonyms: dict[str, list[str]]
    aligned: AlignedResponseDto
    biotypes: dict[str, str]

    @classmethod
    def from_domain(cls, result: KnowledgeBaseResult) -> "GenerateKbResponseDto":
        """Mapea el resultado tipado de dominio al contrato JSON HTTP."""
        return cls(
            pipelineId=result.pipeline_id,
            pmid=result.pmid,
            events=[
                KbEventResponseDto(
                    event=KbRelationDto(
                        first=ev.event.first,
                        relation=ev.event.relation,
                        second=ev.event.second,
                    ),
                    pubmedIds=list(ev.pubmed_ids),
                )
                for ev in result.events
            ],
            synonyms={k: list(v) for k, v in result.synonyms.items()},
            aligned=AlignedResponseDto(
                aligned=list(result.aligned.aligned.items),
                no_aligned=list(result.aligned.no_aligned.items),
                aligned_as=[list(pair) for pair in result.aligned.aligned_as],
                aligned_objs={"items": [], "count": 0},
                no_aligned_objs={"items": [], "count": 0},
            ),
            biotypes={
                k: v.value if hasattr(v, "value") else str(v)
                for k, v in result.biotypes.items()
            },
        )


class UploadKbResponseDto(BaseModel):
    """DTO de respuesta para endpoint deprecado de carga KB."""

    status: str
    pipelineId: str
    filename: str
    sizeBytes: int
