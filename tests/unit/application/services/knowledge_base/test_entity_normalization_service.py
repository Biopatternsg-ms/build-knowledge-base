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

from src.application.services.knowledge_base.entity_normalization_service import (
    EntityNormalizationService,
)
from src.domain.models.knowledge_base import Biotype
from src.domain.models.pubtator import Location, PubTatorDocument, PubTatorObject


class TestEntityNormalizationService(unittest.TestCase):
    """Pruebas unitarias para EntityNormalizationService."""

    def test_normalizes_names_quotes_mentions_and_biotypes(self) -> None:
        # Arrange
        service = EntityNormalizationService()
        title = "Gene's Study"
        text = "TP53 binds Aspirin."
        abstract = f"{title}\n{text}"
        # "TP53" starts at len("Gene's Study\n") = 13, length = 4
        # "Aspirin" starts at 24, length = 7
        doc = PubTatorDocument(
            pipeline_id="pipe-1",
            pmid="12345",
            title=title,
            text=text,
            objects=(
                PubTatorObject(
                    accession="acc_1",
                    biotype="gene",
                    identifier="7157",
                    locations=(Location(offset=13, length=4),),
                    name="tp'53",
                    normalized_id="7157",
                    text="TP53",
                    type="Gene",
                ),
                PubTatorObject(
                    accession="acc_2",
                    biotype="chemical",
                    identifier="D001241",
                    locations=(Location(offset=24, length=7),),
                    name="aspirin",
                    normalized_id="D001241",
                    text="Aspirin",
                    type="Chemical",
                ),
            ),
            events=(),
        )

        # Act
        result = service.normalize(doc, abstract)

        # Assert
        self.assertEqual(result.accession_to_name["acc_1"], "TP\\'53")
        self.assertEqual(result.accession_to_name["ACC_1"], "TP\\'53")
        self.assertEqual(result.biotypes["TP\\'53"], Biotype.PROTEIN)
        self.assertEqual(result.biotypes["ASPIRIN"], Biotype.LIGAND)
        self.assertEqual(result.entities_by_name["TP\\'53"][0].text, "TP53")
        self.assertEqual(result.entities_by_name["ASPIRIN"][0].text, "ASPIRIN")

    def test_biotype_mapping_and_unknown_biotype_parametrized(self) -> None:
        # Arrange
        service = EntityNormalizationService()
        cases: list[tuple[str, Biotype | None]] = [
            ("gene", Biotype.PROTEIN),
            ("chemical", Biotype.LIGAND),
            ("disease", Biotype.DISEASE),
            ("variant", Biotype.VARIANT),
            ("species", Biotype.SPECIES),
            ("cellline", Biotype.CELLLINE),
            ("unknown_type", None),
        ]

        for raw_biotype, expected in cases:
            with self.subTest(raw_biotype=raw_biotype):
                doc = PubTatorDocument(
                    pipeline_id="pipe-1",
                    pmid="999",
                    title="EntityA",
                    text="",
                    objects=(
                        PubTatorObject(
                            accession="acc_x",
                            biotype=raw_biotype,
                            identifier="id_x",
                            locations=(Location(offset=0, length=7),),
                            name="EntityA",
                            normalized_id="id_x",
                            text="EntityA",
                            type=raw_biotype,
                        ),
                    ),
                    events=(),
                )

                # Act
                result = service.normalize(doc, "EntityA")

                # Assert
                if expected is None:
                    self.assertNotIn("ENTITYA", result.biotypes)
                else:
                    self.assertEqual(result.biotypes["ENTITYA"], expected)
