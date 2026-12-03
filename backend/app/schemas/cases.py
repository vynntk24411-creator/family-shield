
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict, AwareDatetime


CaseMode = Literal["suspect", "incident"]

CaseStatus = Literal[
    "draft",
    "analyzing",
    "analyzed",
    "coordinating",
    "exported",
    "closed"
]

RiskLevel = Literal[
    "very_suspicious",
    "suspicious",
    "needs_check",
    "insufficient_info"
]


class CaseCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    mode: CaseMode
    title: str = Field(
        default="Hồ sơ mới",
        min_length=1,
        max_length=200
    )


class CaseUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    mode: CaseMode | None = None
    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=200
    )
    amount_vnd: int | None = Field(
        default=None,
        ge=0,
        le=9223372036854775807
    )
    transferred_at: AwareDatetime | None = None


class CaseResponse(BaseModel):
    case_id: UUID
    owner_id: UUID
    mode: CaseMode
    status: CaseStatus
    title: str
    amount_vnd: int | None = None
    transferred_at: datetime | None = None
    triage_answers: dict = Field(default_factory=dict)
    risk_level: RiskLevel | None = None
    retention_until: datetime
    created_at: datetime
    updated_at: datetime


class CaseListResponse(BaseModel):
    items: list[CaseResponse]
    total: int
