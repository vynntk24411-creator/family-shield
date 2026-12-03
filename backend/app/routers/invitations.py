
from datetime import datetime, timezone, timedelta
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from app.core.security import get_current_user
from app.core.permissions import get_owned_case
from app.core.supabase import create_admin_client

from app.core.invite_security import (
    generate_token,
    generate_code,
    hash_token,
    hash_code,
    verify_code
)

from app.schemas.invitations import (
    InvitationCreate,
    InvitationAccept,
    InvitationCreated,
    InvitationResponse
)


router = APIRouter(
    prefix="/api",
    tags=["Family Sharing"]
)


INVITE_FIELDS = (
    "invite_id,case_id,helper_user_id,"
    "helper_name,scope,allow_pdf,"
    "created_at,expires_at,"
    "accepted_at,revoked_at"
)


def utc_now():
    return datetime.now(timezone.utc)


def parse_time(value):
    return datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )


def check_invitation(invite):

    if invite["revoked_at"] is not None:
        raise HTTPException(
            status_code=403,
            detail="Invitation revoked"
        )

    if parse_time(invite["expires_at"]) <= utc_now():
        raise HTTPException(
            status_code=410,
            detail="Invitation expired"
        )


def find_user_id_by_email(email: str) -> str:
    """Tìm user_id theo email tài khoản (Supabase Auth). Chỉ trả id, không lộ thông tin khác."""
    admin = create_admin_client()
    target = email.strip().casefold()
    try:
        page = 1
        while page <= 10:
            res = admin.auth.admin.list_users(page=page, per_page=100)
            users = getattr(res, "users", res) or []
            for u in users:
                if (getattr(u, "email", "") or "").casefold() == target:
                    return str(u.id)
            if len(users) < 100:
                break
            page += 1
    except Exception:
        pass
    raise HTTPException(
        status_code=404,
        detail="Helper not found"
    )


# 1. CREATE INVITATION
@router.post(
    "/cases/{case_id}/invites",
    response_model=InvitationCreated,
    status_code=201
)
def create_invitation(
    case_id: UUID,
    payload: InvitationCreate,
    current_user: dict = Depends(get_current_user)
):

    get_owned_case(
        str(case_id),
        current_user["user_id"],
        require_editable=True
    )

    helper_id = (
        str(payload.helper_user_id)
        if payload.helper_user_id
        else find_user_id_by_email(payload.helper_email)
    )

    if helper_id == current_user["user_id"]:
        raise HTTPException(
            status_code=400,
            detail="Cannot invite yourself"
        )

    admin = create_admin_client()

    helper = (
        admin.table("users")
        .select("user_id")
        .eq("user_id", helper_id)
        .limit(1)
        .execute()
    )

    if not helper.data:
        raise HTTPException(
            status_code=404,
            detail="Helper not found"
        )

    token = generate_token()
    code = generate_code()

    data = {
        "case_id": str(case_id),
        "helper_user_id": helper_id,
        "helper_name": payload.helper_name,
        "relation": payload.relation,
        "scope": payload.scope,
        "allow_pdf": payload.allow_pdf,
        "token_hash": hash_token(token),
        "code_hash": hash_code(code),
        "expires_at": (
            utc_now() + timedelta(hours=24)
        ).isoformat()
    }

    response = (
        admin.table("invitations")
        .insert(data)
        .execute()
    )

    if not response.data:
        raise HTTPException(
            status_code=500,
            detail="Invitation creation failed"
        )

    invite = response.data[0]

    return {
        **invite,
        "token": token,
        "code": code,
        "invite_path": f"/invite/{token}"
    }


# 2. LIST INVITATIONS
@router.get(
    "/cases/{case_id}/invites",
    response_model=list[InvitationResponse]
)
def list_invitations(
    case_id: UUID,
    current_user: dict = Depends(get_current_user)
):

    get_owned_case(
        str(case_id),
        current_user["user_id"]
    )

    admin = create_admin_client()

    response = (
        admin.table("invitations")
        .select(INVITE_FIELDS)
        .eq("case_id", str(case_id))
        .order("created_at", desc=True)
        .execute()
    )

    return response.data


# 3. ACCEPT INVITATION
@router.post(
    "/invites/{token}/accept",
    response_model=InvitationResponse
)
def accept_invitation(
    token: str,
    payload: InvitationAccept,
    current_user: dict = Depends(get_current_user)
):

    admin = create_admin_client()

    response = (
        admin.table("invitations")
        .select("*")
        .eq("token_hash", hash_token(token))
        .eq("helper_user_id", current_user["user_id"])
        .limit(1)
        .execute()
    )

    if not response.data:
        raise HTTPException(
            status_code=404,
            detail="Invitation not found"
        )

    invite = response.data[0]

    check_invitation(invite)

    if invite["accepted_at"] is not None:
        raise HTTPException(
            status_code=409,
            detail="Invitation already accepted"
        )

    attempts = invite["failed_attempts"]

    if attempts >= 5:
        raise HTTPException(
            status_code=429,
            detail="Too many verification attempts"
        )

    # Reserve an attempt atomically before checking code
    reserved = (
        admin.table("invitations")
        .update({
            "failed_attempts": attempts + 1
        })
        .eq("invite_id", invite["invite_id"])
        .eq("failed_attempts", attempts)
        .is_("revoked_at", "null")
        .is_("accepted_at", "null")
        .gt("expires_at", utc_now().isoformat())
        .execute()
    )

    if not reserved.data:
        raise HTTPException(
            status_code=409,
            detail="Invitation changed. Try again."
        )

    if not verify_code(
        payload.code,
        invite["code_hash"]
    ):
        raise HTTPException(
            status_code=403,
            detail="Invalid verification code"
        )

    accepted = (
        admin.table("invitations")
        .update({
            "accepted_at": utc_now().isoformat()
        })
        .eq("invite_id", invite["invite_id"])
        .eq("helper_user_id", current_user["user_id"])
        .is_("revoked_at", "null")
        .is_("accepted_at", "null")
        .gt("expires_at", utc_now().isoformat())
        .execute()
    )

    if not accepted.data:
        raise HTTPException(
            status_code=409,
            detail="Invitation is no longer available"
        )

    return accepted.data[0]


# 4. REVOKE INVITATION
@router.delete(
    "/cases/{case_id}/invites/{invite_id}",
    status_code=204
)
def revoke_invitation(
    case_id: UUID,
    invite_id: UUID,
    current_user: dict = Depends(get_current_user)
):

    get_owned_case(
        str(case_id),
        current_user["user_id"]
    )

    admin = create_admin_client()

    response = (
        admin.table("invitations")
        .select("invite_id, revoked_at")
        .eq("case_id", str(case_id))
        .eq("invite_id", str(invite_id))
        .limit(1)
        .execute()
    )

    if not response.data:
        raise HTTPException(
            status_code=404,
            detail="Invitation not found"
        )

    if response.data[0]["revoked_at"] is None:

        (
            admin.table("invitations")
            .update({
                "revoked_at": utc_now().isoformat()
            })
            .eq("case_id", str(case_id))
            .eq("invite_id", str(invite_id))
            .is_("revoked_at", "null")
            .execute()
        )

    return None



from app.core.permissions import get_shared_case


@router.get("/shared/cases/{case_id}")
def view_shared_case(
    case_id: UUID,
    current_user: dict = Depends(get_current_user)
):

    case, invitation = get_shared_case(
        str(case_id),
        current_user["user_id"]
    )

    result = {
        "case_id": case["case_id"],
        "mode": case["mode"],
        "status": case["status"],
        "risk_level": case["risk_level"],
        "scope": invitation["scope"],
        "allow_pdf": invitation["allow_pdf"]
    }

    if invitation["scope"] == "full":
        result.update({
            "title": case["title"],
            "amount_vnd": case["amount_vnd"],
            "transferred_at": case["transferred_at"],
            "created_at": case["created_at"]
        })

    result["ai_card"] = helper_ai_card(str(case_id), invitation["scope"])

    return result


def helper_ai_card(case_id: str, scope: str):
    """Thẻ tóm tắt cho người thân (FR-13): chỉ dùng kết quả AI đã hoàn thành, văn bản đã che.
    summary: mức nghi ngờ + tóm tắt + tối đa 3 dấu hiệu (không trích dẫn, không ảnh).
    full: thêm timeline và thông tin còn thiếu. Luôn kèm nhãn AI / chưa xác minh (BR12)."""
    admin = create_admin_client()
    rows = (
        admin.table("ai_analyses")
        .select("status,result_json,completed_at")
        .eq("case_id", case_id)
        .eq("status", "completed")
        .order("created_at", desc=True)
        .limit(1)
        .execute()
    ).data
    if not rows or not rows[0].get("result_json"):
        return None
    r = rows[0]["result_json"]
    card = {
        "risk": r.get("risk"),
        "summary": (r.get("summary") or "")[:600],
        "signals": [x.get("text") for x in (r.get("signals") or [])[:3] if x.get("text")],
        "completed_at": rows[0].get("completed_at"),
        "label": "AI tổng hợp từ lời kể · chưa xác minh độc lập"
    }
    if scope == "full":
        card["timeline"] = [
            x.get("user_correction") or x.get("text")
            for x in (r.get("timeline") or [])[:10]
        ]
        card["missing"] = (r.get("missing") or [])[:5]
    return card
