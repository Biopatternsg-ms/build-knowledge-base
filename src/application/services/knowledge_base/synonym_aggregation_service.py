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
    ExtractedEventRecord,
)


class SynonymAggregationService:
    """Consolida los sinónimos únicos de las entidades participantes en eventos."""

    def aggregate(
        self,
        records: tuple[ExtractedEventRecord, ...],
        entities_by_name: dict[str, tuple[EntityMention, ...]],
    ) -> dict[str, tuple[str, ...]]:
        """Construye el diccionario de sinónimos únicamente para entidades con eventos."""
        synonyms: dict[str, tuple[str, ...]] = {}

        for record in records:
            for participant in (record.subject, record.object_name):
                if participant not in synonyms:
                    synonyms[participant] = self._collect_synonyms(
                        participant, entities_by_name.get(participant, ())
                    )

        return synonyms

    @staticmethod
    def _collect_synonyms(
        canonical_name: str,
        mentions: tuple[EntityMention, ...],
    ) -> tuple[str, ...]:
        names: list[str] = [canonical_name]
        for mention in mentions:
            for candidate in (mention.name, mention.entity_id, mention.text):
                if candidate not in names:
                    names.append(candidate)
        return tuple(names)
