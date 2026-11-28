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
class TestHealthController(unittest.TestCase):
    """Pruebas de integración para el controlador GET /hello."""

    def test_get_hello_returns_active_status(self) -> None:
        # Arrange
        from fastapi.testclient import TestClient

        from main import app

        client = TestClient(app)

        # Act
        response = client.get("/hello")
        body = response.json()

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(body["status"], "active")
        self.assertEqual(body["message"], "hello")
        self.assertIn("version", body)
