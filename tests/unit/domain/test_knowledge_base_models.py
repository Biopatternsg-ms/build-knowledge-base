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
from dataclasses import FrozenInstanceError
import unittest

from src.domain.models.knowledge_base import (
    AlignmentCollection,
    AlignmentResult,
    Biotype,
    KbEvent,
    KbRelation,
    KnowledgeBaseResult,
)


class TestKnowledgeBaseModels(unittest.TestCase):
    """Pruebas unitarias para los modelos inmutables de salida de KB."""

    def test_biotype_enum_values(self) -> None:
        # Arrange & Act & Assert
        self.assertEqual(Biotype.PROTEIN.value, "protein")
        self.assertEqual(Biotype.LIGAND.value, "ligand")
        self.assertEqual(Biotype.DISEASE.value, "disease")
        self.assertEqual(Biotype.VARIANT.value, "variant")
        self.assertEqual(Biotype.SPECIES.value, "species")
        self.assertEqual(Biotype.CELLLINE.value, "cellline")
        self.assertEqual(len(Biotype), 6)

    def test_kb_relation_and_event_are_immutable(self) -> None:
        # Arrange
        relation = KbRelation(first="tp53", relation="activates", second="p21")
        event = KbEvent(
            event=relation,
            pubmed_ids=("12345",),
            sentences=(("TP53 activates p21.", "12345"),),
        )

        # Act & Assert
        self.assertEqual(event.event.first, "tp53")
        self.assertIsInstance(event.pubmed_ids, tuple)
        self.assertIsInstance(event.sentences, tuple)
        with self.assertRaises(FrozenInstanceError):
            relation.first = "other"  # type: ignore[misc]
        with self.assertRaises(FrozenInstanceError):
            event.pubmed_ids = ("99999",)  # type: ignore[misc]

    def test_alignment_and_knowledge_base_result_are_immutable(self) -> None:
        # Arrange
        aligned = AlignmentCollection(items=("tp53",), count=1)
        no_aligned = AlignmentCollection(items=("unknown",), count=1)
        alignment_result = AlignmentResult(
            aligned=aligned,
            no_aligned=no_aligned,
            aligned_as=(("tp53", "TP53"),),
            aligned_objs={"tp53": ("TP53",)},
            no_aligned_objs={"unknown": ("UNK",)},
        )
        relation = KbRelation(first="tp53", relation="binds", second="mdm2")
        kb_event = KbEvent(
            event=relation,
            pubmed_ids=("111",),
            sentences=(("TP53 binds MDM2.", "111"),),
        )
        result = KnowledgeBaseResult(
            pipeline_id="pipe-1",
            pmid="111",
            events=(kb_event,),
            synonyms={"tp53": ("p53",)},
            aligned=alignment_result,
            biotypes={"tp53": Biotype.PROTEIN},
        )

        # Act & Assert
        self.assertEqual(result.pipeline_id, "pipe-1")
        self.assertEqual(result.biotypes["tp53"], Biotype.PROTEIN)
        with self.assertRaises(FrozenInstanceError):
            result.pmid = "222"  # type: ignore[misc]
