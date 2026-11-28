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
import importlib
import sys
import types
import unittest
from unittest.mock import MagicMock, patch

from src.domain.exceptions import TokenizationError


class TestNltkSentenceTokenizerAdapter(unittest.TestCase):
    """Pruebas unitarias para NltkSentenceTokenizerAdapter."""

    def _load_adapter_class(self, sent_tokenize_mock: MagicMock) -> type:
        fake_nltk = types.ModuleType("nltk")
        fake_nltk.sent_tokenize = sent_tokenize_mock  # type: ignore[attr-defined]
        with patch.dict(sys.modules, {"nltk": fake_nltk}):
            module = importlib.import_module(
                "src.infrastructure.adapters.nlp.nltk_sentence_tokenizer_adapter"
            )
            importlib.reload(module)
            return module.NltkSentenceTokenizerAdapter

    def test_tokenize_returns_sentences_for_non_empty_text(self) -> None:
        # Arrange
        mock_fn = MagicMock(return_value=["First sentence.", "Second sentence."])
        adapter_cls = self._load_adapter_class(mock_fn)
        adapter = adapter_cls()

        # Act
        result = adapter.tokenize("First sentence. Second sentence.")

        # Assert
        self.assertEqual(result, ["First sentence.", "Second sentence."])
        mock_fn.assert_called_once_with("First sentence. Second sentence.")

    def test_tokenize_returns_empty_list_for_blank_text(self) -> None:
        # Arrange
        mock_fn = MagicMock()
        adapter_cls = self._load_adapter_class(mock_fn)
        adapter = adapter_cls()

        # Act
        result = adapter.tokenize("   \n  ")

        # Assert
        self.assertEqual(result, [])
        mock_fn.assert_not_called()

    def test_tokenize_translates_lookup_error_to_tokenization_error(self) -> None:
        # Arrange
        root_cause = LookupError("Resource punkt not found.")
        mock_fn = MagicMock(side_effect=root_cause)
        adapter_cls = self._load_adapter_class(mock_fn)
        adapter = adapter_cls()

        # Act & Assert
        with self.assertRaises(TokenizationError) as ctx:
            adapter.tokenize("Some text.")
        self.assertIs(ctx.exception.__cause__, root_cause)
