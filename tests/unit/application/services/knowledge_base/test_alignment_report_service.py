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

from src.application.services.knowledge_base.alignment_report_service import (
    AlignmentReportService,
)


class TestAlignmentReportService(unittest.TestCase):
    """Pruebas unitarias para AlignmentReportService."""

    def test_builds_default_alignment_result(self) -> None:
        # Arrange
        service = AlignmentReportService()

        # Act
        result = service.build_default_alignment()

        # Assert
        self.assertEqual(result.aligned.items, ("none",))
        self.assertEqual(result.no_aligned.items, ("none",))
        self.assertEqual(result.aligned_as, (("none", "none"),))
        self.assertEqual(result.aligned_objs, {})
        self.assertEqual(result.no_aligned_objs, {})
