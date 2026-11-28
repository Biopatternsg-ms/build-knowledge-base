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
from src.application.services.knowledge_base.models import (
    EntityMention,
    NormalizedEntitiesResult,
)
from src.domain.models.knowledge_base import Biotype
from src.domain.models.pubtator import PubTatorDocument

BIOTYPE_MAP: dict[str, Biotype] = {
    "gene": Biotype.PROTEIN,
    "chemical": Biotype.LIGAND,
    "disease": Biotype.DISEASE,
    "variant": Biotype.VARIANT,
    "species": Biotype.SPECIES,
    "cellline": Biotype.CELLLINE,
}


def normalize_token(value: str) -> str:
    """Escapa comillas simples y convierte a mayúsculas para formato Prolog/KB."""
    return value.replace("'", "\\'").upper()


class EntityNormalizationService:
    """Normaliza entidades anotadas, sus menciones en texto y sus biotipos."""

    def normalize(
        self,
        document: PubTatorDocument,
        abstract: str,
    ) -> NormalizedEntitiesResult:
        """Construye el mapa de menciones, accesiones y biotipos del documento."""
        entities_by_name: dict[str, list[EntityMention]] = {}
        accession_to_name: dict[str, str] = {}
        biotypes: dict[str, Biotype] = {}

        for obj in document.objects:
            std_name = normalize_token(obj.name)
            accession_to_name[obj.accession] = std_name
            accession_to_name[obj.accession.upper()] = std_name

            for loc in obj.locations:
                end = loc.offset + loc.length
                mention = EntityMention(
                    entity_id=std_name,
                    start=loc.offset,
                    end=end,
                    text=normalize_token(abstract[loc.offset:end]),
                    name=std_name,
                    entity_type=obj.type,
                    biotype=obj.biotype,
                    pubmed_id=document.pmid,
                )
                if std_name not in entities_by_name:
                    entities_by_name[std_name] = [mention]
                    mapped_biotype = BIOTYPE_MAP.get(obj.biotype.lower())
                    if mapped_biotype is not None:
                        biotypes[std_name] = mapped_biotype
                else:
                    entities_by_name[std_name].append(mention)

        frozen_entities = {
            name: tuple(mentions) for name, mentions in entities_by_name.items()
        }
        return NormalizedEntitiesResult(
            entities_by_name=frozen_entities,
            accession_to_name=accession_to_name,
            biotypes=biotypes,
        )
