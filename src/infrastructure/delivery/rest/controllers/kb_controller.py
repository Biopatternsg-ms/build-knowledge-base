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
import io
import logging

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from src.application.download_kb_use_case import DownloadKbUseCase
from src.application.upload_kb_use_case import UploadKbUseCase
from src.application.use_cases import GenerateKbUseCase
from src.infrastructure.container import (
    get_download_kb_use_case,
    get_generate_kb_use_case,
    get_upload_kb_use_case,
)
from src.infrastructure.delivery.rest.dtos import (
    GenerateKbResponseDto,
    PubTatorDocumentRequest,
    UploadKbResponseDto,
)

logger = logging.getLogger(__name__)
router = APIRouter()

VALID_KB_FILES = frozenset(
    {"kBase.pl", "kBaseDoc.txt", "synonyms.pl", "aligned.pl", "biotypes.pl"}
)


def _sanitize_for_log(value: str | None) -> str:
    """Elimina saltos de línea para prevenir Log Injection (CWE-117)."""
    if value is None:
        return ""
    return value.replace("\r", "").replace("\n", "")


@router.post("/generate-kb", response_model=GenerateKbResponseDto)
def generate_kb(
    document: PubTatorDocumentRequest,
    use_case: GenerateKbUseCase = Depends(get_generate_kb_use_case),
) -> GenerateKbResponseDto:
    """Genera la base de conocimiento a partir de un documento PubTator."""
    domain_document = document.to_domain()
    logger.info(
        "POST /generate-kb — pmid=%s, pipelineId=%s",
        _sanitize_for_log(domain_document.pmid),
        _sanitize_for_log(domain_document.pipeline_id),
    )
    result = use_case.execute(domain_document)
    return GenerateKbResponseDto.from_domain(result)


@router.get("/pipeline/{pipeline_id}/kb/{filename}", deprecated=True)
def download_kb_file(
    pipeline_id: str,
    filename: str,
    use_case: DownloadKbUseCase = Depends(get_download_kb_use_case),
) -> StreamingResponse:
    """[DEPRECATED] Descarga un archivo KB desde MinIO para el pipeline indicado."""
    if filename not in VALID_KB_FILES:
        raise HTTPException(
            status_code=400,
            detail=f"Archivo '{filename}' no es un archivo KB válido. "
            f"Archivos válidos: {sorted(VALID_KB_FILES)}",
        )

    storage_filename = (
        f"biotypes/{filename}" if filename == "biotypes.pl" else filename
    )
    logger.info(
        "GET /pipeline/%s/kb/%s [DEPRECATED]",
        _sanitize_for_log(pipeline_id),
        _sanitize_for_log(filename),
    )
    data = use_case.execute(pipeline_id, storage_filename)

    if data is None:
        raise HTTPException(
            status_code=404,
            detail=f"Archivo '{filename}' no encontrado para el pipeline '{pipeline_id}'.",
        )

    return StreamingResponse(
        content=io.BytesIO(data),
        media_type="text/plain",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Content-Length": str(len(data)),
        },
    )


@router.put(
    "/pipeline/{pipeline_id}/kb/{filename}",
    response_model=UploadKbResponseDto,
    deprecated=True,
)
async def upload_kb_file(
    pipeline_id: str,
    filename: str,
    file: UploadFile = File(...),
    use_case: UploadKbUseCase = Depends(get_upload_kb_use_case),
) -> UploadKbResponseDto:
    """[DEPRECATED] Re-carga un archivo KB editado por el usuario."""
    if filename not in VALID_KB_FILES:
        raise HTTPException(
            status_code=400,
            detail=f"Archivo '{filename}' no es un archivo KB válido. "
            f"Archivos válidos: {sorted(VALID_KB_FILES)}",
        )

    storage_filename = (
        f"biotypes/{filename}" if filename == "biotypes.pl" else filename
    )
    logger.info(
        "PUT /pipeline/%s/kb/%s [DEPRECATED] — archivo: %s",
        _sanitize_for_log(pipeline_id),
        _sanitize_for_log(filename),
        _sanitize_for_log(file.filename),
    )
    data = await file.read()
    result = use_case.execute(pipeline_id, storage_filename, data)
    return UploadKbResponseDto(**result)
