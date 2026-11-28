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
from pydantic import BaseModel

from src.domain.models.hello import HelloMessage


class HelloResponseDto(BaseModel):
    """DTO de respuesta para el endpoint GET /hello."""

    message: str
    version: str
    status: str

    @classmethod
    def from_domain(cls, hello: HelloMessage) -> "HelloResponseDto":
        """Mapea el modelo de dominio HelloMessage al DTO HTTP."""
        return cls(
            message=hello.message,
            version=hello.version,
            status=hello.status,
        )
