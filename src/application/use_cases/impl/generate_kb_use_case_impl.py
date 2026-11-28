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
import logging

from src.application.services.knowledge_base import (
    AlignmentReportService,
    EntityNormalizationService,
    EventExtractionService,
    SynonymAggregationService,
)
from src.application.use_cases.generate_kb_use_case import GenerateKbUseCase
from src.domain.exceptions import InvalidDocumentError
from src.domain.models.knowledge_base import KnowledgeBaseResult
from src.domain.models.pubtator import PubTatorDocument

logger = logging.getLogger(__name__)


class GenerateKbUseCaseImpl(GenerateKbUseCase):
    """Orquestador delgado para la generación de base de conocimiento."""

    def __init__(
        self,
        entity_normalization_service: EntityNormalizationService,
        event_extraction_service: EventExtractionService,
        synonym_aggregation_service: SynonymAggregationService,
        alignment_report_service: AlignmentReportService,
    ) -> None:
        self._entity_normalization_service = entity_normalization_service
        self._event_extraction_service = event_extraction_service
        self._synonym_aggregation_service = synonym_aggregation_service
        self._alignment_report_service = alignment_report_service

    def execute(self, document: PubTatorDocument) -> KnowledgeBaseResult:
        """Valida precondiciones y coordina secuencialmente los servicios KB."""
        if not document.pipeline_id.strip():
            raise InvalidDocumentError("pipeline_id es obligatorio y no puede estar vacío.")
        if not document.pmid.strip():
            raise InvalidDocumentError("pmid es obligatorio y no puede estar vacío.")

        logger.info(
            "Generando KB — pipeline=%s, pmid=%s",
            document.pipeline_id.replace("\r", "").replace("\n", ""),
            document.pmid.replace("\r", "").replace("\n", ""),
        )

        abstract = f"{document.title}\n{document.text}"
        normalized = self._entity_normalization_service.normalize(document, abstract)
        extracted_records = self._event_extraction_service.extract(
            document, abstract, normalized
        )
        kb_events = self._event_extraction_service.to_kb_events(extracted_records)
        synonyms = self._synonym_aggregation_service.aggregate(
            extracted_records, normalized.entities_by_name
        )
        aligned = self._alignment_report_service.build_default_alignment()

        return KnowledgeBaseResult(
            pipeline_id=document.pipeline_id,
            pmid=document.pmid,
            events=kb_events,
            synonyms=synonyms,
            aligned=aligned,
            biotypes=dict(normalized.biotypes),
        )
