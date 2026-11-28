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
import nltk

from src.domain.exceptions import TokenizationError
from src.domain.ports.sentence_tokenizer_port import SentenceTokenizerPort


class NltkSentenceTokenizerAdapter(SentenceTokenizerPort):
    """Adaptador de salida para segmentación de oraciones usando NLTK."""

    def tokenize(self, text: str) -> list[str]:
        """Segmenta el texto en oraciones o retorna lista vacía si está en blanco."""
        if not text.strip():
            return []

        try:
            return list(nltk.sent_tokenize(text))
        except Exception as exc:
            raise TokenizationError(
                "Error al segmentar el texto en oraciones con NLTK."
            ) from exc
