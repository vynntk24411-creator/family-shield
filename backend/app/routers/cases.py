
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from app.core.security import get_current_user
from app.core.permissions import get_owned_case
from app.core.supabase import create_admin_client

from app.schemas.cases import (
    CaseCreate,
    CaseUpdate,
    CaseResponse,
    CaseListResponse
)


router = APIRouter(
    prefix="/api/cases",
    tags=["Case Management"]
)


# 1. CREATE CASE
@router.post(
    "",
    response_model=CaseResponse,
    status_code=status.HTTP_201_CREATED
)
def create_case(
    payload: CaseCreate,
    current_user: dict = Depends(get_current_user)
):
    admin = create_admin_client()

    data = {
        "owner_id": current_user["user_id"],
        "mode": payload.mode,
        "title": payload.title,
        "status": "draft"
    }

    try:
        response = (
            admin.table("cases")
            .insert(data)
            .execute()
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Unable to create case"
        )

    if not response.data:
        raise HTTPException(
            status_code=500,
            detail="Case creation failed"
        )

    return response.data[0]


# 2. LIST CASES
@router.get(
    "",
    response_model=CaseListResponse
)
def list_cases(
    current_user: dict = Depends(get_current_user)
):
    admin = create_admin_client()

    try:
        response = (
            admin.table("cases")
            .select("*", count="exact")
            .eq("owner_id", current_user["user_id"])
            .is_("deleted_at", "null")
            .order("created_at", desc=True)
            .execute()
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve cases"
        )

    return {
        "items": response.data,
        "total": response.count
        if response.count is not None
        else len(response.data)
    }


# 3. GET CASE DETAIL
@router.get(
    "/{case_id}",
    response_model=CaseResponse
)
def get_case(
    case_id: UUID,
    current_user: dict = Depends(get_current_user)
):
    return get_owned_case(
        str(case_id),
        current_user["user_id"]
    )


# 4. UPDATE CASE
@router.patch(
    "/{case_id}",
    response_model=CaseResponse
)
def update_case(
    case_id: UUID,
    payload: CaseUpdate,
    current_user: dict = Depends(get_current_user)
):
    case = get_owned_case(
        str(case_id),
        current_user["user_id"],
        require_editable=True
    )

    data = payload.model_dump(
        mode="json",
        exclude_unset=True
    )

    if not data:
        return case

    if "title" in data and data["title"] is None:
        raise HTTPException(
            status_code=400,
            detail="Title cannot be null"
        )

    if "mode" in data and data["mode"] is None:
        raise HTTPException(
            status_code=400,
            detail="Mode cannot be null"
        )

    if (
        case["mode"] == "incident"
        and data.get("mode") == "suspect"
    ):
        raise HTTPException(
            status_code=409,
            detail="Cannot downgrade incident to suspect"
        )

    admin = create_admin_client()

    try:
        response = (
            admin.table("cases")
            .update(data)
            .eq("case_id", str(case_id))
            .eq("owner_id", current_user["user_id"])
            .is_("deleted_at", "null")
            .neq("status", "closed")
            .execute()
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Unable to update case"
        )

    if not response.data:
        raise HTTPException(
            status_code=409,
            detail="Case is no longer editable"
        )

    return response.data[0]


# 5. CLOSE CASE
@router.post(
    "/{case_id}/close",
    response_model=CaseResponse
)
def close_case(
    case_id: UUID,
    current_user: dict = Depends(get_current_user)
):
    case = get_owned_case(
        str(case_id),
        current_user["user_id"]
    )

    if case["status"] == "closed":
        return case

    admin = create_admin_client()

    try:
        response = (
            admin.table("cases")
            .update({"status": "closed"})
            .eq("case_id", str(case_id))
            .eq("owner_id", current_user["user_id"])
            .is_("deleted_at", "null")
            .execute()
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Unable to close case"
        )

    if not response.data:
        raise HTTPException(
            status_code=404,
            detail="Case not found"
        )

    return response.data[0]



from datetime import datetime, timezone
from fastapi import Response


@router.delete(
    "/{case_id}",
    status_code=204,
    response_class=Response
)
def delete_case(
    case_id: UUID,
    current_user: dict = Depends(get_current_user)
):
    admin = create_admin_client()

    case_id_str = str(case_id)
    user_id = current_user["user_id"]

    # 1. Find case and verify ownership
    result = (
        admin.table("cases")
        .select("case_id,owner_id,deleted_at")
        .eq("case_id", case_id_str)
        .limit(1)
        .execute()
    )

    if not result.data:
        raise HTTPException(
            status_code=404,
            detail="Case not found"
        )

    case = result.data[0]

    if case["owner_id"] != user_id:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to delete this case"
        )

    now = datetime.now(timezone.utc).isoformat()

    try:

        # 2. Block new access to the case
        if case["deleted_at"] is None:
            (
                admin.table("cases")
                .update({"deleted_at": now})
                .eq("case_id", case_id_str)
                .eq("owner_id", user_id)
                .execute()
            )

        # 3. Revoke family sharing permissions
        (
            admin.table("invitations")
            .update({"revoked_at": now})
            .eq("case_id", case_id_str)
            .is_("revoked_at", "null")
            .execute()
        )

        # 4. Get all evidence files
        evidence_result = (
            admin.table("evidence")
            .select("storage_key")
            .eq("case_id", case_id_str)
            .execute()
        )

        storage_keys = [
            item["storage_key"]
            for item in evidence_result.data
            if item.get("storage_key")
        ]

        # 5. Remove files from private storage
        if storage_keys:
            admin.storage.from_("evidence").remove(
                storage_keys
            )

        # 6. Delete database records
        # Related records are removed by CASCADE
        (
            admin.table("cases")
            .delete()
            .eq("case_id", case_id_str)
            .eq("owner_id", user_id)
            .execute()
        )

        # 7. Verify database deletion
        remaining = (
            admin.table("cases")
            .select("case_id")
            .eq("case_id", case_id_str)
            .limit(1)
            .execute()
        )

        if remaining.data:
            raise RuntimeError(
                "Case deletion incomplete"
            )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail=(
                "Deletion could not be completed. "
                "Please retry."
            )
        )

    return Response(status_code=204)
