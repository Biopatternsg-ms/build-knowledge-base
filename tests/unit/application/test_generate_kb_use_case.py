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

from src.application.services.knowledge_base import (
    AlignmentReportService,
    EntityNormalizationService,
    EventExtractionService,
    SynonymAggregationService,
)
from src.application.use_cases.impl.generate_kb_use_case_impl import (
    GenerateKbUseCaseImpl,
)
from src.domain.exceptions import InvalidDocumentError
from src.domain.models.knowledge_base import Biotype, KnowledgeBaseResult
from src.domain.models.pubtator import (
    Location,
    PubTatorDocument,
    PubTatorEvent,
    PubTatorObject,
)
from src.domain.ports.sentence_tokenizer_port import SentenceTokenizerPort


class _StubTokenizer(SentenceTokenizerPort):
    def tokenize(self, text: str) -> list[str]:
        return [s.strip() for s in text.replace("\n", ". ").split(".") if s.strip()]


class TestGenerateKbUseCase(unittest.TestCase):
    """Pruebas unitarias para GenerateKbUseCaseImpl."""

    def _build_use_case(self) -> GenerateKbUseCaseImpl:
        return GenerateKbUseCaseImpl(
            entity_normalization_service=EntityNormalizationService(),
            event_extraction_service=EventExtractionService(_StubTokenizer()),
            synonym_aggregation_service=SynonymAggregationService(),
            alignment_report_service=AlignmentReportService(),
        )

    def test_execute_orchestrates_services_and_returns_typed_result(self) -> None:
        # Arrange
        use_case = self._build_use_case()
        title = "TP53 and Aspirin"
        text = "TP53 correlates with Aspirin."
        # "TP53" at 17..21, "Aspirin" at 38..45
        doc = PubTatorDocument(
            pipeline_id="pipe-100",
            pmid="55555",
            title=title,
            text=text,
            objects=(
                PubTatorObject(
                    accession="acc1",
                    biotype="gene",
                    identifier="7157",
                    locations=(Location(offset=17, length=4),),
                    name="TP53",
                    normalized_id="7157",
                    text="TP53",
                    type="Gene",
                ),
                PubTatorObject(
                    accession="acc2",
                    biotype="chemical",
                    identifier="D001241",
                    locations=(Location(offset=38, length=7),),
                    name="Aspirin",
                    normalized_id="D001241",
                    text="Aspirin",
                    type="Chemical",
                ),
            ),
            events=(
                PubTatorEvent(
                    relation_type="positive_correlation",
                    role1="acc1",
                    role2="acc2",
                ),
            ),
        )

        # Act
        result = use_case.execute(doc)

        # Assert
        self.assertIsInstance(result, KnowledgeBaseResult)
        self.assertEqual(result.pipeline_id, "pipe-100")
        self.assertEqual(result.pmid, "55555")
        self.assertEqual(len(result.events), 2)
        self.assertEqual(result.events[0].event.first, "TP53")
        self.assertEqual(result.events[1].event.first, "ASPIRIN")
        self.assertEqual(result.biotypes["TP53"], Biotype.PROTEIN)
        self.assertEqual(result.biotypes["ASPIRIN"], Biotype.LIGAND)
        self.assertEqual(result.synonyms["TP53"], ("TP53",))
        self.assertEqual(result.aligned.aligned.items, ("none",))

    def test_execute_raises_invalid_document_error_when_pipeline_or_pmid_empty(
        self,
    ) -> None:
        # Arrange
        use_case = self._build_use_case()
        invalid_doc = PubTatorDocument(
            pipeline_id="   ",
            pmid="123",
            title="t",
            text="x",
            objects=(),
            events=(),
        )

        # Act & Assert
        with self.assertRaises(InvalidDocumentError):
            use_case.execute(invalid_doc)
