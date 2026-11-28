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

from src.application.use_cases import GetHelloUseCase
from src.infrastructure.container import get_hello_use_case
from src.infrastructure.delivery.rest.dtos import HelloResponseDto

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/hello", response_model=HelloResponseDto)
def read_hello(
    use_case: GetHelloUseCase = Depends(get_hello_use_case),
) -> HelloResponseDto:
    """Consulta el estado de salud del servicio."""
    logger.info("GET /hello")
    hello_msg = use_case.execute()
    return HelloResponseDto.from_domain(hello_msg)
