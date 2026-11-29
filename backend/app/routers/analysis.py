
import re

from datetime import datetime, timezone
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from pydantic import BaseModel, Field, ConfigDict

from app.core.security import get_current_user
from app.core.permissions import get_owned_case
from app.core.supabase import create_admin_client


router = APIRouter(
    prefix="/api/cases",
    tags=["AI Integration"]
)


# ==============================
# REQUEST SCHEMAS
# ==============================

class NarrativeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(
        min_length=1,
        max_length=10000
    )


class ConsentRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    agreed: bool


# ==============================
# BASIC PII MASKING
# ==============================

def mask_pii(text: str) -> str:

    # Email
    text = re.sub(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        "[EMAIL]",
        text
    )

    # OTP and PIN
    text = re.sub(
        r"(?i)\b(OTP|PIN)\s*[:=-]?\s*\d{4,8}\b",
        r"\1 [REDACTED]",
        text
    )

    # Potential phone, ID or account numbers
    text = re.sub(
        r"(?<!\w)\+?\d(?:[ .-]?\d){8,}(?!\w)",
        "[SENSITIVE_NUMBER]",
        text
    )

    return text


# ==============================
# CONSENT VALIDATION
# ==============================

def has_ai_consent(admin, case_id, user_id):

    result = (
        admin.table("consents")
        .select("consent_id,withdrawn_at")
        .eq("case_id", case_id)
        .eq("user_id", user_id)
        .eq("purpose", "ai_analysis")
        .order("granted_at", desc=True)
        .limit(1)
        .execute()
    )

    return bool(
        result.data
        and result.data[0]["withdrawn_at"] is None
    )


# ==============================
# 1. RECORD AI CONSENT
# ==============================

@router.post("/{case_id}/consent")
def record_consent(
    case_id: UUID,
    payload: ConsentRequest,
    current_user: dict = Depends(get_current_user)
):

    case_id = str(case_id)
    user_id = current_user["user_id"]

    get_owned_case(case_id, user_id)

    admin = create_admin_client()

    if payload.agreed:

        admin.table("consents").insert({
            "case_id": case_id,
            "user_id": user_id,
            "purpose": "ai_analysis",
            "notice_version": "1.0"
        }).execute()

    else:

        (
            admin.table("consents")
            .update({
                "withdrawn_at": datetime.now(
                    timezone.utc
                ).isoformat()
            })
            .eq("case_id", case_id)
            .eq("user_id", user_id)
            .eq("purpose", "ai_analysis")
            .is_("withdrawn_at", "null")
            .execute()
        )

    return {
        "case_id": case_id,
        "ai_consent": payload.agreed
    }


# ==============================
# 2. RECEIVE NARRATIVE
# ==============================

@router.post(
    "/{case_id}/narratives",
    status_code=201
)
def create_narrative(
    case_id: UUID,
    payload: NarrativeRequest,
    current_user: dict = Depends(get_current_user)
):

    case_id = str(case_id)
    user_id = current_user["user_id"]

    get_owned_case(
        case_id,
        user_id,
        require_editable=True
    )

    admin = create_admin_client()

    if not has_ai_consent(admin, case_id, user_id):
        raise HTTPException(
            status_code=403,
            detail="AI consent required"
        )

    text_masked = mask_pii(payload.text.strip())

    if not text_masked:
        raise HTTPException(
            status_code=422,
            detail="Narrative cannot be empty"
        )

    result = (
        admin.table("narratives")
        .insert({
            "case_id": case_id,
            "text_masked": text_masked,
            "input_mode": "text"
        })
        .execute()
    )

    return result.data[0]


# ==============================
# 3. READ SAVED NARRATIVES
# ==============================

@router.get("/{case_id}/narratives")
def get_narratives(
    case_id: UUID,
    current_user: dict = Depends(get_current_user)
):

    case_id = str(case_id)

    get_owned_case(
        case_id,
        current_user["user_id"]
    )

    admin = create_admin_client()

    result = (
        admin.table("narratives")
        .select(
            "narrative_id,text_masked,input_mode,created_at"
        )
        .eq("case_id", case_id)
        .order("created_at")
        .execute()
    )

    return {"items": result.data}


# ==============================
# 4. PREPARE AI INPUT (DEMO)
# ==============================

@router.get("/{case_id}/ai-input")
def prepare_ai_input(
    case_id: UUID,
    current_user: dict = Depends(get_current_user)
):

    case_id = str(case_id)
    user_id = current_user["user_id"]

    case = get_owned_case(case_id, user_id)

    admin = create_admin_client()

    if not has_ai_consent(admin, case_id, user_id):
        raise HTTPException(
            status_code=403,
            detail="AI consent required"
        )

    narratives = (
        admin.table("narratives")
        .select("narrative_id,text_masked")
        .eq("case_id", case_id)
        .execute()
    )

    evidence = (
        admin.table("evidence")
        .select(
            "evidence_id,channel,type,status"
        )
        .eq("case_id", case_id)
        .execute()
    )

    return {
        "case_id": case_id,
        "mode": case["mode"],
        "amount_vnd": case["amount_vnd"],
        "narratives": narratives.data,
        "evidence": evidence.data,
        "privacy_review_required": True,
        "demo_only": True
    }


# ==============================
# 5. READ AI RESULTS
# ==============================

@router.get("/{case_id}/analysis")
def get_analysis(
    case_id: UUID,
    current_user: dict = Depends(get_current_user)
):

    case_id = str(case_id)

    get_owned_case(
        case_id,
        current_user["user_id"]
    )

    admin = create_admin_client()

    result = (
        admin.table("ai_analyses")
        .select("*")
        .eq("case_id", case_id)
        .order("created_at", desc=True)
        .limit(1)
        .execute()
    )

    if not result.data:
        return {
            "case_id": case_id,
            "status": "not_started",
            "result_json": None
        }

    return result.data[0]
