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
from src.application.services.knowledge_base.entity_normalization_service import (
    normalize_token,
)
from src.application.services.knowledge_base.models import (
    EntityMention,
    ExtractedEventRecord,
    NormalizedEntitiesResult,
)
from src.domain.models.knowledge_base import KbEvent, KbRelation
from src.domain.models.pubtator import PubTatorDocument
from src.domain.ports.sentence_tokenizer_port import SentenceTokenizerPort

SYMMETRIC_RELATIONS: frozenset[str] = frozenset(
    {"positive_correlation", "negative_correlation"}
)


class EventExtractionService:
    """Extrae, deduplica y enriquece eventos biomédicos con sus oraciones de soporte."""

    def __init__(self, sentence_tokenizer: SentenceTokenizerPort) -> None:
        self._sentence_tokenizer = sentence_tokenizer

    def extract(
        self,
        document: PubTatorDocument,
        abstract: str,
        normalized: NormalizedEntitiesResult,
    ) -> tuple[ExtractedEventRecord, ...]:
        """Extrae y deduplica los eventos del documento manteniendo el orden."""
        sentences = self._sentence_tokenizer.tokenize(abstract)
        pubmed_id = document.pmid
        grouped: dict[str, dict[str, object]] = {}

        for ev in document.events:
            subj_name = normalized.accession_to_name.get(
                ev.role1, normalize_token(ev.role1)
            )
            obj_name = normalized.accession_to_name.get(
                ev.role2, normalize_token(ev.role2)
            )
            relation = ev.relation_type.lower()
            event_tag = f"{subj_name},{relation},{obj_name}"

            event_sents = self._find_event_sentences(
                sentences=sentences,
                subject=subj_name,
                object_name=obj_name,
                entities_by_name=normalized.entities_by_name,
                pubmed_id=pubmed_id,
                abstract=abstract,
            )

            if event_tag not in grouped:
                grouped[event_tag] = {
                    "subject": subj_name,
                    "relation": relation,
                    "object_name": obj_name,
                    "pubmed_ids": [pubmed_id],
                    "sentences": list(event_sents),
                    "is_symmetric": relation in SYMMETRIC_RELATIONS,
                }
            else:
                entry = grouped[event_tag]
                existing_sents: list[tuple[str, str]] = entry["sentences"]  # type: ignore[assignment]
                prev_texts = {s for s, _ in existing_sents}
                for sent, pm in event_sents:
                    if sent not in prev_texts:
                        existing_sents.append((sent, pm))
                        prev_texts.add(sent)
                pmids: list[str] = entry["pubmed_ids"]  # type: ignore[assignment]
                pmids.append(pubmed_id)

        return tuple(
            ExtractedEventRecord(
                subject=str(entry["subject"]),
                relation=str(entry["relation"]),
                object_name=str(entry["object_name"]),
                pubmed_ids=tuple(entry["pubmed_ids"]),  # type: ignore[arg-type]
                sentences=tuple(entry["sentences"]),  # type: ignore[arg-type]
                is_symmetric=bool(entry["is_symmetric"]),
            )
            for entry in grouped.values()
        )

    def to_kb_events(
        self,
        records: tuple[ExtractedEventRecord, ...],
    ) -> tuple[KbEvent, ...]:
        """Convierte registros extraídos en eventos de dominio, expandiendo simétricos."""
        kb_events: list[KbEvent] = []
        for rec in records:
            kb_events.append(
                KbEvent(
                    event=KbRelation(
                        first=rec.subject,
                        relation=rec.relation,
                        second=rec.object_name,
                    ),
                    pubmed_ids=rec.pubmed_ids,
                    sentences=rec.sentences,
                )
            )
            if rec.is_symmetric:
                kb_events.append(
                    KbEvent(
                        event=KbRelation(
                            first=rec.object_name,
                            relation=rec.relation,
                            second=rec.subject,
                        ),
                        pubmed_ids=rec.pubmed_ids,
                        sentences=rec.sentences,
                    )
                )
        return tuple(kb_events)

    @staticmethod
    def _unique_mention_texts(mentions: tuple[EntityMention, ...]) -> list[str]:
        seen: list[str] = []
        for mention in mentions:
            if mention.text not in seen:
                seen.append(mention.text)
        return seen

    def _find_event_sentences(
        self,
        sentences: list[str],
        subject: str,
        object_name: str,
        entities_by_name: dict[str, tuple[EntityMention, ...]],
        pubmed_id: str,
        abstract: str,
    ) -> list[tuple[str, str]]:
        subject_names = self._unique_mention_texts(entities_by_name.get(subject, ()))
        object_names = self._unique_mention_texts(entities_by_name.get(object_name, ()))
        matched: list[tuple[str, str]] = []

        for sentence in sentences:
            for sub_name in subject_names:
                for obj_name in object_names:
                    if sub_name in sentence and obj_name in sentence:
                        pair = (sentence, pubmed_id)
                        if pair not in matched:
                            matched.append(pair)

        if not matched:
            matched.append((abstract, pubmed_id))

        return matched
