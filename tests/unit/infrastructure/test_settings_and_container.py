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

HAS_DEPS = (
    importlib.util.find_spec("pydantic_settings") is not None
    and importlib.util.find_spec("nltk") is not None
    and importlib.util.find_spec("minio") is not None
)


@unittest.skipUnless(HAS_DEPS, "Dependencias de infraestructura no instaladas en el host")
class TestSettingsAndContainer(unittest.TestCase):
    """Pruebas unitarias para Settings y el Composition Root container.py."""

    def test_settings_defaults_and_container_wiring(self) -> None:
        from src.application.use_cases import GenerateKbUseCase, GetHelloUseCase
        from src.infrastructure.container import (
            get_generate_kb_use_case,
            get_hello_use_case,
            get_settings,
        )

        settings = get_settings()
        self.assertEqual(settings.app_port, 8000)
        self.assertFalse(settings.nltk_auto_download)
        self.assertIsInstance(get_generate_kb_use_case(), GenerateKbUseCase)
        self.assertIsInstance(get_hello_use_case(), GetHelloUseCase)
