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
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
import nltk

from src.infrastructure.config.interceptors import (
    register_correlation_middleware,
    register_exception_handlers,
)
from src.infrastructure.container import get_settings
from src.infrastructure.delivery.rest.controllers import health_router, kb_router

settings = get_settings()

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Ciclo de vida controlado de arranque y apagado del microservicio."""
    if settings.nltk_auto_download:
        try:
            nltk.download("punkt", quiet=True)
            nltk.download("punkt_tab", quiet=True)
        except Exception as exc:
            logger.warning("Advertencia al descargar recursos de NLTK: %s", exc)
    logger.info("Iniciando %s v%s", settings.app_name, settings.app_version)
    yield
    logger.info("Deteniendo %s", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    description="Servicio para construir bases de conocimiento y procesar pathways",
    version=settings.app_version,
    lifespan=lifespan,
)

register_exception_handlers(app)
register_correlation_middleware(app)
app.include_router(health_router)
app.include_router(kb_router)
