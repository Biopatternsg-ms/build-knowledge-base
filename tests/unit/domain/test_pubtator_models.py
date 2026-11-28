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
import ast
from dataclasses import FrozenInstanceError, is_dataclass
from pathlib import Path
import unittest

from src.domain.models.pubtator import (
    Location,
    PubTatorDocument,
    PubTatorEvent,
    PubTatorObject,
)


class TestPubTatorModels(unittest.TestCase):
    """Pruebas unitarias para las entidades inmutables de documentos PubTator."""

    def test_location_is_immutable(self) -> None:
        # Arrange
        location = Location(length=5, offset=10)

        # Act & Assert
        self.assertEqual(location.length, 5)
        self.assertEqual(location.offset, 10)
        with self.assertRaises(FrozenInstanceError):
            location.length = 99  # type: ignore[misc]

    def test_pubtator_object_is_immutable_with_tuple_locations(self) -> None:
        # Arrange
        loc = Location(length=4, offset=0)
        obj = PubTatorObject(
            accession="P12345",
            biotype="protein",
            identifier="123",
            locations=(loc,),
            name="TP53",
            normalized_id="7157",
            text="TP53",
            type="Gene",
        )

        # Act & Assert
        self.assertIsInstance(obj.locations, tuple)
        self.assertEqual(obj.normalized_id, "7157")
        with self.assertRaises(FrozenInstanceError):
            obj.name = "BRCA1"  # type: ignore[misc]

    def test_pubtator_event_is_immutable(self) -> None:
        # Arrange
        event = PubTatorEvent(
            relation_type="positive_correlation",
            role1="123",
            role2="456",
        )

        # Act & Assert
        self.assertEqual(event.relation_type, "positive_correlation")
        with self.assertRaises(FrozenInstanceError):
            event.role1 = "999"  # type: ignore[misc]

    def test_pubtator_document_is_immutable_with_tuple_collections(self) -> None:
        # Arrange
        loc = Location(length=4, offset=0)
        obj = PubTatorObject(
            accession="P12345",
            biotype="protein",
            identifier="123",
            locations=(loc,),
            name="TP53",
            normalized_id="7157",
            text="TP53",
            type="Gene",
        )
        event = PubTatorEvent(
            relation_type="association",
            role1="123",
            role2="456",
        )
        doc = PubTatorDocument(
            pipeline_id="pipe-001",
            pmid="987654",
            title="Sample Title",
            text="TP53 interacts with MDM2.",
            objects=(obj,),
            events=(event,),
        )

        # Act & Assert
        self.assertEqual(doc.pipeline_id, "pipe-001")
        self.assertIsInstance(doc.objects, tuple)
        self.assertIsInstance(doc.events, tuple)
        with self.assertRaises(FrozenInstanceError):
            doc.pmid = "000000"  # type: ignore[misc]

    def test_domain_pubtator_has_no_pydantic_dependency(self) -> None:
        # Arrange
        forbidden = {"pydantic", "fastapi", "nltk", "minio"}
        domain_root = Path(__file__).resolve().parents[3] / "src" / "domain"

        # Act & Assert
        self.assertTrue(is_dataclass(PubTatorDocument))
        self.assertFalse(hasattr(PubTatorDocument, "model_fields"))

        for py_file in domain_root.rglob("*.py"):
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        root_pkg = alias.name.split(".")[0]
                        self.assertNotIn(root_pkg, forbidden, f"{py_file} imports {alias.name}")
                elif isinstance(node, ast.ImportFrom) and node.module:
                    root_pkg = node.module.split(".")[0]
                    self.assertNotIn(root_pkg, forbidden, f"{py_file} imports {node.module}")
                    self.assertFalse(
                        node.module.startswith(("src.application", "src.infrastructure")),
                        f"{py_file} imports {node.module}",
                    )
