from datetime import datetime
from uuid import UUID

from app.core.schemas.base import BaseDTO, IDMixin, TimestampMixin


class AuthSessionBaseDTO(BaseDTO):
    user_id: UUID
    token_hash: str
    expires_at: datetime
    user_agent: str
    ip: str


class AuthSessionReadDTO(IDMixin, TimestampMixin, AuthSessionBaseDTO):
    pass


class AuthSessionCreateDTO(IDMixin, AuthSessionBaseDTO):
    pass


class AuthSessionUpdateDTO(BaseDTO):
    revoked_at: datetime
    replaced_by: UUID | None = None
