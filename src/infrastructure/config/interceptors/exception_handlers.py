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
from collections.abc import Awaitable, Callable
import logging
import uuid

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

from src.domain.exceptions import DomainError, InvalidDocumentError, TokenizationError

logger = logging.getLogger(__name__)

PUBLIC_PATHS: frozenset[str] = frozenset({"/hello", "/docs", "/openapi.json"})


def _sanitize_for_log(value: object) -> str:
    """Elimina saltos de línea para prevenir Log Injection (CWE-117)."""
    return str(value).replace("\r", "").replace("\n", "")


def register_exception_handlers(app: FastAPI) -> None:
    """Registra el mapeo centralizado de excepciones de dominio a códigos HTTP."""

    @app.exception_handler(InvalidDocumentError)
    async def invalid_document_handler(
        request: Request, exc: InvalidDocumentError
    ) -> JSONResponse:
        logger.warning(
            "Documento inválido en %s: %s",
            _sanitize_for_log(request.url.path),
            _sanitize_for_log(exc),
        )
        return JSONResponse(status_code=400, content={"detail": str(exc)})

    @app.exception_handler(TokenizationError)
    async def tokenization_error_handler(
        request: Request, exc: TokenizationError
    ) -> JSONResponse:
        logger.error(
            "Error de tokenización en %s: %s",
            _sanitize_for_log(request.url.path),
            _sanitize_for_log(exc),
        )
        return JSONResponse(status_code=500, content={"detail": str(exc)})

    @app.exception_handler(DomainError)
    async def domain_error_handler(
        request: Request, exc: DomainError
    ) -> JSONResponse:
        logger.warning(
            "Error de dominio en %s: %s",
            _sanitize_for_log(request.url.path),
            _sanitize_for_log(exc),
        )
        return JSONResponse(status_code=422, content={"detail": str(exc)})


def register_correlation_middleware(app: FastAPI) -> None:
    """Propaga o asigna x-correlation-id sin bloquear rutas públicas ni servicio-a-servicio."""

    @app.middleware("http")
    async def correlation_middleware(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        correlation_id = request.headers.get("x-correlation-id") or str(uuid.uuid4())
        response = await call_next(request)
        if request.url.path not in PUBLIC_PATHS and request.method != "OPTIONS":
            response.headers["x-correlation-id"] = correlation_id
        return response
