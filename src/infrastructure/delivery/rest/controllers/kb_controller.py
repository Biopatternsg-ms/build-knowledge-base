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

from fastapi import APIRouter, Depends

from src.application.use_cases import GenerateKbUseCase
from src.infrastructure.container import get_generate_kb_use_case
from src.infrastructure.delivery.rest.dtos import (
    GenerateKbResponseDto,
    PubTatorDocumentRequest,
)

logger = logging.getLogger(__name__)
router = APIRouter()


def _sanitize_for_log(value: str | None) -> str:
    """Elimina saltos de línea para prevenir Log Injection (CWE-117)."""
    if value is None:
        return ""
    return value.replace("\r", "").replace("\n", "")


@router.post("/generate-kb", response_model=GenerateKbResponseDto)
def generate_kb(
    document: PubTatorDocumentRequest,
    use_case: GenerateKbUseCase = Depends(get_generate_kb_use_case),
) -> GenerateKbResponseDto:
    """Genera la base de conocimiento a partir de un documento PubTator."""
    domain_document = document.to_domain()
    logger.info(
        "POST /generate-kb — pmid=%s, pipelineId=%s",
        _sanitize_for_log(domain_document.pmid),
        _sanitize_for_log(domain_document.pipeline_id),
    )
    result = use_case.execute(domain_document)
    return GenerateKbResponseDto.from_domain(result)
