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

from src.domain.exceptions import DomainError, InvalidDocumentError, TokenizationError
from src.domain.models.hello import HelloMessage
from src.domain.ports import HelloRepositoryPort, SentenceTokenizerPort


class _InMemoryTokenizer(SentenceTokenizerPort):
    """Implementación en memoria para validar el contrato SentenceTokenizerPort."""

    def tokenize(self, text: str) -> list[str]:
        if not text.strip():
            return []
        return [part.strip() for part in text.split(".") if part.strip()]


class _InMemoryHelloRepository(HelloRepositoryPort):
    """Implementación en memoria para validar el contrato HelloRepositoryPort."""

    def get_hello_message(self) -> HelloMessage:
        return HelloMessage(message="hello", version="1.0.0", status="active")


class TestDomainExceptionsAndPorts(unittest.TestCase):
    """Pruebas unitarias para excepciones de dominio y contratos abstractos."""

    def test_exception_hierarchy(self) -> None:
        # Arrange
        doc_err = InvalidDocumentError("Missing pipeline_id")
        tok_err = TokenizationError("Failed to split sentences")

        # Act & Assert
        self.assertIsInstance(doc_err, DomainError)
        self.assertIsInstance(doc_err, Exception)
        self.assertIsInstance(tok_err, DomainError)
        self.assertEqual(str(doc_err), "Missing pipeline_id")
        self.assertEqual(str(tok_err), "Failed to split sentences")

    def test_ports_cannot_be_instantiated_directly(self) -> None:
        # Act & Assert
        with self.assertRaises(TypeError):
            SentenceTokenizerPort()  # type: ignore[abstract]
        with self.assertRaises(TypeError):
            HelloRepositoryPort()  # type: ignore[abstract]

    def test_sentence_tokenizer_port_contract(self) -> None:
        # Arrange
        tokenizer = _InMemoryTokenizer()

        # Act
        result = tokenizer.tokenize("First sentence. Second sentence.")
        empty_result = tokenizer.tokenize("   ")

        # Assert
        self.assertEqual(result, ["First sentence", "Second sentence"])
        self.assertEqual(empty_result, [])

    def test_hello_repository_port_contract(self) -> None:
        # Arrange
        repo = _InMemoryHelloRepository()

        # Act
        hello = repo.get_hello_message()

        # Assert
        self.assertIsInstance(hello, HelloMessage)
        self.assertEqual(hello.message, "hello")
