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
import importlib.util
import unittest

HAS_WEB_DEPS = (
    importlib.util.find_spec("fastapi") is not None
    and importlib.util.find_spec("httpx") is not None
    and importlib.util.find_spec("pydantic_settings") is not None
    and importlib.util.find_spec("nltk") is not None
)


@unittest.skipUnless(HAS_WEB_DEPS, "Dependencias web/httpx no instaladas en el host")
class TestKbController(unittest.TestCase):
    """Pruebas de integración HTTP para POST /generate-kb y rutas retiradas."""

    def test_generate_kb_returns_200_and_expected_contract(self) -> None:
        # Arrange
        from fastapi.testclient import TestClient

        from main import app
        from src.application.services.knowledge_base import (
            AlignmentReportService,
            EntityNormalizationService,
            EventExtractionService,
            SynonymAggregationService,
        )
        from src.application.use_cases.impl import GenerateKbUseCaseImpl
        from src.domain.ports.sentence_tokenizer_port import SentenceTokenizerPort
        from src.infrastructure.container import get_generate_kb_use_case

        class _StubTokenizer(SentenceTokenizerPort):
            def tokenize(self, text: str) -> list[str]:
                return [s.strip() for s in text.split(".") if s.strip()]

        app.dependency_overrides[get_generate_kb_use_case] = lambda: GenerateKbUseCaseImpl(
            entity_normalization_service=EntityNormalizationService(),
            event_extraction_service=EventExtractionService(_StubTokenizer()),
            synonym_aggregation_service=SynonymAggregationService(),
            alignment_report_service=AlignmentReportService(),
        )
        client = TestClient(app)
        payload = {
            "pipelineId": "pipe-int-1",
            "pmid": "12345",
            "title": "TP53 activates P21",
            "text": "TP53 activates P21 in cells.",
            "objects": [
                {
                    "accession": "acc1",
                    "biotype": "gene",
                    "identifier": "7157",
                    "locations": [{"offset": 0, "length": 4}],
                    "name": "TP53",
                    "normalizedId": "7157",
                    "text": "TP53",
                    "type": "Gene",
                },
                {
                    "accession": "acc2",
                    "biotype": "gene",
                    "identifier": "1026",
                    "locations": [{"offset": 15, "length": 3}],
                    "name": "P21",
                    "normalizedId": "1026",
                    "text": "P21",
                    "type": "Gene",
                },
            ],
            "events": [
                {
                    "relationType": "positive_correlation",
                    "role1": "acc1",
                    "role2": "acc2",
                }
            ],
        }

        # Act
        try:
            response = client.post("/generate-kb", json=payload)
            body = response.json()
        finally:
            app.dependency_overrides.clear()

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(body["pipelineId"], "pipe-int-1")
        self.assertEqual(body["pmid"], "12345")
        self.assertEqual(len(body["events"]), 2)
        self.assertIn("synonyms", body)
        self.assertIn("aligned", body)
        self.assertIn("biotypes", body)
        self.assertEqual(body["aligned"]["aligned_objs"], {"items": [], "count": 0})
        self.assertEqual(body["aligned"]["no_aligned_objs"], {"items": [], "count": 0})

    def test_generate_kb_invalid_payload_returns_422(self) -> None:
        # Arrange
        from fastapi.testclient import TestClient

        from main import app

        client = TestClient(app)

        # Act
        response = client.post("/generate-kb", json={"pipelineId": "pipe-1"})

        # Assert
        self.assertEqual(response.status_code, 422)

    def test_generate_kb_empty_pipeline_returns_400(self) -> None:
        # Arrange
        from fastapi.testclient import TestClient

        from main import app

        client = TestClient(app)

        # Act
        response = client.post(
            "/generate-kb",
            json={
                "pipelineId": "",
                "pmid": "1",
                "title": "t",
                "text": "x",
                "objects": [],
                "events": [],
            },
        )

        # Assert
        self.assertEqual(response.status_code, 400)

    def test_retired_pipeline_kb_routes_return_404(self) -> None:
        # Arrange
        from fastapi.testclient import TestClient

        from main import app

        client = TestClient(app)

        # Act & Assert
        self.assertEqual(client.get("/pipeline/p1/kb/kBase.pl").status_code, 404)
        self.assertEqual(client.put("/pipeline/p1/kb/kBase.pl").status_code, 404)
