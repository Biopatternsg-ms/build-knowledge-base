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
import unittest

from src.application.services.knowledge_base.models import (
    EntityMention,
    ExtractedEventRecord,
)
from src.application.services.knowledge_base.synonym_aggregation_service import (
    SynonymAggregationService,
)


class TestSynonymAggregationService(unittest.TestCase):
    """Pruebas unitarias para SynonymAggregationService."""

    def test_aggregates_synonyms_only_for_event_participants(self) -> None:
        # Arrange
        service = SynonymAggregationService()
        records = (
            ExtractedEventRecord(
                subject="TP53",
                relation="association",
                object_name="MDM2",
                pubmed_ids=("1",),
                sentences=(("TP53 MDM2", "1"),),
                is_symmetric=False,
            ),
        )
        entities_by_name = {
            "TP53": (
                EntityMention("TP53", 0, 3, "P53", "TP53", "Gene", "gene", "1"),
            ),
            "MDM2": (
                EntityMention("MDM2", 4, 8, "MDM2", "MDM2", "Gene", "gene", "1"),
            ),
            "UNUSED": (
                EntityMention("UNUSED", 9, 15, "UNUSED", "UNUSED", "Gene", "gene", "1"),
            ),
        }

        # Act
        synonyms = service.aggregate(records, entities_by_name)

        # Assert
        self.assertEqual(synonyms["TP53"], ("TP53", "P53"))
        self.assertEqual(synonyms["MDM2"], ("MDM2",))
        self.assertNotIn("UNUSED", synonyms)
