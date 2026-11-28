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

HAS_PYDANTIC = importlib.util.find_spec("pydantic") is not None


@unittest.skipUnless(HAS_PYDANTIC, "pydantic no está instalado en el entorno")
class TestKbDtos(unittest.TestCase):
    """Pruebas unitarias para el mapeo DTO <-> Dominio."""

    def test_pubtator_document_request_to_domain_and_response_from_domain(self) -> None:
        from src.domain.models.hello import HelloMessage
        from src.domain.models.knowledge_base import (
            AlignmentCollection,
            AlignmentResult,
            Biotype,
            KbEvent,
            KbRelation,
            KnowledgeBaseResult,
        )
        from src.infrastructure.delivery.rest.dtos import (
            GenerateKbResponseDto,
            HelloResponseDto,
            LocationDto,
            PubTatorDocumentRequest,
            PubTatorEventDto,
            PubTatorObjectDto,
        )

        req = PubTatorDocumentRequest(
            pipelineId="pipe-1",
            pmid="123",
            title="Title",
            text="Text",
            objects=[
                PubTatorObjectDto(
                    accession="acc1",
                    biotype="gene",
                    identifier="7157",
                    locations=[LocationDto(length=4, offset=0)],
                    name="TP53",
                    normalizedId="7157",
                    text="TP53",
                    type="Gene",
                )
            ],
            events=[
                PubTatorEventDto(
                    relationType="association",
                    role1="acc1",
                    role2="acc2",
                )
            ],
        )
        domain_doc = req.to_domain()
        self.assertEqual(domain_doc.pipeline_id, "pipe-1")
        self.assertEqual(domain_doc.objects[0].normalized_id, "7157")
        self.assertEqual(domain_doc.events[0].relation_type, "association")

        kb_res = KnowledgeBaseResult(
            pipeline_id="pipe-1",
            pmid="123",
            events=(
                KbEvent(
                    event=KbRelation(first="TP53", relation="association", second="MDM2"),
                    pubmed_ids=("123",),
                    sentences=(("Title", "123"),),
                ),
            ),
            synonyms={"TP53": ("TP53",)},
            aligned=AlignmentResult(
                aligned=AlignmentCollection(items=("none",), count=1),
                no_aligned=AlignmentCollection(items=("none",), count=1),
                aligned_as=(("none", "none"),),
                aligned_objs={},
                no_aligned_objs={},
            ),
            biotypes={"TP53": Biotype.PROTEIN},
        )
        resp_dto = GenerateKbResponseDto.from_domain(kb_res)
        self.assertEqual(resp_dto.pipelineId, "pipe-1")
        self.assertEqual(resp_dto.biotypes["TP53"], "protein")

        hello_dto = HelloResponseDto.from_domain(
            HelloMessage(message="hello", version="1.0.0", status="active")
        )
        self.assertEqual(hello_dto.message, "hello")
