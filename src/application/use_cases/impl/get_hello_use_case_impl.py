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
from src.application.use_cases.get_hello_use_case import GetHelloUseCase
from src.domain.models.hello import HelloMessage
from src.domain.ports.hello_repository_port import HelloRepositoryPort


class GetHelloUseCaseImpl(GetHelloUseCase):
    """Implementación del caso de uso de consulta de estado del servicio."""

    def __init__(self, hello_repository: HelloRepositoryPort) -> None:
        self._hello_repository = hello_repository

    def execute(self) -> HelloMessage:
        """Obtiene el mensaje de estado desde el repositorio."""
        return self._hello_repository.get_hello_message()
