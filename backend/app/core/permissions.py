
from fastapi import HTTPException
from datetime import datetime, timezone
from app.core.supabase import create_admin_client


def get_owned_case(
    case_id: str,
    user_id: str,
    require_editable: bool = False
):
    admin = create_admin_client()

    try:
        response = (
            admin.table("cases")
            .select("*")
            .eq("case_id", case_id)
            .is_("deleted_at", "null")
            .limit(1)
            .execute()
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

    if not response.data:
        raise HTTPException(
            status_code=404,
            detail="Case not found"
        )

    case = response.data[0]

    if case["owner_id"] != user_id:
        raise HTTPException(
            status_code=403,
            detail="You do not have access to this case"
        )

    if require_editable and case["status"] == "closed":
        raise HTTPException(
            status_code=409,
            detail="Case is already closed"
        )
    if datetime.fromisoformat(
        case["retention_until"].replace("Z", "+00:00")
        ) <= datetime.now(timezone.utc):

        raise HTTPException(
            status_code=410,
            detail="Case retention period expired"
        )

    return case



from datetime import datetime, timezone


def get_shared_case(case_id: str, user_id: str):

    admin = create_admin_client()

    now = datetime.now(timezone.utc).isoformat()

    response = (
        admin.table("invitations")
        .select("invite_id,scope,allow_pdf")
        .eq("case_id", case_id)
        .eq("helper_user_id", user_id)
        .not_.is_("accepted_at", "null")
        .is_("revoked_at", "null")
        .gt("expires_at", now)
        .order("created_at", desc=True)
        .limit(1)
        .execute()
    )

    if not response.data:
        raise HTTPException(
            status_code=403,
            detail="No active sharing permission"
        )

    invitation = response.data[0]

    case_response = (
        admin.table("cases")
        .select("*")
        .eq("case_id", case_id)
        .is_("deleted_at", "null")
        .gt("retention_until", now)
        .limit(1)
        .execute()
    )

    if not case_response.data:
        raise HTTPException(
            status_code=404,
            detail="Case not found"
        )

    return case_response.data[0], invitation
