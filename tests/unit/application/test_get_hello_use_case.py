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

from src.application.use_cases.impl.get_hello_use_case_impl import GetHelloUseCaseImpl
from src.domain.models.hello import HelloMessage
from src.domain.ports.hello_repository_port import HelloRepositoryPort


class _StubHelloRepository(HelloRepositoryPort):
    def get_hello_message(self) -> HelloMessage:
        return HelloMessage(message="hello", version="1.0.0", status="active")


class TestGetHelloUseCase(unittest.TestCase):
    """Pruebas unitarias para GetHelloUseCaseImpl."""

    def test_execute_returns_hello_message_from_repository(self) -> None:
        # Arrange
        use_case = GetHelloUseCaseImpl(_StubHelloRepository())

        # Act
        result = use_case.execute()

        # Assert
        self.assertEqual(result.message, "hello")
        self.assertEqual(result.version, "1.0.0")
        self.assertEqual(result.status, "active")
