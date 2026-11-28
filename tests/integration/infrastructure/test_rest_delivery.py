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
    and importlib.util.find_spec("pydantic_settings") is not None
    and importlib.util.find_spec("nltk") is not None
)


@unittest.skipUnless(HAS_WEB_DEPS, "FastAPI/dependencias web no instaladas en el host")
class TestRestDelivery(unittest.TestCase):
    """Pruebas de integración para controladores REST y mapeo de excepciones."""

    def test_hello_and_domain_exception_handlers(self) -> None:
        from fastapi.testclient import TestClient

        from main import app
        from src.domain.exceptions import InvalidDocumentError
        from src.domain.models.knowledge_base import KnowledgeBaseResult
        from src.domain.models.pubtator import PubTatorDocument
        from src.infrastructure.container import get_generate_kb_use_case

        client = TestClient(app)

        hello_resp = client.get("/hello")
        self.assertEqual(hello_resp.status_code, 200)
        self.assertEqual(hello_resp.json()["status"], "active")

        class _FailingUseCase:
            def execute(self, document: PubTatorDocument) -> KnowledgeBaseResult:
                raise InvalidDocumentError("pipeline_id inválido")

        app.dependency_overrides[get_generate_kb_use_case] = lambda: _FailingUseCase()
        try:
            err_resp = client.post(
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
            self.assertEqual(err_resp.status_code, 400)
        finally:
            app.dependency_overrides.clear()
