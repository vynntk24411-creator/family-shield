
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


ShareScope = Literal["summary", "full"]


class InvitationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    helper_user_id: UUID

    helper_name: str = Field(
        min_length=1,
        max_length=100
    )

    relation: str | None = Field(
        default=None,
        max_length=100
    )

    scope: ShareScope = "summary"

    allow_pdf: bool = False


class InvitationAccept(BaseModel):
    code: str = Field(
        pattern=r"^[0-9]{8}$"
    )


class InvitationResponse(BaseModel):
    invite_id: UUID
    case_id: UUID
    helper_user_id: UUID
    helper_name: str
    scope: ShareScope
    allow_pdf: bool
    created_at: datetime
    expires_at: datetime
    accepted_at: datetime | None = None
    revoked_at: datetime | None = None


class InvitationCreated(InvitationResponse):
    token: str
    code: str
    invite_path: str
