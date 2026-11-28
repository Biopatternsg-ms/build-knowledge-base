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
from functools import lru_cache

from src.application.services.knowledge_base import (
    AlignmentReportService,
    EntityNormalizationService,
    EventExtractionService,
    SynonymAggregationService,
)
from src.application.use_cases import GenerateKbUseCase, GetHelloUseCase
from src.application.use_cases.impl import GenerateKbUseCaseImpl, GetHelloUseCaseImpl
from src.infrastructure.adapters.nlp import NltkSentenceTokenizerAdapter
from src.infrastructure.config.settings import Settings
from src.infrastructure.repositories.mock_hello_repository import MockHelloRepository


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """1. Settings: carga única de configuración tipada."""
    return Settings()


@lru_cache(maxsize=1)
def get_sentence_tokenizer_adapter() -> NltkSentenceTokenizerAdapter:
    """2. Driven Adapter: segmentador de oraciones."""
    return NltkSentenceTokenizerAdapter()


@lru_cache(maxsize=1)
def get_hello_repository() -> MockHelloRepository:
    """2. Driven Adapter: repositorio de saludo."""
    return MockHelloRepository()


def get_generate_kb_use_case() -> GenerateKbUseCase:
    """3-4. Context Services -> Use Case: generación de base de conocimiento."""
    tokenizer = get_sentence_tokenizer_adapter()
    return GenerateKbUseCaseImpl(
        entity_normalization_service=EntityNormalizationService(),
        event_extraction_service=EventExtractionService(tokenizer),
        synonym_aggregation_service=SynonymAggregationService(),
        alignment_report_service=AlignmentReportService(),
    )


def get_hello_use_case() -> GetHelloUseCase:
    """4. Use Case: consulta de estado del servicio."""
    return GetHelloUseCaseImpl(get_hello_repository())
