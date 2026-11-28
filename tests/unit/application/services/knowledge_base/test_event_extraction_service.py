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

from src.application.services.knowledge_base.event_extraction_service import (
    EventExtractionService,
)
from src.application.services.knowledge_base.models import (
    EntityMention,
    NormalizedEntitiesResult,
)
from src.domain.models.pubtator import PubTatorDocument, PubTatorEvent
from src.domain.ports.sentence_tokenizer_port import SentenceTokenizerPort


class _StubTokenizer(SentenceTokenizerPort):
    def tokenize(self, text: str) -> list[str]:
        return [s.strip() for s in text.split(".") if s.strip()]


class TestEventExtractionService(unittest.TestCase):
    """Pruebas unitarias para EventExtractionService."""

    def test_extracts_deduplicates_and_handles_symmetric_relations(self) -> None:
        # Arrange
        service = EventExtractionService(_StubTokenizer())
        abstract = "TP53 activates P21. Unrelated sentence."
        doc = PubTatorDocument(
            pipeline_id="pipe-1",
            pmid="100",
            title="TP53 activates P21",
            text="Unrelated sentence.",
            objects=(),
            events=(
                PubTatorEvent(relation_type="positive_correlation", role1="acc1", role2="acc2"),
                PubTatorEvent(relation_type="positive_correlation", role1="acc1", role2="acc2"),
            ),
        )
        normalized = NormalizedEntitiesResult(
            entities_by_name={
                "TP53": (
                    EntityMention("TP53", 0, 4, "TP53", "TP53", "Gene", "gene", "100"),
                ),
                "P21": (
                    EntityMention("P21", 15, 18, "P21", "P21", "Gene", "gene", "100"),
                ),
            },
            accession_to_name={"acc1": "TP53", "acc2": "P21"},
            biotypes={},
        )

        # Act
        records = service.extract(doc, abstract, normalized)
        kb_events = service.to_kb_events(records)

        # Assert
        self.assertEqual(len(records), 1)
        self.assertTrue(records[0].is_symmetric)
        self.assertEqual(records[0].sentences, (("TP53 activates P21", "100"),))
        self.assertEqual(len(kb_events), 2)
        self.assertEqual(kb_events[0].event.first, "TP53")
        self.assertEqual(kb_events[0].event.second, "P21")
        self.assertEqual(kb_events[1].event.first, "P21")
        self.assertEqual(kb_events[1].event.second, "TP53")

    def test_falls_back_to_full_abstract_when_no_sentence_matches_both(self) -> None:
        # Arrange
        service = EventExtractionService(_StubTokenizer())
        abstract = "TP53 is a gene. P21 is another gene."
        doc = PubTatorDocument(
            pipeline_id="pipe-1",
            pmid="200",
            title="TP53 is a gene.",
            text="P21 is another gene.",
            objects=(),
            events=(PubTatorEvent(relation_type="association", role1="acc1", role2="acc2"),),
        )
        normalized = NormalizedEntitiesResult(
            entities_by_name={
                "TP53": (EntityMention("TP53", 0, 4, "TP53", "TP53", "Gene", "gene", "200"),),
                "P21": (EntityMention("P21", 16, 19, "P21", "P21", "Gene", "gene", "200"),),
            },
            accession_to_name={"acc1": "TP53", "acc2": "P21"},
            biotypes={},
        )

        # Act
        records = service.extract(doc, abstract, normalized)

        # Assert
        self.assertEqual(records[0].sentences, ((abstract, "200"),))
